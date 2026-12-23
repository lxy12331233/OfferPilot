"""Offline ranking for structured, reviewed job facts. No browser or network access."""
import argparse
import json
from pathlib import Path

DEFAULT = dict(role=35, fit=30, city=15, pay=10, industry=5, size=5)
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
    if set(weights) != set(DEFAULT) or not sum(number(v) for v in weights.values()):
        raise ValueError("Provide six nonnegative weights with a positive total")
    for key in CATEGORIES:
        texts(prefs.get(key, []))
    target = number(prefs.get("pay", 0))
    floor = number(prefs.get("minimum", 0))
    result, seen = [], set()
    for job in data["jobs"]:
        ident = texts([job["job"]])[0]
        if ident in seen:
            raise ValueError("Duplicate job ID")
        seen.add(ident)
        checks = job["checks"]
        if set(checks) != {"met", "failed", "unknown"}:
            raise ValueError("Incomplete checks")
        met, failed, unknown = (texts(checks[k])[:] for k in ("met", "failed", "unknown"))
        if not (met or failed or unknown):
            unknown.append("未核对硬性条件")
        pay = job.get("pay")
        if pay is not None:
            number(pay)
        if floor:
            if pay is None:
                unknown.append("日薪下限待确认")
            elif pay < floor:
                failed.append("报价下限低于最低日薪")
        row = dict(job=ident, met=met, failed=failed, unknown=unknown)
        result.append(row)
        if failed or unknown:
            row.update(tier="跳过" if failed else "待确认")
            continue
        hits, gaps = texts(job["hits"]), texts(job["gaps"])
        if not hits and not gaps:
            row.update(tier="待确认", unknown=["缺少职责对照"])
            continue
        fit = len(hits) / (len(hits) + len(gaps))
        tier = "保底" if fit >= .85 else "匹配" if fit >= .60 else "冲刺"
        factors = {"fit": fit}
        missing = []
        for key in CATEGORIES:
            choices = prefs.get(key, [])
            if not choices:
                continue
            value = job.get(key)
            if not value:
                missing.append(key)
            factors[key] = 1 - choices.index(value)/len(choices) if value in choices else 0
        if target:
            if pay is None:
                missing.append("pay")
            factors["pay"] = min(1, (pay or 0)/target)
        total = sum(weights[k] for k in factors)
        if total == 0:
            raise ValueError("No active weight for specified preferences")
        parts = {k: 100*v*weights[k]/total for k, v in factors.items()}
        row.update(tier=tier, score=round(sum(parts.values()), 1), hits=hits, gaps=gaps,
                   points={k: round(v, 1) for k, v in parts.items()}, missing=missing)
    return sorted(result, key=lambda r: -r.get("score", -1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    print(json.dumps(rank(json.loads(args.file.read_text(encoding="utf-8-sig"))),
                     ensure_ascii=False, indent=2))
