"""All queue tests use temporary synthetic state; no network or production data."""
import concurrent.futures
import tempfile
import unittest
import uuid
from pathlib import Path

from engine.job_queue import JobQueue, QueueError, dispatch


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.queue = JobQueue(self.root)

    def submit(self, op="CLONE", request=None, confirmed=True, repo="Mini-Kuzai"):
        return self.queue.submit(repo, op, request or str(uuid.uuid4()), confirmed)

    def complete_clone(self):
        job = self.submit()
        self.queue.claim()
        self.queue.finish(job["id"], "COMPLETE")

    def test_inventory(self):
        result = dispatch(self.queue, {"action": "list"})
        self.assertEqual(len(result["repositories"]), 11)
        self.assertTrue(result["mock_only"])
        self.assertFalse(result["source_network_enabled"])
        self.assertFalse(result["inference_enabled"])

    def test_missing_local_source(self):
        for op in ("AUDIT_CODE", "SYNC_GITHUB"):
            with self.assertRaisesRegex(QueueError, "LOCAL_SOURCE_REQUIRED"):
                self.submit(op)

    def test_local_reuse_without_sync(self):
        self.complete_clone()
        for _ in range(2):
            job = self.submit("AUDIT_CODE")
            self.assertEqual(self.queue.claim()["id"], job["id"])
            self.queue.finish(job["id"], "COMPLETE")
        self.assertEqual([x["operation"] for x in self.queue.list()].count("CLONE"), 1)
        self.assertNotIn("SYNC_GITHUB", [x["operation"] for x in self.queue.list()])

    def test_sync_separate(self):
        self.complete_clone()
        job = self.submit("SYNC_GITHUB")
        self.queue.claim()
        self.queue.finish(job["id"], "COMPLETE")
        self.assertNotIn("AUDIT_CODE", [x["operation"] for x in self.queue.list()])

    def test_reclone_rejected(self):
        self.complete_clone()
        with self.assertRaisesRegex(QueueError, "LOCAL_SOURCE_EXISTS"):
            self.submit()

    def test_confirmation(self):
        for value in (False, 1, "true"):
            with self.assertRaisesRegex(QueueError, "OPERATOR_CONFIRMATION_REQUIRED"):
                self.submit(confirmed=value)

    def test_invalid_operation_and_repo(self):
        for op, repo in (("shell", "Mini-Kuzai"), ("CLONE", "../etc"), ("CLONE", "KUZAI-TRAIN")):
            with self.assertRaisesRegex(QueueError, "OPERATION_NOT_ENABLED"):
                self.submit(op, repo=repo)

    def test_idempotency(self):
        rid = str(uuid.uuid4())
        first = self.submit(request=rid)
        self.assertEqual(first, self.submit(request=rid))
        with self.assertRaisesRegex(QueueError, "REQUEST_ID_CONFLICT"):
            self.submit("AUDIT_CODE", request=rid)

    def test_concurrent_submission(self):
        def attempt(_):
            try:
                self.submit()
                return "accepted"
            except QueueError as error:
                return str(error)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            result = list(pool.map(attempt, range(8)))
        self.assertEqual(result.count("accepted"), 1)
        self.assertEqual(result.count("ACTIVE_JOB_EXISTS"), 7)

    def test_cancel_queued(self):
        job = self.submit()
        self.assertEqual(self.queue.cancel(job["id"])["state"], "CANCELLED")
        self.assertIsNone(self.queue.claim())
        self.submit()

    def test_cancel_running(self):
        job = self.submit()
        self.queue.claim()
        self.assertEqual(self.queue.cancel(job["id"])["state"], "CANCEL_REQUESTED")
        with self.assertRaisesRegex(QueueError, "ACTIVE_JOB_EXISTS"):
            self.submit()
        self.queue.finish(job["id"], "CANCELLED")
        self.submit()

    def test_restart_blocks_active(self):
        job = self.submit()
        self.queue.claim()
        reopened = JobQueue(self.root)
        self.assertIsNone(reopened.claim())
        with self.assertRaisesRegex(QueueError, "ACTIVE_JOB_EXISTS"):
            reopened.submit("Mini-Kuzai", "CLONE", str(uuid.uuid4()), True)
        reopened.finish(job["id"], "RECOVERY_REQUIRED")
        with self.assertRaisesRegex(QueueError, "ACTIVE_JOB_EXISTS"):
            self.submit()

    def test_strict_dispatch(self):
        for request in (None, {"action": "list", "path": "/etc"}, {"action": "claim"}, {"action": "submit"}):
            with self.assertRaises(QueueError):
                dispatch(self.queue, request)

    def test_bad_permissions(self):
        self.root.chmod(0o755)
        with self.assertRaisesRegex(QueueError, "STATE_PERMISSIONS"):
            JobQueue(self.root)

    def test_persistence(self):
        job = self.submit()
        self.assertEqual(JobQueue(self.root).list()[0], job)

    def test_invalid_transition(self):
        job = self.submit()
        with self.assertRaisesRegex(QueueError, "TRANSITION_DENIED"):
            self.queue.finish(job["id"], "COMPLETE")


if __name__ == "__main__":
    unittest.main()
