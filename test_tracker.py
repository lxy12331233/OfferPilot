from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from skills.offerpilot.scripts.track import run, normalize_receipt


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

    def test_receipt_schema_has_before_after_and_signals(self):
        receipt = normalize_receipt({
            "status": "sent", "job_id": "boss:1", "person_id": "boss:p",
            "message_hash": "abc", "observed_at": "2026-12-25T00:00:00Z",
            "observed_before": {"history": False},
            "observed_after": {"message_visible": True},
            "risk": [], "verify": [],
        })
        self.assertEqual(receipt["observed_after"]["message_visible"], True)

    def test_receipt_missing_identity_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_receipt({"status": "sent", "job_id": "boss:1"})

    def test_receipt_is_saved_to_ledger(self):
        self.reserve()
        result = run(self.path, "receipt", receipt={
            "status": "sent", "job_id": "a", "person_id": "x",
            "message_hash": "abc", "observed_at": "2026-12-25T00:00:00Z",
            "observed_before": {"history": False},
            "observed_after": {"message_visible": True},
            "risk": [], "verify": [],
        })
        self.assertEqual(result["status"], "sent")
        row = run(self.path, "list")[0]
        self.assertIn('message_visible', row['observed_after'])

    def test_permission_mode_controls_batch_approval_and_claim(self):
        from skills.offerpilot.scripts.settings import OfferPilotSettings
        items = [dict(job="permission-job", person="permission-person", label="demo", message="hello")]
        path = self.path.parent / "permission.db"
        batch = run(path, "preview", items=items, settings=OfferPilotSettings(permission_mode="read_only"))["batch"]
        with self.assertRaises(ValueError):
            run(path, "approve", items=items, batch=batch, numbers=[1],
                settings=OfferPilotSettings(permission_mode="read_only"))
        batch = run(path, "preview", items=items, settings=OfferPilotSettings(permission_mode="pending"))["batch"]
        run(path, "approve", items=items, batch=batch, numbers=[1],
            settings=OfferPilotSettings(permission_mode="pending"))
        with self.assertRaises(ValueError):
            run(path, "claim", items=items, batch=batch, numbers=[1],
                settings=OfferPilotSettings(permission_mode="pending"))


if __name__ == "__main__":
    unittest.main()
