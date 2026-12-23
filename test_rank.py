import json
import unittest
from pathlib import Path
from skills.offerpilot.scripts.rank import rank, DEFAULT


class Ranking(unittest.TestCase):
    def setUp(self):
        src = Path(__file__).parent / "skills/offerpilot/example.json"
        self.data = json.loads(src.read_text(encoding="utf-8-sig"))
        self.p = self.data["preferences"]
        self.a = self.data["jobs"][0]

    def test_tiers(self):
        rows = rank(self.data)
        self.assertEqual([r["tier"] for r in rows], ["高度匹配","匹配","冲刺","跳过","待确认"])
        self.assertEqual(rows[1]["score"], 84.9)

    def test_pay(self):
        self.p["weights"] = dict(DEFAULT)
        self.p["weights"].update(pay=50, role=10, fit=15)
        rows = rank(self.data)
        self.assertEqual(rows[0]["job"], "模拟乙")
        self.assertEqual(rows[1]["tier"], "匹配")
        self.assertNotIn("score", next(r for r in rows if r["job"] == "模拟丁"))

    def test_minimum(self):
        self.p["minimum"] = 200
        self.assertEqual(next(r for r in rank(self.data) if r["job"]=="模拟甲")["tier"], "跳过")

    def test_unknown_salary(self):
        self.p["minimum"] = 200
        self.a["pay"] = None
        self.assertEqual(next(r for r in rank(self.data) if r["job"]=="模拟甲")["tier"], "待确认")

    def test_empty_check(self):
        self.a["checks"]["met"] = []
        self.assertNotIn("score", next(r for r in rank(self.data) if r["job"]=="模拟甲"))

    def test_weights(self):
        self.p["weights"] = dict(DEFAULT,pay=-1)
        with self.assertRaises(ValueError):
            rank(self.data)

    def test_no_preferences(self):
        self.data["preferences"] = {}
        self.assertEqual(rank(self.data)[0]["score"],100)

    def test_thresholds(self):
        self.a["evidence"]["fit"] = [[k,"直接" if i<3 else "缺口","示例"] for i,k in enumerate("abcde")]
        self.assertEqual(next(r for r in rank(self.data) if r["job"]=="模拟甲")["tier"],"匹配")

    def test_duplicate(self):
        self.data["jobs"].append(self.a)
        with self.assertRaises(ValueError):
            rank(self.data)


if __name__ == "__main__":
    unittest.main()
