from pathlib import Path
import json
import unittest
from skills.offerpilot.scripts.intake import draft
from skills.offerpilot.scripts.rank import rank, shortlist
from skills.offerpilot.scripts.review import audit


def read(name):
    return json.loads((Path(__file__).parent/"skills"/"offerpilot"/name).read_text(encoding="utf-8-sig"))


class NewUser(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(draft({"回答":{"平台":["模拟"]}})["本轮只问"],["类型","城市"])

    def test_unknown_direction(self):
        answers = {"平台":["模拟"],"城市":["上海"],"类型":"实习","教育背景":"营销本科"}
        self.assertEqual(draft({"回答":answers})["本轮只问"],["到岗时间","每周天数","实习时长"])
        answers.update(到岗时间="下周",每周天数="5",实习时长="3个月")
        self.assertEqual(draft({"回答":answers})["本轮只问"],[])

    def test_unknown_required(self):
        data = read("example.json")
        data["jobs"][1]["required"].append("熟悉指定AI工具")
        result = shortlist(rank(data),3)
        self.assertIn("模拟乙",result["待确认"])
        self.assertEqual(result["缺口"],1)

    def test_pending_person(self):
        data = read("example.json")
        data["jobs"][0]["identity_pending"]=True
        self.assertIn("模拟甲",shortlist(rank(data),3)["待确认"])

    def test_stretch_is_capped(self):
        data = read("example.json")
        job = data["jobs"][1]
        job["evidence"]["fit"] = [["活动执行","迁移","社团协助"]]
        rows = shortlist(rank(data),5)["推荐"]
        row = next(r for r in rows if r["job"]=="模拟乙")
        self.assertEqual((row["tier"],row["score"]),("冲刺",59))

    def test_drift(self):
        data = read("review.example.json")
        row = data["drafts"][1]
        row["body"] = row["body"].replace("校园问答","校园问卷")
        self.assertIn("校园问答",audit(data)["warnings"][0])

    def test_tail_conflict(self):
        data = read("review.example.json")
        row = data["drafts"][0]
        row["message"] = row["body"]+"熟练掌握SQL"
        self.assertIn("熟练掌握SQL",audit(data)["warnings"][0])
