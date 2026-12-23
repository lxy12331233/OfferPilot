import json
import unittest
from pathlib import Path
from skills.offerpilot.scripts.intake import draft


class Intake(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path("skills/offerpilot/intake.example.json").read_text(encoding="utf-8-sig"))

    def test_no_cv(self):
        self.assertIn("教育背景", draft({"回答":{"类型":"实习"}})["问卷"]["教育与经历"])

    def test_no_repeat(self):
        self.assertNotIn("教育与经历", draft(self.data)["问卷"])

    def test_conflict(self):
        result = draft(self.data)
        self.assertIn("每周天数", result["冲突"])
        self.assertNotIn("每周天数", result["档案"])

    def test_resolve(self):
        self.data["冲突确认"] = {"每周天数":"5天"}
        self.assertEqual(draft(self.data)["档案"]["每周天数"]["来源"],"冲突确认")

    def test_full_time(self):
        self.assertEqual(draft({"回答":{"类型":"全职"}})["问卷"]["时间安排"],["到岗时间"])

    def test_skip(self):
        self.assertNotIn("薪资", draft(self.data)["问卷"]["其他偏好（选答）"])

    def test_user_city_priority(self):
        self.data["简历"]["城市"] = "杭州"
        self.assertEqual(draft(self.data)["排序偏好草稿"]["city"],["北京","上海"])

    def test_order(self):
        self.assertEqual(draft(self.data)["排序偏好草稿"]["city"],["北京","上海"])

    def test_no_contact_details(self):
        with self.assertRaises(ValueError):
            draft({"简历":{"电话":"demo"}})

    def test_unconfirmed(self):
        self.data["回答"]["每周天数"] = "暂不确定"
        self.assertNotIn("每周天数", draft(self.data)["档案"])

    def test_cv_is_not_current_intent(self):
        for ans in ({}, {"类型":"跳过"}, {"类型":"其他"}):
            result = draft({"简历":{"类型":"实习"},"回答":ans})
            self.assertEqual(result["搜索前待确认"], ["类型","平台"])
            self.assertNotIn("类型",result["档案"])

    def test_switch_to_full_time(self):
        result = draft({"简历":{"类型":"实习","到岗时间":"立即","每周天数":"5天","实习时长":"半年"},"回答":{"类型":"全职"}})
        self.assertEqual(set(result["档案"]),{"类型"})
        self.assertEqual(result["问卷"]["时间安排"],["到岗时间"])

    def test_both(self):
        self.assertEqual(draft({"回答":{"类型":"两者"}})["档案"]["类型"]["内容"],"两者")

    def test_require_platform(self):
        self.assertEqual(draft({"简历":{"平台":"A"},"回答":{"类型":"实习"}})["搜索前待确认"],["平台"])

    def test_platform_order(self):
        result = draft({"回答":{"类型":"实习","平台":["BOSS直聘","实习僧","企业官网","实习僧"]}})
        self.assertEqual(result["搜索前待确认"],[])
        self.assertEqual(result["档案"]["平台"]["内容"],["BOSS直聘","实习僧","企业官网"])
        self.assertNotIn("平台",result["排序偏好草稿"])
