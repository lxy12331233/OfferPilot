from pathlib import Path
import json
import tempfile
import unittest
from skills.offerpilot.scripts.batch import plan
from skills.offerpilot.scripts.track import run


class TestBatch(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).parent / "skills/offerpilot/batch.example.json"
        self.data = json.loads(path.read_text(encoding="utf-8-sig"))

    def test_modes(self):
        for mode, count in (("极速",2),("标准",3),("精细",4)):
            result = plan(dict(self.data,mode=mode))
            self.assertEqual(result["inspect"], ["demo:0"+str(i+1) for i in range(count)])
            self.assertEqual(len(result["skipped"]),4)

    def test_default(self):
        del self.data["mode"]
        self.assertEqual(plan(self.data)["reserve"],["demo:04"])

    def test_no_forced_fill(self):
        result = plan(dict(self.data,mode="极速", target=9))
        self.assertEqual(result["deferred"], ["demo:03","demo:04"])
        self.assertEqual(len(result["inspect"]),2)

    def test_history_and_person(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder)/"demo.sqlite"
            run(db,"previous","demo:02","res:1","demo")
            self.data["cards"][2]["person"] = "RES:1"
            before = db.read_bytes()
            self.assertEqual(plan(self.data,db)["inspect"],["demo:01","demo:04"])
            self.assertEqual(before,db.read_bytes())

    def test_later_contact(self):
        self.data["cards"][6]["contacted"] = True
        self.assertNotIn("demo:01",plan(self.data)["inspect"])

    def test_bad_limit(self):
        with self.assertRaises(ValueError):
            plan(dict(self.data,target=0))
