import unittest
from skills.offerpilot.scripts.boss_adapter import normalize_card, dedupe_cards

class AdapterTest(unittest.TestCase):
    def test_normalize(self):
        card = normalize_card({"job_id": "abc", "title": "AI 产品", "url": "https://www.zhipin.com/job_detail/abc.html"})
        self.assertEqual(card["job_id"], "boss:abc")

    def test_dedupe(self):
        cards = [normalize_card({"job_id": "a"}), normalize_card({"job_id": "a"}), normalize_card({"job_id": "b"})]
        self.assertEqual([card["job_id"] for card in dedupe_cards(cards)], ["boss:a", "boss:b"])

if __name__ == "__main__":
    unittest.main()
