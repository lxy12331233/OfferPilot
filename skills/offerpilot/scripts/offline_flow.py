"""Small, human-readable offline review flow.

It joins recorded list cards and detail records, then reports which records
would be allowed into a send review.  It never opens a browser or sends a
message.
"""
import argparse
import json
from pathlib import Path

try:
    from .boss_adapter import dedupe_cards, load_detail_snapshot, load_dom_snapshot, parse_dom_snapshot, validate_detail
    from .boss_send_adapter import load_contact_snapshot, validate_contact
    from .settings import OfferPilotSettings, check_send_preconditions
except ImportError:  # direct execution from the scripts directory
    from boss_adapter import dedupe_cards, load_detail_snapshot, load_dom_snapshot, parse_dom_snapshot, validate_detail
    from boss_send_adapter import load_contact_snapshot, validate_contact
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


def review_jobs(jobs):
    result = []
    for job in jobs:
        issues = [job["load_failed"]] if job.get("load_failed") else validate_detail(job)
        if job.get("contact_loaded"):
            issues.extend(validate_contact(job))
        result.append({"job_id": job.get("job_id", ""),
                       "label": " · ".join(part for part in (job.get("company"), job.get("title")) if part),
                       "issues": issues})
    return result


def load_flow(cards_path, detail_paths, settings_path=None, contact_paths=None):
    cards_html = Path(cards_path).read_text(encoding="utf-8")
    scanned_cards = parse_dom_snapshot(cards_html, dedupe=False)
    cards = dedupe_cards(scanned_cards)
    details = [load_detail_snapshot(Path(path)) for path in detail_paths]
    result = join_cards_and_details(cards, details, scanned_cards=len(scanned_cards))
    contacts = [load_contact_snapshot(Path(path)) for path in (contact_paths or [])]
    contacts_by_id = {item.get("job_id"): item for item in contacts if item.get("job_id")}
    for job in result["jobs"]:
        contact = contacts_by_id.get(job.get("job_id"))
        if contact:
            job.update(contact)
            job["contact_loaded"] = True
    result["opened_contacts"] = len(contacts)
    result["job_review"] = review_jobs(result["jobs"])
    settings = OfferPilotSettings.from_dict(
        json.loads(Path(settings_path).read_text(encoding="utf-8")) if settings_path else {}
    )
    result["send_review"] = evaluate_send(settings, result["jobs"])
    return result


def render_text(result):
    friendly = {
        "send permission is not enabled": "当前模式只读，尚未允许发送",
        "auto greeting state is not confirmed": "自动招呼状态还没确认",
        "automatic greeting is enabled": "平台自动招呼已开启",
        "conversation state is not confirmed": "历史沟通状态还没核对",
        "existing conversation blocks sending": "已有历史沟通，先不要重复联系",
        "risk or verification signal requires manual review": "页面有风险信号，需要人工核对",
        "page requires security or login verification": "页面需要安全验证或重新登录",
    }
    lines = [
        f"扫描 {result['scanned_cards']} 张卡片，排重后 {result['deduped_cards']} 张，打开 {result['opened_details']} 个详情。",
        "发送前检查：",
    ]
    if result.get("opened_contacts"):
        lines.insert(1, f"读取 {result['opened_contacts']} 个联系页回执。")
    for item in result.get("job_review", []):
        if item["issues"]:
            lines.append(f"- {item['label'] or item['job_id']}：" + "、".join(item["issues"]))
        else:
            lines.append(f"- {item['label'] or item['job_id']}：详情字段已读取")
    ready = result["send_review"].get("ready", [])
    blocked = result["send_review"].get("blocked", [])
    if ready:
        lines.append("- 可以进入确认：" + "、".join(ready))
    if blocked:
        for item in blocked:
            reason = friendly.get(item["reason"], item["reason"])
            lines.append(f"- 暂停 {item['job_id']}：{reason}")
    if not ready and not blocked:
        lines.append("- 没有可进入确认的岗位")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run an offline OfferPilot review")
    parser.add_argument("cards", type=Path)
    parser.add_argument("details", type=Path, nargs="+")
    parser.add_argument("--settings", type=Path)
    parser.add_argument("--contacts", type=Path, nargs="*", help="联系页回执 fixture，可重复传入")
    parser.add_argument("--json", action="store_true", help="输出机器可读 JSON")
    args = parser.parse_args()
    result = load_flow(args.cards, args.details, args.settings, args.contacts)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render_text(result))
