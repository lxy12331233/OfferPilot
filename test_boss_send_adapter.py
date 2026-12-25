import unittest
from pathlib import Path

from skills.offerpilot.scripts.boss_send_adapter import (
    extract_boss_contact_page, extract_contact_page, load_contact_snapshot, parse_contact_snapshot,
    send_message, validate_contact,
)
from skills.offerpilot.scripts.settings import OfferPilotSettings


class _Locator:
    def __init__(self, attrs=None):
        self.attrs = attrs or {}
        self.filled = None
        self.clicked = False
        self.first = self
    def count(self):
        return 1
    def get_attribute(self, name):
        return self.attrs.get(name)
    def fill(self, value):
        self.filled = value
    def click(self):
        self.clicked = True


class _Page:
    def __init__(self):
        self.root = _Locator({
            "data-job-id": "boss:fixture-001",
            "data-person-id": "boss:fixture-recruiter",
            "data-person-name": "虚构招聘人",
            "data-history": "false",
            "data-continued": "false",
            "data-auto-greeting-enabled": "true",
            "data-auto-greeting-confirmed": "true",
            "data-page-status": "ok",
            "data-risk": "[]",
            "data-verify": "[]",
            "data-message-visible": "false",
        })
        self.textarea = _Locator()
        self.button = _Locator()
    def locator(self, selector):
        if selector == "[data-offerpilot-contact]":
            return self.root
        if selector == "textarea":
            return self.textarea
        return self.button


class _BossDetailPage:
    def __init__(self, status="立即沟通"):
        self.recruiter = _Locator()
        self.recruiter.inner_text = lambda: "虚构招聘人"
        self.status = _Locator()
        self.status.inner_text = lambda: status
        self.body = _Locator()
        self.body.inner_text = lambda: "岗位详情 虚构招聘人 " + status
    def locator(self, selector):
        if "job-boss-info" in selector:
            return self.recruiter
        if "继续沟通" in selector or "立即沟通" in selector:
            if ("继续沟通" in selector) == (self.status.inner_text() == "继续沟通"):
                return self.status
            empty = _Locator()
            empty.count = lambda: 0
            return empty
        if selector == "body":
            return self.body
        return _Locator()


class BossSendAdapterTest(unittest.TestCase):
    def test_contact_fixture_reads_identity_history_and_auto_greeting(self):
        observed = load_contact_snapshot(Path(__file__).parent / "fixtures" / "boss_contact_page.html")
        self.assertEqual(observed["person_id"], "boss:fixture-recruiter")
        self.assertFalse(observed["history"])
        self.assertFalse(observed["continued"])
        self.assertTrue(observed["auto_greeting_enabled"])
        self.assertTrue(observed["auto_greeting_confirmed"])
        self.assertEqual(validate_contact(observed), [])

    def test_live_page_uses_same_contract(self):
        observed = extract_contact_page(_Page())
        self.assertEqual(observed["job_id"], "boss:fixture-001")
        self.assertEqual(observed["person_name"], "虚构招聘人")

    def test_boss_detail_fallback_reads_recruiter_and_cta_without_guessing_contact_fields(self):
        observed = extract_boss_contact_page(_BossDetailPage(), {"job_id": "boss:detail-001"})
        self.assertEqual(observed["person_name"], "虚构招聘人")
        self.assertFalse(observed["history"])
        self.assertFalse(observed["continued"])
        self.assertIsNone(observed["auto_greeting_confirmed"])
        self.assertTrue(any("联系窗口" in item for item in observed["verify"]))

    def test_boss_detail_continued_cta_marks_history(self):
        observed = extract_boss_contact_page(_BossDetailPage("继续沟通"))
        self.assertTrue(observed["history"])
        self.assertTrue(observed["continued"])

    def test_default_send_is_preview_only(self):
        observed = load_contact_snapshot(Path(__file__).parent / "fixtures" / "boss_contact_page.html")
        result = send_message(_Page(), "您好，想了解岗位。", OfferPilotSettings("send", "default_plus_custom"), observed)
        self.assertEqual(result["status"], "preview")

    def test_explicit_live_send_fills_and_clicks_mock_page(self):
        page = _Page()
        observed = extract_contact_page(page)
        result = send_message(page, "您好，想了解岗位。", OfferPilotSettings("send", "default_plus_custom"), observed, live=True)
        self.assertEqual(result["status"], "sent")
        self.assertEqual(page.textarea.filled, "您好，想了解岗位。")
        self.assertTrue(page.button.clicked)

    def test_history_blocks_send(self):
        observed = parse_contact_snapshot(
            '<main data-job-id="boss:1" data-person-id="boss:p" data-history="true" '
            'data-continued="false" data-auto-greeting-confirmed="true" '
            'data-page-status="ok"></main>')
        with self.assertRaises(ValueError):
            send_message(_Page(), "您好", OfferPilotSettings("send", "default_plus_custom"), observed)


if __name__ == "__main__":
    unittest.main()
