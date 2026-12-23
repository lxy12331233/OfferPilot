"""Private, offline checks. Does not open a browser or authorize sending."""
from collections import Counter
from datetime import datetime, timezone
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path
import argparse
import json
import re

STAGES = ("列表", "初筛", "详情", "评分", "起草", "完成")


def stamp(path, stage):
    log = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    if len(log) >= len(STAGES) or stage != STAGES[len(log)]:
        raise ValueError("每轮用新计时文件，按实际发生顺序标记各阶段")
    log[stage] = datetime.now(timezone.utc).isoformat()
    path.write_text(json.dumps(log, ensure_ascii=False), encoding="utf-8")
    times = [datetime.fromisoformat(x) for x in log.values()]
    return {k: round((end-start).total_seconds(), 2)
            for k,start,end in zip(log,times,times[1:])}


def clean(text):
    return re.sub(r"[\W_]+", "", text.casefold())


def audit(data):
    warnings, bodies, projects = [], {}, Counter()
    facts = data["facts"]
    for row in data["drafts"]:
        job, body = row["job"].strip().casefold(), row["body"].strip()
        if not isinstance(row["uses"], list):
            raise ValueError("uses 应为案例名称数组")
        if not job.strip() or job in bodies or not clean(body):
            raise ValueError("检查重复编号或空正文")
        bodies[job] = clean(body)
        full = row.get("message", body)
        if body not in full:
            warnings.append([job, "完整招呼与受审正文不一致"])
        for phrase in row.get("anchors", []):
            if not isinstance(phrase, str) or not phrase.strip():
                raise ValueError("核对词不能为空")
            if phrase not in full:
                warnings.append([job, "原文关键事实缺失或改变", phrase])
        for phrase in data.get("forbidden", []):
            if phrase and phrase in full:
                warnings.append([job, "个人事实冲突，核实上下文", phrase])
        if row.get("verified") is not True:
            warnings.append([job, "招聘人或历史待核实"])
        if not clean(row["task"]) or clean(row["task"]) not in bodies[job]:
            warnings.append([job, "正文缺少岗位任务关键词"])
        if not row["uses"]:
            warnings.append([job, "未关联事实"])
        for project in set(row["uses"]):
            projects[project] += 1
            if not any(clean(x) and clean(x) in bodies[job] for x in facts.get(project, [])):
                warnings.append([job, "核对证据或改写", project])
        if re.search(r"https?://|github\.com", full, re.I) and not (
                row.get("link_ok") is True and row.get("relevant") is True):
            warnings.append([job, "核对链接授权、平台和岗位相关性"])
    for a,b in combinations(bodies,2):
        score = SequenceMatcher(None,bodies[a],bodies[b],autojunk=False).ratio()
        if score >= .65:
            warnings.append([a,b,"正文近似",round(score,2)])
    for name,count in projects.items():
        if len(bodies) >= 4 and count/len(bodies) > .6:
            warnings.append([name,"案例集中，检查是否有更贴切的经历",count])
    return dict(count=len(bodies), projects=dict(projects), warnings=warnings)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("file", type=Path)
    cli.add_argument("--stage", choices=STAGES)
    args = cli.parse_args()
    result = stamp(args.file,args.stage) if args.stage else audit(
        json.loads(args.file.read_text(encoding="utf-8-sig")))
    print(json.dumps(result,ensure_ascii=False,indent=2))
