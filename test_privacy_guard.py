import unittest
from skills.offerpilot.scripts.privacy_guard import scan_text


class PrivacyGuardTest(unittest.TestCase):
    def test_blocks_phone_cookie_and_resume_markers(self):
        text = ("手机" + "号：" + "138" + "12345678" + "\nCookie: secret\n" +
                "身份证" + "号码：虚构")
        hits = scan_text(text)
        self.assertCountEqual(hits, ["phone", "cookie", "resume"])

    def test_allows_virtual_job_text(self):
        self.assertEqual(scan_text("虚构科技｜AI 产品实习生｜北京｜150-200/天"), [])


if __name__ == "__main__":
    unittest.main()
