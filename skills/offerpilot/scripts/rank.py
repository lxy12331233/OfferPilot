"""Offline ranking for structured, reviewed job facts. No browser or network access."""
import argparse
import json
from pathlib import Path

DEFAULT = dict(fit=35, skills=20, work=20, role=10, city=5, pay=5, industry=5, size=0)
LEGACY = set(DEFAULT) - {"skills", "work"}


def assess(items):
    """One unique requirement per row. Evidence must be supplied by the reviewer."""
    if not isinstance(items, list) or not items:
        raise ValueError("缺少证据对照行")
    seen, score = set(), 0
    for row in items:
        requirement, grade, proof = row
        name = texts([requirement])[0].strip().casefold()
        if name in seen or grade not in ("直接", "迁移", "缺口"):
            raise ValueError("请去掉重复要求并核实证据等级")
        seen.add(name)
        texts([proof])
        score += {"直接": 1, "迁移": .5, "缺口": 0}[grade]
    return score / len(items)
CATEGORIES = ("role", "city", "industry", "size")


def texts(values):
    if not isinstance(values, list) or not all(isinstance(x, str) and x.strip() for x in values):
        raise ValueError("Expected a list of nonempty strings")
    return values


def number(x):
    if type(x) not in (float, int) or not 0 <= x <= 10**9:
        raise ValueError("Invalid number")
    return x


def rank(data):
    prefs = data["preferences"]
    weights = prefs.get("weights", DEFAULT)
    if set(weights) == LEGACY:
        weights = dict(weights, skills=20, work=20)
    if set(weights) != set(DEFAULT) or not sum(number(v) for v in weights.values()):
        raise ValueError("Provide eight nonnegative weights with a positive total")
    for key in CATEGORIES:
        texts(prefs.get(key, []))
    target = number(prefs.get("pay", 0))
    floor = number(prefs.get("minimum", 0))
    result, seen = [], set()
    for job in data["jobs"]:
        ident = texts([job["job"]])[0]
        if ident.strip().casefold() in seen:
            raise ValueError("Duplicate job ID")
        seen.add(ident.strip().casefold())
        checks = job["checks"]
        if set(checks) != {"met", "failed", "unknown"}:
            raise ValueError("Incomplete checks")
        met, failed, unknown = (texts(checks[k])[:] for k in ("met", "failed", "unknown"))
        if not (met or failed or unknown):
            unknown.append("未核对硬性条件")
        # Compare the list extracted from the JD against explicitly checked facts.
        for requirement in texts(job.get("required", [])):
            if requirement not in met + failed + unknown:
                unknown.append(requirement)
        if job.get("identity_pending"):
            unknown.append("招聘人身份待核实")
        pay = job.get("pay")
        if pay is not None:
            number(pay)
        if floor:
            if pay is None:
                unknown.append("日薪下限待确认")
            elif pay < floor:
                failed.append("报价下限低于最低日薪")
        row = dict(job=ident, eligible=False, met=met, failed=failed, unknown=unknown)
        result.append(row)
        if failed or unknown:
            row.update(tier="跳过" if failed else "待确认")
            continue
        missing = []
        evidence = job.get("evidence")
        if evidence is not None:
            if set(evidence) != {"fit", "skills", "work"}:
                raise ValueError("须逐项提供职责、技能、项目证据")
            factors = {k: assess(v) for k, v in evidence.items()}
            hits = [r[0] for r in evidence["fit"] if r[1] != "缺口"]
            gaps = [r[0] for r in evidence["fit"] if r[1] == "缺口"]
            row["evidence"] = evidence
        else:
            hits, gaps = texts(job["hits"]), texts(job["gaps"])
            if not hits and not gaps:
                row.update(tier="待确认", unknown=["缺少职责对照"])
                continue
            factors = dict(fit=len(hits)/(len(hits)+len(gaps)), skills=0, work=0)
            missing.extend(["skills", "work"])
        fit = factors["fit"]
        cap = 39 if not fit else 59 if fit < .6 or not factors["work"] or not factors["skills"] else 100
        tier = "低相关" if not fit else "冲刺" if cap < 100 else "匹配"
        if cap == 100 and min(factors.values()) >= .85:
            tier = "高度匹配"
        for key in CATEGORIES:
            choices = prefs.get(key, [])
            if not choices or not weights[key]:
                continue
            value = job.get(key)
            if not value:
                missing.append(key)
            factors[key] = 0
            if value in choices:
                factors[key] = 1 if key in prefs.get("equal", []) else 1 - choices.index(value)/len(choices)
        if target:
            if pay is None:
                missing.append("pay")
            factors["pay"] = min(1, (pay or 0)/target)
        total = sum(weights[k] for k in factors)
        if total == 0:
            raise ValueError("No active weight for specified preferences")
        parts = {k: 100*v*weights[k]/total for k, v in factors.items()}
        raw = round(sum(parts.values()), 1)
        row.update(tier=tier, score=min(raw, cap), raw=raw, cap=cap,
                   eligible=bool(fit and evidence), hits=hits, gaps=gaps,
                   points={k: round(v, 1) for k, v in parts.items()}, missing=missing)
    return sorted(result, key=lambda r: -r.get("score", -1))


def shortlist(rows, target):
    if type(target) is not int or target < 1:
        raise ValueError("需提供正整数目标")
    accepted = [r for r in rows if r["eligible"]]
    selected = accepted[:target]
    return {"推荐": [dict(job=r["job"], tier=r["tier"], score=r["score"]) for r in selected],
            "待确认": [r["job"] for r in rows if r["tier"] == "待确认"],
            "缺口": target-len(selected), "候补": [r["job"] for r in accepted[target:]]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--target", type=int)
    args = parser.parse_args()
    data = json.loads(args.file.read_text(encoding="utf-8-sig"))
    if args.target is not None and any("required" not in j for j in data["jobs"]):
        parser.error("生成推荐前请从每个岗位原文提取 required；无硬要求时填空数组")
    rows = rank(data)
    result = rows if args.target is None else {"汇总":shortlist(rows,args.target), "明细":rows}
    print(json.dumps(result, ensure_ascii=False, indent=2))
