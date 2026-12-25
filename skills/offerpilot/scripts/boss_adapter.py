"""Runnable BOSS browser adapter."""
import argparse, json, re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

BOSS_HOME = "https://www.zhipin.com/web/geek/jobs"
CARD_SELECTORS = ("li.job-card-wrapper", "div.job-card-wrapper", "div.job-card-box", "a.job-card-left")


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


def parse_dom_snapshot(html):
    """Parse a recorded fixture without Playwright or a network connection."""
    parser = _SnapshotParser()
    parser.feed(html)
    return dedupe_cards(parser.cards)


def load_dom_snapshot(path):
    return parse_dom_snapshot(path.read_text(encoding="utf-8"))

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
            details.append({**card, "raw_text": clean(detail.locator("body").inner_text()), "required": [], "responsibilities": [], "skills": []})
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
