"""BOSS contact-page adapter.

The adapter keeps page observation separate from the local batch ledger.  It
can read a contact page and, when the host explicitly opts into live mode,
fill and submit a message using stable selectors.  Tests use recorded HTML or
small page doubles and never contact BOSS.
"""
import json
import re
from html.parser import HTMLParser
from typing import Any, Mapping, Optional

from .settings import OfferPilotSettings, check_send_preconditions


CONTACT_FIELDS = (
    "job_id", "person_id", "person_name", "history", "continued",
    "auto_greeting_enabled", "auto_greeting_confirmed", "page_status",
)

# Selectors observed on the BOSS job detail page.  The data contract remains
# the preferred path for fixtures and future page versions.  These fallbacks
# only read visible text and deliberately leave contact-only fields unknown.
BOSS_RECRUITER_SELECTORS = (
    ".job-boss-info .name", ".job-boss-info .boss-name",
    ".job-boss-info .name-box", ".job-boss-info",
)
BOSS_CONTACT_STATUS_SELECTORS = (
    'a:has-text("继续沟通")', 'button:has-text("继续沟通")',
    'a:has-text("立即沟通")', 'button:has-text("立即沟通")',
)
BOSS_HISTORY_SELECTORS = (
    '[data-history]', ".chat-record", ".message-list", ".dialog-container",
)
BOSS_AUTO_GREETING_SELECTORS = (
    '[data-auto-greeting-enabled]', '[data-auto-greeting-confirmed]',
    '[aria-label*="自动招呼"]', '[title*="自动招呼"]',
)


def _clean(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _bool(value: Any):
    value = _clean(value).casefold()
    if value == "true":
        return True
    if value == "false":
        return False
    return None


def _list(value: Any):
    if not value:
        return []
    try:
        parsed = json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return [item.strip() for item in str(value).split("|") if item.strip()]
    return parsed if isinstance(parsed, list) else []


class _ContactParser(HTMLParser):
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


def parse_contact_snapshot(html: str, card: Optional[Mapping[str, Any]] = None):
    parser = _ContactParser()
    parser.feed(html)
    attrs = parser.attrs
    if not attrs.get("data-job-id"):
        raise ValueError("contact snapshot is missing data-job-id")
    observed = dict(card or {})
    observed.update({
        "job_id": _clean(attrs.get("data-job-id")),
        "person_id": _clean(attrs.get("data-person-id")),
        "person_name": _clean(attrs.get("data-person-name")),
        "history": _bool(attrs.get("data-history")),
        "continued": _bool(attrs.get("data-continued")),
        "auto_greeting_enabled": _bool(attrs.get("data-auto-greeting-enabled")),
        "auto_greeting_confirmed": _bool(attrs.get("data-auto-greeting-confirmed")),
        "page_status": _clean(attrs.get("data-page-status", "unknown")),
        "risk": _list(attrs.get("data-risk")),
        "verify": _list(attrs.get("data-verify")),
        "message_visible": _bool(attrs.get("data-message-visible")),
        "raw_text": _clean(" ".join(parser.text)),
    })
    return observed


def load_contact_snapshot(path, card=None):
    return parse_contact_snapshot(path.read_text(encoding="utf-8"), card=card)


def extract_contact_page(page, card=None):
    """Read the visible contact-page contract from a browser page."""
    root = page.locator("[data-offerpilot-contact]")
    if not root.count():
        return {**(card or {}), "page_status": "unknown", "history": None,
                "continued": None, "auto_greeting_confirmed": None,
                "auto_greeting_enabled": None, "person_id": "", "person_name": "",
                "risk": ["contact contract missing"], "verify": []}
    attrs = {name: root.get_attribute(name) or "" for name in (
        "data-job-id", "data-person-id", "data-person-name", "data-history",
        "data-continued", "data-auto-greeting-enabled",
        "data-auto-greeting-confirmed", "data-page-status", "data-risk",
        "data-verify", "data-message-visible")}
    html = "<main {}></main>".format(" ".join(
        f'{key}="{str(value).replace(chr(34), "&quot;")}"'
        for key, value in attrs.items()))
    return parse_contact_snapshot(html, card=card)


def _first_visible_text(page, selectors):
    for selector in selectors:
        try:
            locator = page.locator(selector)
            if not locator.count():
                continue
            text = _clean(locator.first.inner_text())
            if text:
                return text
        except Exception:
            continue
    return ""


def extract_boss_contact_page(page, card=None):
    """Read BOSS's visible detail/contact signals without opening a chat.

    A job detail page exposes the recruiter and the communication CTA. History
    and auto-greeting are contact-window settings, so this function returns
    ``None`` for them until that page explicitly exposes a reliable signal.
    """
    observed = dict(card or {})
    observed.update({
        "person_id": "",
        "person_name": _first_visible_text(page, BOSS_RECRUITER_SELECTORS),
        "history": None,
        "continued": None,
        "auto_greeting_enabled": None,
        "auto_greeting_confirmed": None,
        "page_status": "ok",
        "risk": [],
        "verify": [],
    })
    status_text = ""
    for selector in BOSS_CONTACT_STATUS_SELECTORS:
        try:
            locator = page.locator(selector)
            if locator.count():
                status_text = _clean(locator.first.inner_text())
                if status_text:
                    break
        except Exception:
            continue
    if status_text == "继续沟通":
        observed["continued"] = True
        observed["history"] = True
    elif status_text == "立即沟通":
        observed["continued"] = False
        observed["history"] = False
    else:
        observed["verify"].append("沟通状态未找到")
    if not observed["person_name"]:
        observed["verify"].append("招聘人姓名未找到")
    observed["verify"].append("历史消息和自动招呼状态需在联系窗口确认")
    try:
        observed["raw_text"] = _clean(page.locator("body").inner_text())
    except Exception:
        observed["raw_text"] = ""
    return observed


def validate_contact(observed: Mapping[str, Any]):
    issues = []
    for field in CONTACT_FIELDS:
        if field not in observed:
            issues.append(f"缺少联系人字段 {field}")
    if not observed.get("person_id"):
        issues.append("招聘人身份待核对")
    if observed.get("history") is None or observed.get("continued") is None:
        issues.append("历史沟通状态待核对")
    if observed.get("auto_greeting_confirmed") is not True:
        issues.append("自动招呼状态待核对")
    return issues


def send_message(page, message: str, settings, observed: Mapping[str, Any], *, live=False):
    """Preflight and optionally send one message on a visible contact page.

    ``live`` is deliberately explicit.  The default returns a preview object
    and never mutates the page.  The live branch is covered by page doubles in
    tests and requires the caller to opt in after batch approval.
    """
    if not isinstance(message, str) or not message.strip():
        raise ValueError("message is required")
    ready = check_send_preconditions(settings, observed)
    result = {"ready": True, "policy": ready["policy"], "message": message,
              "job_id": observed.get("job_id", ""),
              "person_id": observed.get("person_id", ""),
              "status": "preview"}
    if not live:
        return result
    if not hasattr(page, "locator"):
        raise ValueError("live page is required")
    textarea = page.locator("textarea").first
    textarea.fill(message)
    page.locator('button:has-text("发送")').first.click()
    result["status"] = "sent"
    return result
