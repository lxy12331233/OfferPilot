"""Runnable BOSS browser adapter."""
import argparse, json, re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

BOSS_HOME = "https://www.zhipin.com/web/geek/jobs"
CARD_SELECTORS = ("li.job-card-wrapper", "div.job-card-wrapper", "div.job-card-box", "a.job-card-left")
DETAIL_FIELDS = ("required", "responsibilities", "skills", "duration", "raw_text")
CARD_FIELDS = ("job_id", "company", "title", "city", "salary", "attendance", "status", "person_hint", "url")
CARD_STATUSES = {"new", "continued", "contacted", "closed", "unknown"}


class _SnapshotParser(HTMLParser):
    """Read the small, recorded DOM contract used by offline tests."""
    def __init__(self):
        super().__init__()
        self.cards = []
        self.current = None
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("data-job-id"):
            self.current = {"job_id": attrs["data-job-id"],
                            "url": attrs.get("data-url", ""),
                            "company": attrs.get("data-company", ""),
                            "title": attrs.get("data-title", ""),
                            "city": attrs.get("data-city", ""),
                            "salary": attrs.get("data-salary", ""),
                            "attendance": attrs.get("data-attendance", ""),
                            "status": attrs.get("data-status", "new"),
                            "person_hint": attrs.get("data-person", "")}
            self.text = []

    def handle_data(self, data):
        if self.current is not None:
            self.text.append(data)

    def handle_endtag(self, tag):
        if self.current is not None and tag in ("article", "li"):
            self.cards.append(normalize_card(self.current))
            self.current = None
            self.text = []


def parse_dom_snapshot(html, dedupe=True):
    """Parse a recorded fixture without Playwright or a network connection."""
    parser = _SnapshotParser()
    parser.feed(html)
    return dedupe_cards(parser.cards) if dedupe else parser.cards


def load_dom_snapshot(path):
    return parse_dom_snapshot(path.read_text(encoding="utf-8"))


def _json_list(value):
    if not value:
        return []
    try:
        parsed = json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return [clean(part) for part in value.split("|") if clean(part)]
    if not isinstance(parsed, list):
        return []
    return [clean(item) for item in parsed if isinstance(item, str) and clean(item)]


def _optional_bool(value):
    value = clean(value).casefold()
    if value == "true":
        return True
    if value == "false":
        return False
    return None


class _DetailSnapshotParser(HTMLParser):
    """Parse a recorded detail DOM with explicit, visible data attributes."""
    def __init__(self):
        super().__init__()
        self.attrs = {}
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("data-job-id") and not self.attrs:
            self.attrs = attrs

    def handle_data(self, data):
        self.text.append(data)


def parse_detail_snapshot(html, card=None):
    parser = _DetailSnapshotParser()
    parser.feed(html)
    attrs = parser.attrs
    if not attrs.get("data-job-id"):
        raise ValueError("detail snapshot is missing data-job-id")
    detail = dict(card or {})
    detail.update({
        "job_id": normalize_card({"job_id": attrs["data-job-id"]})["job_id"],
        "person_id": clean(attrs.get("data-person-id")),
        "person_name": clean(attrs.get("data-person-name")),
        "history": _optional_bool(attrs.get("data-history")),
        "continued": _optional_bool(attrs.get("data-continued")),
        "auto_greeting_enabled": _optional_bool(attrs.get("data-auto-greeting-enabled")),
        "page_status": clean(attrs.get("data-page-status", "unknown")),
        "required": _json_list(attrs.get("data-required")),
        "responsibilities": _json_list(attrs.get("data-responsibilities")),
        "skills": _json_list(attrs.get("data-skills")),
        "duration": clean(attrs.get("data-duration")),
        "raw_text": clean(" ".join(parser.text)),
    })
    detail["auto_greeting_confirmed"] = _optional_bool(attrs.get("data-auto-greeting-confirmed"))
    return detail


def load_detail_snapshot(path, card=None):
    return parse_detail_snapshot(path.read_text(encoding="utf-8"), card=card)


def validate_detail(detail):
    """Return plain-language contract issues without guessing missing values."""
    issues = []
    if not isinstance(detail, dict) or not detail.get("job_id"):
        issues.append("缺少稳定岗位编号")
        return issues
    for field in DETAIL_FIELDS:
        if field not in detail:
            issues.append(f"缺少详情字段 {field}")
    for field in ("required", "responsibilities", "skills"):
        if field in detail and not isinstance(detail[field], list):
            issues.append(f"详情字段 {field} 格式不正确")
    if not detail.get("duration"):
        issues.append("实习时长未确认")
    if not detail.get("person_id"):
        issues.append("招聘人身份待核对")
    if detail.get("history") is None or detail.get("continued") is None:
        issues.append("历史沟通状态待核对")
    if detail.get("auto_greeting_confirmed") is not True:
        issues.append("自动招呼状态待核对")
    return issues


