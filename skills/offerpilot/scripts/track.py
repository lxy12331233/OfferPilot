"""Local contact ledger. No network calls."""
import argparse
import hashlib
import uuid
import json
import sqlite3
from pathlib import Path

try:
    from .settings import OfferPilotSettings
except ImportError:
    from settings import OfferPilotSettings

STATES = ("default_only", "previous", "unknown", "failed", "blocked", "sent", "delivered", "read")
NEXT = {
    "reserved": STATES,
    "unknown": STATES,
    "sent": ("delivered", "read", "failed"),
    "delivered": ("read",),
    "failed": ("sent", "delivered", "read"),
    "blocked": (),
}

RECEIPT_STATES = {"sent", "delivered", "read", "default_only", "blocked", "failed", "unknown"}


def normalize_receipt(receipt):
    """Validate the platform-independent observation returned after an action."""
    if not isinstance(receipt, dict):
        raise ValueError("receipt must be an object")
    required = ("status", "job_id", "person_id", "message_hash", "observed_at")
    if any(not isinstance(receipt.get(k), str) or not receipt[k].strip() for k in required):
        raise ValueError("receipt is missing required fields")
    if receipt["status"] not in RECEIPT_STATES:
        raise ValueError("invalid receipt status")
    for field in ("observed_before", "observed_after"):
        if field in receipt and not isinstance(receipt[field], dict):
            raise ValueError(field + " must be an object")
    for field in ("risk", "verify"):
        if field in receipt and not isinstance(receipt[field], list):
            raise ValueError(field + " must be a list")
    return {**receipt, "risk": list(receipt.get("risk", [])),
            "verify": list(receipt.get("verify", []))}


def batch_action(db, action, items, batch, numbers):
    if not isinstance(items, list) or not items:
        raise ValueError("Expected a nonempty array")
    for item in items:
        fields = {"job", "person", "label", "message"}
        if not isinstance(item, dict) or set(item) != fields or not all(
                isinstance(v, str) and v.strip() for v in item.values()):
            raise ValueError("Invalid candidate")
    digest = hashlib.sha256(json.dumps(items, sort_keys=True).encode()).hexdigest()
    db.execute("CREATE TABLE IF NOT EXISTS review(id TEXT, digest TEXT, selected TEXT)")
    if action == "preview":
        batch = uuid.uuid4().hex[:12]
        db.execute("DELETE FROM review")
        db.execute("INSERT INTO review VALUES(?,?,NULL)", (batch, digest))
        return {"batch": batch, "candidates": dict(enumerate(items, 1))}
    row = db.execute("SELECT selected FROM review WHERE id=? AND digest=?",
                     (batch, digest)).fetchone()
    if not row or not numbers or any(type(n) is not int or n < 1 or n > len(items)
                                      for n in numbers):
        raise ValueError("Invalid selection or stale batch")
    if action == "approve":
        if row[0] is not None or len(set(numbers)) != len(numbers):
            raise ValueError("Preview again before changing approval")
        db.execute("UPDATE review SET selected=?", (json.dumps(numbers),))
        return {"approved": numbers}
    if len(numbers) != 1 or numbers[0] not in json.loads(row[0] or "[]"):
        raise ValueError("Not approved")
    return items[numbers[0]-1]


