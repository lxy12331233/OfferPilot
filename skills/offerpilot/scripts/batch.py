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
    uncertain, companies, review = set(), set(), []
    one_company = data.get("one_company", False)
    if db:
        conn = sqlite3.connect(Path(db).resolve().as_uri() + "?mode=ro", uri=True)
        try:
            for job, person, label in conn.execute("SELECT job,person,label FROM contacts"):
                company = key((label or "").split(" · ")[0])
                if company:
                    companies.add(company)
                    if person.startswith("unverified:"):
                        uncertain.add(company)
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
        if one_company and not key(c.get("company", "")):
            raise ValueError("每家公司只选一个岗位时，须提供公司名")
        if "contacted" in c and type(c["contacted"]) is not bool:
            raise ValueError("contacted 须为布尔值")
        if c.get("contacted") is True:
            companies.add(key(c.get("company", "")))
            jobs.add(ident)
            if person:
                people.add(person)
    for c in sorted(cards, key=lambda x: ("强", "相关", "未知").index(x["fit"])):
        ident = key(c["job"])
        person = key(c.get("person", ""))
        company = key(c.get("company", ""))
        reason = c.get("exclude", "").strip()
        if ident in jobs or person in people:
            reason = "历史记录或已沟通"
        elif person in selected_people:
            reason = '本批同一招聘人'
        elif one_company and company in companies:
            reason = "同公司限选一个"
        elif ident in seen:
            reason = "重复卡片"
        if reason:
            skip.append([c["job"], reason])
            continue
        seen.add(ident)
        if company in uncertain or c.get("ambiguous"):
            review.append(c["job"])
        companies.add(company)
        if person:
            selected_people.add(person)
        if mode == "极速" and c["fit"] != "强":
            hold.append(c["job"])
        else:
            pool.append(c["job"])
    limit = {"极速": n, "标准": n + (n+1)//2, "精细": len(pool)}[mode]
    return dict(mode=mode, scanned=len(cards), inspect=pool[:limit],
                verify_person=review, reserve=pool[limit:], deferred=hold, skipped=skip)


def next_step(queue, checked, target):
    """Only inspect the next card if still needed."""
    order = queue["inspect"] + queue["reserve"]
    if list(checked) != order[:len(checked)] or any(
            v not in ("合格", "跳过", "待确认") for v in checked.values()):
        raise ValueError("按队列顺序登记核验结果")
    if queue["mode"] != "精细" and list(checked.values()).count("合格") >= target:
        return None
    return order[len(checked)] if len(checked) < len(order) else None


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--db", type=Path)
    parser.add_argument("--mode", choices=MODES)
    args = parser.parse_args()
    data = json.loads(args.file.read_text(encoding="utf-8-sig"))
    if args.mode:
        data["mode"] = args.mode
    queue = plan(data, args.db)
    if "checked" in data:
        queue["next"] = next_step(queue, data["checked"], data["target"])
    print(json.dumps(queue,
                     ensure_ascii=False, indent=2))
