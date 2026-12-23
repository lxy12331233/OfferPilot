import tempfile
import unittest
import json
from pathlib import Path
from skills.offerpilot.scripts.rank import rank
from skills.offerpilot.scripts.review import audit, stamp, STAGES
from skills.offerpilot.scripts.batch import plan, next_step
from skills.offerpilot.scripts.track import run

ROOT = Path(__file__).parent / "skills/offerpilot"


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8-sig"))


class Regression(unittest.TestCase):
    def setUp(self):
        self.data = load("example.json")
        self.job = self.data["jobs"][0]
        self.data["jobs"] = [self.job]
        self.drafts = load("review.example.json")
        self.cards = load("batch.example.json")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)

    def test_no_core(self):
        self.job["evidence"]["fit"] = [["拍摄","缺口","无作品"]]
        row = rank(self.data)[0]
        self.assertFalse(row["eligible"])
        self.assertLessEqual(row["score"],39)

    def test_transfer(self):
        self.job["evidence"]["fit"] = [["内容","迁移","校刊"]]
        row = rank(self.data)[0]
        self.assertEqual(row["tier"],"冲刺")
        self.assertEqual(row["score"],59)

    def test_legacy(self):
        self.job.pop("evidence")
        self.job.update(hits=["a"],gaps=[])
        self.assertFalse(rank(self.data)[0]["eligible"])

    def test_bad_proof(self):
        self.job["evidence"]["work"][0][-1] = " "
        with self.assertRaises(ValueError):
            rank(self.data)

    def test_early_stop(self):
        q = plan(self.cards)
        done = dict.fromkeys(q["inspect"][:2],"合格")
        self.assertIsNone(next_step(q,done,2))
        q = plan(dict(self.cards,mode="精细"))
        self.assertEqual(next_step(q,done,2),"demo:03")

    def test_backfill(self):
        q = plan(self.cards)
        self.assertEqual(next_step(q,dict.fromkeys(q["inspect"],"跳过"),2),"demo:04")

    def test_old_records(self):
        db = self.path / "sample.db"
        run(db,"previous","old","unverified:old","模拟公司 · 旧岗位")
        self.cards["cards"] = [dict(job="new",fit="强",company="模拟公司")]
        self.assertEqual(plan(self.cards,db)["verify_person"],["new"])
        self.assertFalse(plan(dict(self.cards,one_company=True),db)["inspect"])

    def test_warnings(self):
        self.assertFalse(audit(self.drafts)["warnings"])
        a,b = self.drafts["drafts"]
        b.update(body=a["body"],verified=False)
        warnings = audit(self.drafts)["warnings"]
        self.assertEqual({r[1] for r in warnings if r[0]==b["job"]},
                         {"原文关键事实缺失或改变", "招聘人或历史待核实",
                          "正文缺少岗位任务关键词", "核对证据或改写"})
        self.assertTrue(any("正文近似" in w for w in warnings))

    def test_project_overuse(self):
        self.drafts["drafts"] = [dict(self.drafts["drafts"][0],job=str(i)) for i in range(5)]
        self.assertTrue(any("案例集中" in str(x) for x in audit(self.drafts)["warnings"]))

    def test_link(self):
        self.drafts["drafts"][0]["body"] += " https://example.org"
        self.assertEqual(len(audit(self.drafts)["warnings"]),1)

    def test_timing(self):
        path = self.path / "time.json"
        for stage in STAGES:
            out = stamp(path,stage)
        self.assertEqual(list(out),list(STAGES[:-1]))
        with self.assertRaises(ValueError):
            stamp(path,"列表")

    def test_first_use_and_changed_availability(self):
        import re
        fixture = (ROOT / "practice.md").read_text(encoding="utf-8-sig")
        for days, expected in [(4,["A","B","E"]),(3,["A"])]:
            cards = []
            for ident, content in re.findall(r"^\| ([A-G]) \| (.*)$",fixture,re.M):
                limit = int(re.search(r"(\d) 天", content)[1])
                cards.append(dict(job=ident,fit="强",contacted="继续沟通" in content,
                                  person="甲" if "联系人甲" in content else ident,
                                  exclude="出勤" if limit > days else ""))
            self.assertEqual(len(cards),8)
            q = plan(dict(cards=cards,target=2))
            checked = {}
            while True:
                ident = next_step(q,checked,2)
                if ident is None:
                    break
                checked[ident] = "跳过" if ident=="B" else "合格"
            self.assertEqual(list(checked),expected)
            self.assertEqual(q["reserve"],["G"] if days==4 else [])
