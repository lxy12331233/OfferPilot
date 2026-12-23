from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from skills.offerpilot.scripts.track import run


class LedgerTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "sample.db"

        self.items = [dict(job=j, person=p, label="demo", message="hello")
                      for j,p in [("a","x"), ("a","y"), ("b"," X "), ("c","z")]]
        self.batch = run(self.path, "preview", items=self.items)["batch"]
        self.review("approve", [1,2,3])

    def review(self, action, numbers):
        return run(self.path, action, items=self.items, batch=self.batch, numbers=numbers)

    def reserve(self, job="a", person="x"):
        n = 3 if job == "b" else 2 if person == "y" else 1
        return self.review("claim", [n])["status"]

    def test_default_greeting_blocks_recontact(self):
        self.assertEqual(self.reserve(), "reserved")
        run(self.path, "mark", "a", state="default_only")
        self.assertEqual(run(self.path, "list")[0]["state"], "default_only")
        self.assertEqual(run(self.path, "check", "new", "x")["status"], "blocked")
        with self.assertRaises(ValueError):
            run(self.path, "mark", "a", state="sent")

    def test_unselected(self):
        with self.assertRaises(ValueError):
            self.review("claim", [4])

    def test_edit_invalidates(self):
        self.items[0]["message"] = "edited"
        with self.assertRaises(ValueError):
            self.reserve()

    def test_cancel(self):
        run(self.path, "cancel")
        with self.assertRaises(ValueError):
            self.reserve()

    def test_preview_again(self):
        run(self.path, "preview", items=self.items)
        with self.assertRaises(ValueError):
            self.reserve()

    def test_no_approval(self):
        self.batch = run(self.path, "preview", items=self.items)["batch"]
        with self.assertRaises(ValueError):
            self.reserve()

    def test_preview(self):
        self.assertEqual(run(self.path, "check", "a", "x")["status"], "clear")
        self.assertEqual(run(self.path, "list"), [])

    def test_same_job(self):
        self.reserve()
        self.assertEqual(self.reserve("a", "y"), "blocked")

    def test_same_person(self):
        self.reserve()
        self.assertEqual(self.reserve("b", " X "), "blocked")

    def test_pending(self):
        self.reserve()
        run(self.path, "mark", "a", state="unknown")
        self.assertEqual(self.reserve(), "blocked")

    def test_failed(self):
        self.reserve()
        run(self.path, "mark", "a", state="failed")
        self.assertEqual(self.reserve(), "blocked")

    def test_receipts(self):
        self.reserve()
        for state in ("sent", "delivered", "read"):
            run(self.path, "mark", "a", state=state)
        with self.assertRaises(ValueError):
            run(self.path, "mark", "a", state="sent")

    def test_parallel(self):
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(self.reserve, ["a", "b"]))
        self.assertCountEqual(results, ["reserved", "blocked"])


if __name__ == "__main__":
    unittest.main()