def run(path, action, job=None, person=None, label=None, state=None,
        items=None, batch=None, numbers=None, receipt=None, settings=None):
    db = sqlite3.connect(path, timeout=8)
    db.row_factory = sqlite3.Row
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE IF NOT EXISTS contacts(
                job TEXT PRIMARY KEY, person TEXT UNIQUE NOT NULL, label TEXT,
                state TEXT NOT NULL, updated_utc TEXT DEFAULT CURRENT_TIMESTAMP,
                observed_before TEXT, observed_after TEXT, risk TEXT, verify TEXT)""")
            columns = {row[1] for row in db.execute("PRAGMA table_info(contacts)")}
            for name in ("observed_before", "observed_after", "risk", "verify"):
                if name not in columns:
                    db.execute(f"ALTER TABLE contacts ADD COLUMN {name} TEXT")
            if action == "cancel":
                db.execute("DROP TABLE IF EXISTS review")
                return {"status": "cancelled"}
            if action in ("preview", "approve", "claim"):
                if settings is not None:
                    current = settings if isinstance(settings, OfferPilotSettings) else OfferPilotSettings.from_dict(settings)
                    if action == "approve" and current.permission_mode not in ("pending", "send"):
                        raise ValueError("当前权限模式不能确认发送批次")
                    if action == "claim" and current.permission_mode != "send":
                        raise ValueError("当前权限模式不能领取发送批次")
                result = batch_action(db, action, items, batch, numbers)
                if action != "claim":
                    return result
                job, person, label = result["job"], result["person"], result["label"]
            if action == "list":
                return [dict(r) for r in db.execute("SELECT * FROM contacts ORDER BY rowid")]
            if action == "receipt":
                checked = normalize_receipt(receipt)
                job_key = checked["job_id"].strip().casefold()
                cur = db.execute("""UPDATE contacts SET state=?, updated_utc=CURRENT_TIMESTAMP,
                    observed_before=?, observed_after=?, risk=?, verify=? WHERE job=?""",
                    (checked["status"], json.dumps(checked.get("observed_before", {}), ensure_ascii=False),
                     json.dumps(checked.get("observed_after", {}), ensure_ascii=False),
                     json.dumps(checked["risk"], ensure_ascii=False),
                     json.dumps(checked["verify"], ensure_ascii=False), job_key))
                if cur.rowcount != 1:
                    raise ValueError("Missing job")
                return {"status": checked["status"], "job": job_key}
            job = job.strip().casefold()
            if not job:
                raise ValueError("Missing job")
            if action == "mark":
                row = db.execute("SELECT state FROM contacts WHERE job=?", (job,)).fetchone()
                if not row or state not in NEXT.get(row[0], ()):
                    raise ValueError("Missing job or invalid transition")
                db.execute("UPDATE contacts SET state=?,updated_utc=CURRENT_TIMESTAMP WHERE job=?",
                           (state, job))
                return {"status": state}
            person = " ".join(person.casefold().split())
            if not person or action not in ("check", "claim", "previous"):
                raise ValueError("Missing person or invalid action")
            hits = db.execute("SELECT * FROM contacts WHERE job=? OR person=?", (job, person))
            matches = [dict(row) for row in hits]
            if matches:
                return {"status": "blocked", "matches": matches}
            if action == "check":
                return {"status": "clear"}
            status = "previous" if action == "previous" else "reserved"
            db.execute("INSERT INTO contacts(job,person,label,state) VALUES(?,?,?,?)",
                       (job, person, label, status))
            return {"status": status, **({"message": result["message"]} if action == "claim" else {})}
    finally:
        db.close()


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("path", type=Path)
    sub = cli.add_subparsers(dest="action", required=True)
    for verb in ("check", "previous", "mark", "list", "preview", "approve", "claim", "receipt", "cancel"):
        parser = sub.add_parser(verb)
        if verb in ("check", "previous", "mark"):
            parser.add_argument("job")
        if verb in ("check", "previous"):
            parser.add_argument("person")
        if verb == "previous":
            parser.add_argument("label")
        if verb == "mark":
            parser.add_argument("state", choices=STATES)
        if verb in ("preview", "approve", "claim"):
            parser.add_argument("items", type=Path)
        if verb in ("approve", "claim"):
            parser.add_argument("batch")
            parser.add_argument("numbers", type=int, nargs="+")
        if verb == "receipt":
            parser.add_argument("receipt", type=Path)
    args = vars(cli.parse_args())
    if "items" in args:
        args["items"] = json.loads(args["items"].read_text(encoding="utf-8-sig"))
    if "receipt" in args and isinstance(args["receipt"], Path):
        args["receipt"] = json.loads(args["receipt"].read_text(encoding="utf-8-sig"))
    print(json.dumps(run(**args), ensure_ascii=False))
