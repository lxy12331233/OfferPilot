import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from skills.offerpilot.scripts import track, progress


class ProgressTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = Path(temp.name) / "demo.db"
        items = [dict(job=k, person=k, label="虚构岗位", message="示例") for k in "abc"]
        batch = track.run(self.db, "preview", items=items)["batch"]
        track.run(self.db, "approve", items=items, batch=batch, numbers=[1,2,3])
        for i, state in enumerate(("default_only","sent","unknown"), 1):
            track.run(self.db, "claim", items=items, batch=batch, numbers=[i])
            track.run(self.db, "mark", items[i-1]["job"], state=state)

    def test_unknown_not_counted(self):
        self.assertIn("|合计|2|0|—|—|", progress.run(self.db))
        with self.assertRaises(ValueError):
            progress.run(self.db, "add", "c", "回复")

    def test_counts_and_separation(self):
        progress.run(self.db, "group", "b", "项目开头")
        progress.run(self.db, "add", "b", "回复")
        result = progress.run(self.db, "add", "b", "回复")
        self.assertIn("|合计|2|0|—|1/2 (50.0%)|", result)
        self.assertIn("|项目开头|1|0|—|1/1 (100.0%)|", result)
        self.assertIn("|仅默认|1|0|—|—|", result)

    def test_correction_and_no_regression(self):
        for item in ("初面","复试","Offer","回复"):
            result = progress.run(self.db, "add", "a", item)
        self.assertIn("|仅默认|Offer|", result)
        self.assertIn("|仅默认|复试|", progress.run(self.db, "undo", "a", "Offer"))
        self.assertEqual(track.run(self.db, "check","a","a")["status"], "blocked")

    def test_checked_no_reply(self):
        self.assertIn("|合计|2|1|0/2 (0.0%)|", progress.run(self.db,"add","b","已核查"))

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            progress.run(self.db, "group", "a", "A")
        with self.assertRaises(ValueError):
            progress.run(self.db, "add", "b", "复试", "2999-01-01")

    def test_empty(self):
        empty = self.db.with_name("empty.db")
        track.run(empty, "list")
        self.assertIn("|合计|0|0|—|", progress.run(empty))
        self.assertIn("先完成一批岗位核验", progress.run(empty, "summary"))

    def test_summary_is_short_and_actionable(self):
        progress.run(self.db, "add", "b", "已核查")
        progress.run(self.db, "add", "b", "已读")
        progress.run(self.db, "add", "b", "回复")
        result = progress.run(self.db, "summary")
        self.assertIn("已联系 2 个岗位", result)
        self.assertIn("已读 1 个", result)
        self.assertIn("回复 1 个", result)
        self.assertIn("待核查 1 个", result)
        self.assertIn("下一步：先核对还没有完成状态检查的岗位", result)
