"""Local follow-up history and descriptive comparison for track.py ledgers."""
import argparse
import sqlite3
from collections import defaultdict
from datetime import date
from pathlib import Path

SENT = {"default_only", "sent", "delivered", "read"}
METRICS = ("已读", "回复", "索取简历")
STAGES = ("已联系", "回复", "索取简历", "已发简历", "初面", "复试", "Offer", "结束")
EVENTS = ("已读", "已核查", *STAGES[1:])


def report(rows, events, variants):
    groups = defaultdict(list)
    details = []
    for job, label, state in rows:
        if state not in SENT:
            continue
        group = "仅默认" if state == "default_only" else variants.get(job, "定制未分组")
        facts = events[job].copy()
        if state == "read":
            facts.setdefault("已读", "")
        groups[group].append(facts)
        stage = next((s for s in reversed(STAGES) if s in facts), "已联系")
        details.append((job, label, group, stage, max(facts.values(), default="") or "—"))
    out = ["# 求职进度", "", "按已确认发出招呼的岗位统计。每格为已确认数 / 已联系数（占比）。",
           "未核查不能视为未回复。无核查或对应正向记录时显示 —。分组结果仅供观察。",
           "", "|话术|已联系|已核查|已读|回复|索取简历|初面|复试|Offer|",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    total = [x for values in groups.values() for x in values]
    def line(values):
        return "|" + "|".join(str(v).replace("|", "／").replace("\n", " ") for v in values) + "|"
    for name, items in [("合计", total), *sorted(groups.items())]:
        n = len(items)
        checked = sum("已核查" in x for x in items)
        cells = [name, n, checked]
        for key in (*METRICS, "初面", "复试", "Offer"):
            count = sum(key in x for x in items)
            cells.append(f"{count}/{n} ({count/n:.1%})" if count or checked else "—")
        out.append(line(cells))
    out.extend(["", f"另有 {len(rows)-len(total)} 条历史或发送未确认记录，未计入。", "",
                "|岗位编号|公司与岗位|话术|当前阶段|最近登记|", "|---|---|---|---|---|"])
    return "\n".join(out + [line(row) for row in details])


def summary(rows, events):
    """Return a short Chinese brief for a user who does not need the table."""
    sent_rows = [(job, facts) for job, _, state in rows
                 if state in SENT for facts in [events[job]]]
    total = len(sent_rows)
    checked = sum("已核查" in facts for _, facts in sent_rows)
    read = sum("已读" in facts for _, facts in sent_rows)
    replied = sum("回复" in facts for _, facts in sent_rows)
    resumes = sum("索取简历" in facts for _, facts in sent_rows)
    stages = defaultdict(int)
    for _, facts in sent_rows:
        stages[next((stage for stage in reversed(STAGES) if stage in facts), "已联系")] += 1
    stage_text = "、".join(f"{name}{count}个" for name, count in stages.items()) or "暂无"
    pending = total - checked
    if not total:
        next_step = "先完成一批岗位核验，再决定是否建立发送批次"
    elif pending:
        next_step = "先核对还没有完成状态检查的岗位"
    elif replied:
        next_step = "优先整理已回复岗位的下一步"
    elif read:
        next_step = "查看已读未回复岗位，决定是否需要人工跟进"
    else:
        next_step = "等待或补录平台可见状态，不自动发送跟进消息"
    return (f"已联系 {total} 个岗位，已核查 {checked} 个。"
            f"已读 {read} 个，回复 {replied} 个，索取简历 {resumes} 个。"
            f"待核查 {pending} 个。当前阶段：{stage_text}。下一步：{next_step}。")


def run(path, action="report", job="", value="", day=None):
    db = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=rw", uri=True)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            rows = db.execute("SELECT job,label,state FROM contacts ORDER BY rowid").fetchall()
            db.execute("CREATE TABLE IF NOT EXISTS followup(job TEXT,event TEXT,day TEXT,PRIMARY KEY(job,event))")
            db.execute("CREATE TABLE IF NOT EXISTS variants(job TEXT PRIMARY KEY,name TEXT)")
            if action not in ("report", "summary"):
                job = job.strip().casefold()
                state = {j:s for j,_,s in rows}.get(job)
                if state not in SENT:
                    raise ValueError("请先核实岗位和发送状态")
                if action == "group":
                    value = value.strip()
                    if state == "default_only" or not value or value in ("仅默认", "合计"):
                        raise ValueError("仅为定制消息设置有效分组")
                    db.execute("INSERT OR REPLACE INTO variants VALUES(?,?)", (job, value))
                elif action in ("add", "undo") and value in EVENTS:
                    if action == "undo":
                        db.execute("DELETE FROM followup WHERE job=? AND event=?", (job, value))
                    else:
                        stamp = date.fromisoformat(day) if day else date.today()
                        if stamp > date.today():
                            raise ValueError("不能提前登记尚未发生的结果")
                        db.execute("INSERT OR REPLACE INTO followup VALUES(?,?,?)", (job,value,stamp.isoformat()))
                else:
                    raise ValueError("未知操作或阶段")
            events = defaultdict(dict)
            for key, event, stamp in db.execute("SELECT job,event,day FROM followup"):
                events[key][event] = stamp
            if action == "summary":
                return summary(rows, events)
            return report(rows, events, dict(db.execute("SELECT job,name FROM variants")))
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("report")
    sub.add_parser("summary")
    for verb in ("add", "undo", "group"):
        cmd = sub.add_parser(verb)
        cmd.add_argument("job")
        cmd.add_argument("value", choices=None if verb == "group" else EVENTS)
        if verb == "add":
            cmd.add_argument("--day")
    print(run(**vars(parser.parse_args())))
