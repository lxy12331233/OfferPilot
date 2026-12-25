import unittest
from pathlib import Path
from skills.offerpilot.scripts.boss_adapter import normalize_card, dedupe_cards, load_dom_snapshot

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

if __name__ == "__main__":
    unittest.main()
