"""Local job pool for incremental search and review."""
import argparse, json, sqlite3
from pathlib import Path
STATES=("new","queued","reviewed","eligible","待确认","skipped","contacted","closed","expired")
def connect(path):
    db=sqlite3.connect(path); db.row_factory=sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS jobs(
      job_id TEXT PRIMARY KEY, source TEXT NOT NULL, company TEXT, title TEXT,
      city TEXT, salary TEXT, attendance TEXT, status TEXT NOT NULL,
      person_hint TEXT, url TEXT, reason TEXT, evidence_json TEXT,
      updated_utc TEXT DEFAULT CURRENT_TIMESTAMP,
      last_seen_utc TEXT DEFAULT CURRENT_TIMESTAMP)""")
    columns = {row[1] for row in db.execute("PRAGMA table_info(jobs)")}
    if "last_seen_utc" not in columns:
        db.execute("ALTER TABLE jobs ADD COLUMN last_seen_utc TEXT")
        db.execute("UPDATE jobs SET last_seen_utc=updated_utc WHERE last_seen_utc IS NULL")
    return db
def ingest(db,cards):
    default_source=cards.get("source","") if isinstance(cards,dict) else ""
    if isinstance(cards,dict): cards=cards.get("cards")
    if not isinstance(cards,list): raise ValueError("cards must be a list")
    for c in cards:
        source=c.get("source") or default_source if isinstance(c,dict) else ""
        if not isinstance(c,dict) or not c.get("job_id") or not source: raise ValueError("每张岗位卡片必须包含 job_id 和 source")
        status=c.get("status","new")
        if status not in STATES: raise ValueError("invalid status")
        values=tuple(c.get(k,"") for k in ("job_id","company","title","city","salary","attendance","status","person_hint","url"))
        db.execute("""INSERT INTO jobs(job_id,source,company,title,city,salary,attendance,status,person_hint,url)
          VALUES(?,?,?,?,?,?,?,?,?,?) ON CONFLICT(job_id) DO UPDATE SET company=excluded.company,title=excluded.title,city=excluded.city,salary=excluded.salary,attendance=excluded.attendance,person_hint=excluded.person_hint,url=excluded.url,updated_utc=CURRENT_TIMESTAMP,last_seen_utc=CURRENT_TIMESTAMP""",(values[0],source,*values[1:]))
    return {"ingested":len(cards)}
def run(path,action,input_file=None,status=None,limit=50,job_id=None,reason="",source=None,expire_before=None):
    db=connect(path)
    try:
        with db:
            if action=="ingest": return ingest(db,json.loads(Path(input_file).read_text(encoding="utf-8-sig")))
            if action=="update":
                if not job_id or status not in STATES: raise ValueError("需要 job_id 和合法 status")
                cur=db.execute("UPDATE jobs SET status=?,reason=?,updated_utc=CURRENT_TIMESTAMP WHERE job_id=?",(status,reason,job_id))
                if cur.rowcount!=1: raise ValueError("岗位不存在")
                return {"updated":job_id,"status":status}
            if action=="expire":
                if not source or not expire_before:
                    raise ValueError("需要 source 和 expire_before")
                cur=db.execute("UPDATE jobs SET status='expired',updated_utc=CURRENT_TIMESTAMP WHERE source=? AND COALESCE(last_seen_utc,updated_utc) < ? AND status NOT IN ('closed','expired')",(source,expire_before))
                return {"expired":cur.rowcount,"source":source,"before":expire_before}
            if action=="list":
                q="SELECT * FROM jobs"; args=[]
                if status: q+=" WHERE status=?"; args.append(status)
                q+=" ORDER BY updated_utc DESC LIMIT ?"; args.append(limit)
                return [dict(r) for r in db.execute(q,args)]
            if action=="next": return [dict(r) for r in db.execute("SELECT * FROM jobs WHERE status IN ('new','queued','待确认') ORDER BY updated_utc LIMIT ?",(limit,))]
            raise ValueError("unknown action")
    finally: db.close()
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("path",type=Path); sub=p.add_subparsers(dest="action",required=True)
    a=sub.add_parser("ingest"); a.add_argument("input_file",type=Path)
    a=sub.add_parser("update"); a.add_argument("job_id"); a.add_argument("status",choices=STATES); a.add_argument("--reason",default="")
    a=sub.add_parser("expire"); a.add_argument("--source",required=True); a.add_argument("--before",dest="expire_before",required=True)
    for name in ("list","next"):
        a=sub.add_parser(name); a.add_argument("--status"); a.add_argument("--limit",type=int,default=50)
    args=vars(p.parse_args()); print(json.dumps(run(**args),ensure_ascii=False,indent=2))