def extract_detail_page(page, card):
    """Read the adapter's explicit detail attributes from a visible page."""
    raw_text = clean(page.locator("body").inner_text())
    root = page.locator("[data-offerpilot-detail]")
    if not root.count():
        return {**card, "raw_text": raw_text, "required": [],
                "responsibilities": [], "skills": [], "duration": "",
                "person_id": "", "person_name": "", "history": False,
                "continued": None, "auto_greeting_enabled": None,
                "auto_greeting_confirmed": None, "page_status": "unknown"}
    attrs = {name: root.get_attribute(name) or "" for name in (
        "data-job-id", "data-person-id", "data-person-name", "data-history",
        "data-continued", "data-auto-greeting-enabled", "data-auto-greeting-confirmed",
        "data-page-status", "data-required", "data-responsibilities", "data-skills",
        "data-duration")}
    detail = parse_detail_snapshot(
        '<main data-job-id="{}" data-person-id="{}" data-person-name="{}" '
        'data-history="{}" data-continued="{}" data-auto-greeting-enabled="{}" '
        'data-auto-greeting-confirmed="{}" data-page-status="{}" data-required="{}" '
        'data-responsibilities="{}" data-skills="{}" data-duration="{}"></main>'.format(
            *[str(attrs[key]).replace('"', '&quot;') for key in attrs]), card=card)
    detail["raw_text"] = raw_text
    return detail

def clean(value):
    return re.sub(r"\s+", " ", value or "").strip()

def normalize_card(raw, source="boss"):
    url = clean(raw.get("url"))
    job_id = clean(raw.get("job_id"))
    if not job_id and url:
        match = re.search(r"job_detail/([^/?#]+)", url)
        job_id = match.group(1) if match else url.rstrip("/").split("/")[-1]
    if job_id and not job_id.startswith(source + ":"):
        job_id = f"{source}:{job_id}"
    return {"job_id": job_id, "source": source,
            **{key: clean(raw.get(key)) for key in ("company", "title", "city", "salary", "attendance", "status", "person_hint", "url")}}

def dedupe_cards(cards):
    seen, result = set(), []
    for card in cards:
        key = (card.get("job_id") or card.get("url") or "").casefold()
        if key and key not in seen:
            seen.add(key)
            result.append(card)
    return result


def validate_card(card):
    """Return contract issues for one visible list card."""
    if not isinstance(card, dict):
        return ["岗位卡片格式不正确"]
    issues = [f"缺少列表字段 {field}" for field in CARD_FIELDS if not card.get(field)]
    if card.get("status") and card["status"] not in CARD_STATUSES:
        issues.append("岗位状态不在协议范围内")
    return issues

def scan_page(page, limit=50):
    current_url = page.url or ""
    body_text = clean(page.locator("body").inner_text())
    if "_security_check" in current_url or "安全验证" in body_text or "请完成验证" in body_text:
        raise RuntimeError("BOSS 返回安全校验页。请在可见浏览器中完成登录或验证后再运行适配器。适配器不会绕过校验。")
    cards = []
    for selector in CARD_SELECTORS:
        locator = page.locator(selector)
        count = min(locator.count(), limit)
        if count:
            for index in range(count):
                node = locator.nth(index)
                href = node.get_attribute("href") or ""
                if href.startswith("/"):
                    href = urljoin("https://www.zhipin.com", href)
                cards.append(normalize_card({"title": clean(node.inner_text()), "url": href, "status": "new"}))
            break
    if not cards:
        links = page.locator('a[href*="/job_detail/"]')
        count = min(links.count(), limit)
        for index in range(count):
            node = links.nth(index)
            href = node.get_attribute("href") or ""
            if href.startswith("/"):
                href = urljoin("https://www.zhipin.com", href)
            cards.append(normalize_card({"title": clean(node.inner_text()), "url": href, "status": "new"}))
    return dedupe_cards(cards)

def open_details(page, cards, limit=10):
    details = []
    for card in cards[:limit]:
        if not card.get("url"):
            continue
        detail = page.context.new_page()
        try:
            detail.goto(card["url"], wait_until="domcontentloaded", timeout=20000)
            detail.wait_for_timeout(800)
            details.append(extract_detail_page(detail, card))
        except Exception as exc:
            details.append({**card, "load_failed": clean(str(exc))})
        finally:
            detail.close()
    return details

def run(args):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit("需要先安装 Playwright：python -m pip install playwright") from exc
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch_persistent_context(args.profile, headless=False)
        page = browser.pages[0] if browser.pages else browser.new_page()
        page.goto(args.url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(args.wait_ms)
        cards = scan_page(page, args.limit)
        result = {"source": "boss", "url": args.url, "cards": cards, "opened_details": 0}
        if args.details:
            result["details"] = open_details(page, cards, args.detail_limit)
            result["opened_details"] = len(result["details"])
        Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        browser.close()
        return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=BOSS_HOME)
    parser.add_argument("--profile", default=str(Path.home() / ".offerpilot" / "boss-profile"))
    parser.add_argument("--output", default="browser_page.json")
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--detail-limit", type=int, default=10)
    parser.add_argument("--wait-ms", type=int, default=1500)
    print(json.dumps(run(parser.parse_args()), ensure_ascii=False, indent=2))
