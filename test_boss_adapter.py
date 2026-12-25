import unittest
from pathlib import Path
from skills.offerpilot.scripts.boss_adapter import (
    normalize_card, dedupe_cards, load_dom_snapshot, load_detail_snapshot,
)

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

if __name__ == "__main__":
    unittest.main()
