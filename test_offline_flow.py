import unittest
from pathlib import Path

from skills.offerpilot.scripts.offline_flow import load_flow, render_text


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

    def test_text_summary_is_human_readable(self):
        root = Path(__file__).parent
        text = render_text(load_flow(
            root / "fixtures" / "boss_job_list.html",
            [root / "fixtures" / "boss_job_detail.html"],
        ))
        self.assertIn("扫描 3 张卡片", text)
        self.assertIn("发送前检查", text)
        self.assertIn("暂停 boss:fixture-001", text)
        self.assertIn("虚构科技 · AI 产品实习生", text)

    def test_contact_fixture_is_joined_before_send_review(self):
        root = Path(__file__).parent
        result = load_flow(
            root / "fixtures" / "boss_job_list.html",
            [root / "fixtures" / "boss_job_detail.html"],
            root / "fixtures" / "settings_send.example.json",
            [root / "fixtures" / "boss_contact_page.html"],
        )
        self.assertEqual(result["opened_contacts"], 1)
        job = next(item for item in result["jobs"] if item["job_id"] == "boss:fixture-001")
        self.assertEqual(job["person_id"], "boss:fixture-recruiter")
        self.assertTrue(job["contact_loaded"])
        self.assertEqual(result["send_review"]["ready"], ["boss:fixture-001"])
        self.assertEqual(len(result["send_review"]["blocked"]), 1)


if __name__ == "__main__":
    unittest.main()
