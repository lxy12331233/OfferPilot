"""Turn host-extracted CV facts and questionnaire answers into a private draft."""
import argparse
import json
from pathlib import Path

GROUPS = {
    "求职方向": ("类型", "平台", "岗位", "城市"),
    "教育与经历": ("教育背景", "技能", "项目分工"),
    "时间安排": ("到岗时间", "每周天数", "实习时长"),
    "其他偏好（选答）": ("薪资", "行业", "公司规模", "排除项"),
}
FIELDS = [key for group in GROUPS.values() for key in group]
MULTI = {"平台", "岗位", "城市", "行业", "公司规模"}
SKIP = {"跳过", "暂不确定", "未确认", "未知"}


def clean(key, value):
    if value is None:
        return None
    if isinstance(value, str):
        value = value.strip()
        if not value or value in SKIP:
            return None
    if key in MULTI:
        if isinstance(value, str):
            value = [value]
        if not isinstance(value, list) or not all(isinstance(v, str) and v.strip()
                                                  for v in value):
            raise ValueError(key)
        return list(dict.fromkeys(v.strip() for v in value if v.strip() not in SKIP)) or None
    if not isinstance(value, str):
        raise ValueError(key)
    return value


def draft(data):
    if not isinstance(data, dict) or set(data) - {"简历", "回答", "冲突确认"}:
        raise ValueError("输入应为简历、回答、冲突确认")
    cv, answers, resolved = (data.get(k, {}) for k in ("简历", "回答", "冲突确认"))
    for source in (cv, answers, resolved):
        if not isinstance(source, dict) or set(source) - set(FIELDS):
            raise ValueError("请检查档案字段")
    facts, conflicts, skipped = {}, {}, []
    kind = clean("类型", answers.get("类型"))
    if kind not in ("实习", "全职", "校招全职", "两者"):
        kind = None
    for key in FIELDS:
        if key == "平台":
            platforms = clean(key, answers.get(key))
            if platforms and "不限" not in platforms:
                facts[key] = {"内容":platforms, "来源":"回答"}
            continue
        if key == "类型":
            if kind:
                facts[key] = {"内容": kind, "来源": "回答"}
            continue
        if kind in ("全职", "校招全职") and key in ("每周天数", "实习时长"):
            continue
        a, b = clean(key, cv.get(key)), clean(key, answers.get(key))
        if key == "到岗时间" and kind != "实习" and cv.get("类型") == "实习":
            a = None
        if key in ("岗位", "城市") and b:
            a = None
        if isinstance(answers.get(key), str) and answers[key].strip() in SKIP:
            skipped.append(key)
            continue
        if a and b and a != b:
            if key not in resolved:
                conflicts[key] = {"简历": a, "回答": b}
                continue
            value, origin = clean(key, resolved[key]), "冲突确认"
        else:
            value, origin = (b, "回答") if b else (a, "简历")
        if value:
            facts[key] = {"内容": value, "来源": origin}
    questions = {}
    for group, keys in GROUPS.items():
        missing = [k for k in keys if k not in facts and k not in conflicts and k not in skipped]
        if group == "时间安排" and facts.get("类型", {}).get("内容") in ("全职", "校招全职"):
            missing = [k for k in missing if k == "到岗时间"]
        if missing:
            questions[group] = missing
    prefs = {dest: facts[k]["内容"] for k, dest in
             [("岗位","role"), ("城市","city"), ("行业","industry"), ("公司规模","size")]
             if k in facts and facts[k]["内容"] != ["不限"]}
    result = {"状态":"草稿", "档案":facts, "冲突":conflicts, "问卷":questions,
            "已跳过":skipped, "排序偏好草稿":prefs}
    pending = [k for k in ("类型", "平台") if k not in facts]
    result["搜索前待确认"] = pending
    if pending:
        result["状态"] = "待确认搜索范围"
        result["问卷"]["求职方向"] = pending
    # Keep the full questionnaire for compatibility, never present it as one form.
    location = [] if "城市" in facts or "城市" in skipped else ["城市"]
    basic = pending + location
    if basic:
        ask = basic
    elif conflicts:
        ask = list(conflicts)
    elif not any(k in facts or k in skipped for k in ("岗位", "教育背景", "项目分工", "技能")):
        ask = ["简历或一件做过的事（可跳过）"]
    else:
        ask = questions.get("时间安排", [])
    result["本轮只问"] = ask[:3]
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("file", type=Path)
    raw = json.loads(cli.parse_args().file.read_text(encoding="utf-8-sig"))
    print(json.dumps(draft(raw), ensure_ascii=False, indent=2))
