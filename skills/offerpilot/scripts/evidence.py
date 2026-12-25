"""Render evidence-chain records into a readable Markdown view."""
import argparse,json
from pathlib import Path

def render(data):
    rows=[]
    for job in data.get("jobs",data if isinstance(data,list) else []):
        ev=job.get("evidence",{})
        rows.append(f"## {job.get('company','')} · {job.get('title',job.get('job',''))}")
        rows.append(f"状态：{job.get('tier',job.get('status','待核验'))}")
        for group,label in (("fit","职责"),("skills","技能"),("work","项目成果")):
            rows.append(f"### {label}")
            for req,grade,proof in ev.get(group,[]): rows.append(f"- {grade}｜{req}｜依据：{proof}")
        checks=job.get("checks",{})
        rows.append("### 硬性条件")
        rows.append(f"- 满足：{'、'.join(checks.get('met',[])) or '无'}")
        rows.append(f"- 不符：{'、'.join(checks.get('failed',[])) or '无'}")
        rows.append(f"- 待核：{'、'.join(checks.get('unknown',[])) or '无'}\n")
    return "\n".join(rows)
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("file",type=Path); args=p.parse_args(); print(render(json.loads(args.file.read_text(encoding="utf-8-sig"))))
