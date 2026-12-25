import unittest
from skills.offerpilot.scripts.offline_flow import evaluate_send
from skills.offerpilot.scripts.settings import OfferPilotSettings


class PermissionFlowTest(unittest.TestCase):
    def setUp(self):
        self.clean_job = {
            "job_id": "boss:fixture-clean",
            "page_status": "ok",
            "history": False,
            "continued": False,
            "auto_greeting_enabled": False,
            "auto_greeting_confirmed": True,
            "risk": [],
            "verify": [],
        }

    def test_read_only_draft_and_pending_never_enter_send_review(self):
        for mode in ("read_only", "draft", "pending"):
            result = evaluate_send(OfferPilotSettings(permission_mode=mode), [self.clean_job])
            self.assertEqual(result["ready"], [], mode)
            self.assertEqual(result["blocked"][0]["reason"], "send permission is not enabled")

    def test_send_mode_can_enter_review_after_clean_preflight(self):
        result = evaluate_send(OfferPilotSettings(permission_mode="send"), [self.clean_job])
        self.assertEqual(result["ready"], ["boss:fixture-clean"])
        self.assertEqual(result["blocked"], [])


if __name__ == "__main__":
    unittest.main()
