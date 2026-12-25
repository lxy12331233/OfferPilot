import unittest
from skills.offerpilot.scripts.settings import OfferPilotSettings, check_send_preconditions


class SettingsTest(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(OfferPilotSettings().as_dict(), {
            "permission_mode": "read_only",
            "auto_greeting_policy": "block",
            "platform_order": ["boss"],
        })

    def test_invalid_values(self):
        with self.assertRaises(ValueError):
            OfferPilotSettings(permission_mode="send_now")
        with self.assertRaises(ValueError):
            OfferPilotSettings(platform_order=("boss", "boss"))
        with self.assertRaises(ValueError):
            OfferPilotSettings.from_dict({"platform_order": "unknown"})

    def test_unconfirmed_auto_greeting_blocks(self):
        settings = OfferPilotSettings(permission_mode="send")
        with self.assertRaises(ValueError):
            check_send_preconditions(settings, {"auto_greeting_confirmed": False})

    def test_confirmed_clean_page_is_ready(self):
        settings = OfferPilotSettings(permission_mode="send", auto_greeting_policy="default_plus_custom")
        result = check_send_preconditions(settings, {
            "auto_greeting_confirmed": True,
            "auto_greeting_enabled": True,
            "history": False,
            "continued": False,
            "observed_before": {"page_status": "blank"},
        })
        self.assertTrue(result["ready"])

    def test_risk_signal_blocks(self):
        settings = OfferPilotSettings(permission_mode="send")
        with self.assertRaises(ValueError):
            check_send_preconditions(settings, {
                "auto_greeting_confirmed": True,
                "risk": ["captcha"],
            })

    def test_unknown_conversation_state_blocks(self):
        settings = OfferPilotSettings(permission_mode="send")
        with self.assertRaises(ValueError):
            check_send_preconditions(settings, {
                "auto_greeting_confirmed": True,
                "history": None,
                "continued": False,
            })


if __name__ == "__main__":
    unittest.main()
