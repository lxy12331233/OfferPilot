import unittest
from pathlib import Path
from skills.offerpilot.scripts.boss_adapter import (
    normalize_card, dedupe_cards, load_dom_snapshot, load_detail_snapshot,
    scan_page, open_details, validate_detail,
)


class _Locator:
    def __init__(self, text=""):
        self.text = text
    def inner_text(self):
        return self.text
    def count(self):
        return 0


class _SecurityPage:
    url = "https://www.zhipin.com/_security_check"
    def locator(self, selector):
        return _Locator("安全验证")


class _FailedDetail:
    def goto(self, *args, **kwargs):
        raise RuntimeError("fixture load failed")
    def close(self):
        self.closed = True


class _Context:
    def new_page(self):
        return _FailedDetail()


class _PageWithFailedDetail:
    context = _Context()

class AdapterTest(unittest.TestCase):
    def test_normalize(self):
        card = normalize_card({"job_id": "abc", "title": "AI 产品", "url": "https://www.zhipin.com/job_detail/abc.html"})
        self.assertEqual(card["job_id"], "boss:abc")

    def test_dedupe(self):
        cards = [normalize_card({"job_id": "a"}), normalize_card({"job_id": "a"}), normalize_card({"job_id": "b"})]
        self.assertEqual([card["job_id"] for card in dedupe_cards(cards)], ["boss:a", "boss:b"])

    def test_recorded_dom_snapshot_is_offline_and_deduplicated(self):
        cards = load_dom_snapshot(Path(__file__).parent / "fixtures" / "boss_job_list.html")
        self.assertEqual([card["job_id"] for card in cards], ["boss:fixture-001", "boss:fixture-002"])
        self.assertEqual(cards[0]["person_hint"], "boss:fixture-recruiter")
        self.assertEqual(cards[1]["status"], "continued")

    def test_detail_snapshot_has_protocol_fields_and_page_signals(self):
        detail = load_detail_snapshot(
            Path(__file__).parent / "fixtures" / "boss_job_detail.html",
            card={"company": "虚构科技", "title": "AI 产品实习生"},
        )
        self.assertEqual(detail["job_id"], "boss:fixture-001")
        self.assertEqual(detail["required"], ["每周到岗 5 天", "持续 6 个月"])
        self.assertEqual(detail["responsibilities"], ["整理用户反馈", "协助需求分析"])
        self.assertEqual(detail["skills"], ["用户研究", "Excel"])
        self.assertEqual(detail["duration"], "6个月")
        self.assertEqual(detail["person_id"], "boss:fixture-recruiter")
        self.assertTrue(detail["auto_greeting_enabled"])
        self.assertTrue(detail["auto_greeting_confirmed"])
        self.assertIn("虚构科技 AI 产品实习生", detail["raw_text"])

    def test_security_page_stops_without_retry(self):
        with self.assertRaises(RuntimeError):
            scan_page(_SecurityPage())

    def test_detail_load_failure_is_recorded_once(self):
        result = open_details(_PageWithFailedDetail(), [{"job_id": "boss:fixture-001", "url": "https://example.invalid/job"}])
        self.assertEqual(len(result), 1)
        self.assertIn("load_failed", result[0])

    def test_detail_contract_reports_unknown_identity_and_history(self):
        issues = validate_detail({
            "job_id": "boss:fixture-003", "required": [],
            "responsibilities": [], "skills": [], "duration": "3个月",
            "raw_text": "虚构岗位", "person_id": "",
            "history": None, "continued": None,
            "auto_greeting_confirmed": None,
        })
        self.assertIn("招聘人身份待核对", issues)
        self.assertIn("历史沟通状态待核对", issues)
        self.assertIn("自动招呼状态待核对", issues)

if __name__ == "__main__":
    unittest.main()
