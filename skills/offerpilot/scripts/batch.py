"""Plan detail reads from visible cards. No browser access or messaging."""
import argparse
import json
import sqlite3
from pathlib import Path

MODES = ("极速", "标准", "精细")


def key(value):
    return " ".join(value.casefold().split())


def plan(data, db=None):
    mode = data.get("mode", "标准")
    n = data["target"]
    if mode not in MODES or type(n) is not int or n < 1:
        raise ValueError("请选择极速、标准或精细并提供正整数目标")
    jobs, people = set(), set()
    if db:
        conn = sqlite3.connect(Path(db).resolve().as_uri() + "?mode=ro", uri=True)
        try:
            for job, person in conn.execute("SELECT job,person FROM contacts"):
                jobs.add(key(job))
                people.add(key(person))
        finally:
            conn.close()
    cards = data["cards"]
    if not isinstance(cards, list):
        raise ValueError("cards 应为数组")
    seen, selected_people, skip, pool, hold = set(), set(), [], [], []
    for c in cards:
        ident = key(c["job"])
        person = key(c.get("person", ""))
        if not ident or c["fit"] not in ("强", "相关", "未知"):
            raise ValueError("检查卡片编号和匹配等级")
        if not isinstance(c.get("exclude", ""), str):
            raise ValueError("请用文字注明排除原因")
        if c.get("contacted") is True:
            jobs.add(ident)
            if person:
                people.add(person)
    for c in sorted(cards, key=lambda x: ("强", "相关", "未知").index(x["fit"])):
        ident = key(c["job"])
        person = key(c.get("person", ""))
        reason = c.get("exclude", "").strip()
        if ident in jobs or person in people:
            reason = "历史记录或已沟通"
        elif person in selected_people:
            reason = '本批同一招聘人'
        elif ident in seen:
            reason = "重复卡片"
        if reason:
            skip.append([c["job"], reason])
            continue
        seen.add(ident)
        if person:
            selected_people.add(person)
        if mode == "极速" and c["fit"] != "强":
            hold.append(c["job"])
        else:
            pool.append(c["job"])
    limit = {"极速": n, "标准": n + (n+1)//2, "精细": len(pool)}[mode]
    return dict(mode=mode, scanned=len(cards), inspect=pool[:limit],
                reserve=pool[limit:], deferred=hold, skipped=skip)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--db", type=Path)
    parser.add_argument("--mode", choices=MODES)
    args = parser.parse_args()
    data = json.loads(args.file.read_text(encoding="utf-8-sig"))
    if args.mode:
        data["mode"] = args.mode
    print(json.dumps(plan(data, args.db),
                     ensure_ascii=False, indent=2))
