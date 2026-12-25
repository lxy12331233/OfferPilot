import unittest
from pathlib import Path

from skills.offerpilot.scripts.offline_flow import load_flow


class OfflineFlowTest(unittest.TestCase):
    def test_list_detail_and_preflight_are_joined(self):
        root = Path(__file__).parent
        result = load_flow(
            root / "fixtures" / "boss_job_list.html",
            [root / "fixtures" / "boss_job_detail.html"],
        )
        self.assertEqual(result["scanned_cards"], 3)
        self.assertEqual(result["deduped_cards"], 2)
        self.assertEqual(result["opened_details"], 1)
        self.assertEqual(result["jobs"][0]["duration"], "6个月")
        self.assertEqual(result["send_review"]["ready"], [])
        self.assertEqual(len(result["send_review"]["blocked"]), 2)


if __name__ == "__main__":
    unittest.main()
