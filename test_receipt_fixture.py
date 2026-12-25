import json
import unittest
from pathlib import Path

from skills.offerpilot.scripts.settings import OfferPilotSettings, check_send_preconditions
from skills.offerpilot.scripts.track import normalize_receipt


class ReceiptFixtureTest(unittest.TestCase):
    def setUp(self):
        fixture = Path(__file__).parent / "fixtures" / "boss_receipts.json"
        self.records = json.loads(fixture.read_text(encoding="utf-8"))

    def test_blocked_fixture_stops_before_send(self):
        record = self.records[0]
        receipt = normalize_receipt(record["receipt"])
        self.assertEqual(receipt["status"], "blocked")
        with self.assertRaises(ValueError):
            check_send_preconditions(OfferPilotSettings.from_dict(record["settings"]), record["observation"])

    def test_clean_fixture_has_before_after_and_is_ready(self):
        record = self.records[1]
        receipt = normalize_receipt(record["receipt"])
        self.assertIn("history", receipt["observed_before"])
        self.assertIn("message_visible", receipt["observed_after"])
        result = check_send_preconditions(OfferPilotSettings.from_dict(record["settings"]), record["observation"])
        self.assertTrue(result["ready"])


if __name__ == "__main__":
    unittest.main()
