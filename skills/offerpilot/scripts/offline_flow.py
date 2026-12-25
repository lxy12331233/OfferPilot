"""Small, human-readable offline review flow.

It joins recorded list cards and detail records, then reports which records
would be allowed into a send review.  It never opens a browser or sends a
message.
"""
import argparse
import json
from pathlib import Path

try:
    from .boss_adapter import dedupe_cards, load_detail_snapshot, load_dom_snapshot, parse_dom_snapshot
    from .settings import OfferPilotSettings, check_send_preconditions
except ImportError:  # direct execution from the scripts directory
    from boss_adapter import dedupe_cards, load_detail_snapshot, load_dom_snapshot, parse_dom_snapshot
    from settings import OfferPilotSettings, check_send_preconditions


def join_cards_and_details(cards, details, scanned_cards=None):
    cards = dedupe_cards(cards)
    by_id = {item.get("job_id"): item for item in details if item.get("job_id")}
    jobs = []
    for card in cards:
        detail = by_id.get(card.get("job_id"))
        jobs.append({**card, **(detail or {"load_failed": "详情未提供"})})
    return {
        "scanned_cards": scanned_cards if scanned_cards is not None else len(cards),
        "deduped_cards": len(cards),
        "opened_details": len([item for item in details if item.get("job_id")]),
        "jobs": jobs,
    }


def evaluate_send(settings, jobs):
    ready, blocked = [], []
    for job in jobs:
        try:
            check_send_preconditions(settings, job)
        except ValueError as exc:
            blocked.append({"job_id": job.get("job_id", ""), "reason": str(exc)})
        else:
            ready.append(job.get("job_id", ""))
    return {"ready": ready, "blocked": blocked}


def load_flow(cards_path, detail_paths, settings_path=None):
    cards_html = Path(cards_path).read_text(encoding="utf-8")
    scanned_cards = parse_dom_snapshot(cards_html, dedupe=False)
    cards = dedupe_cards(scanned_cards)
    details = [load_detail_snapshot(Path(path)) for path in detail_paths]
    result = join_cards_and_details(cards, details, scanned_cards=len(scanned_cards))
    settings = OfferPilotSettings.from_dict(
        json.loads(Path(settings_path).read_text(encoding="utf-8")) if settings_path else {}
    )
    result["send_review"] = evaluate_send(settings, result["jobs"])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run an offline OfferPilot review")
    parser.add_argument("cards", type=Path)
    parser.add_argument("details", type=Path, nargs="+")
    parser.add_argument("--settings", type=Path)
    args = parser.parse_args()
    print(json.dumps(load_flow(args.cards, args.details, args.settings), ensure_ascii=False, indent=2))
