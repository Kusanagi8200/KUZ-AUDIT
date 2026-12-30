import fcntl
import json
import os
import tempfile
import unittest
from pathlib import Path

from engine import pilot_source as source


class PilotSourceTests(unittest.TestCase):
    def setUp(self):
        self.old_umask = os.umask(0o077)
        self.addCleanup(os.umask, self.old_umask)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.data = b"class Example:\n    def run(self):\n        return 1\n"
        self.spec = source.FileSpec("mini_kuzai/example.py", len(self.data), source.blob_sha(self.data))
        self.policy = source.Policy("Kusanagi8200/Fixture", "a" * 40, (self.spec,))
        self.target = self.root / source.snapshot_name(self.policy)
        self.calls = []

    def fetch(self, url, limit):
        self.calls.append((url, limit))
        return self.data

    def create(self):
        return source.acquire(self.root, self.policy, self.fetch)

    def test_approved_pin_and_metrics(self):
        result = self.create()
        self.assertEqual(self.calls, [
            ("https://raw.githubusercontent.com/Kusanagi8200/Fixture/" + "a" * 40 + "/mini_kuzai/example.py", len(self.data))
        ])
        self.assertEqual(result, {"files": 1, "lines": 3, "functions": 1, "classes": 1,
                                  "content_classification": "PENDING"})
        self.assertEqual(source.verify_snapshot(self.target, self.policy), result)

    def test_duplicate_snapshot_rejected_before_fetch(self):
        self.create()
        with self.assertRaisesRegex(source.AuditError, "SNAPSHOT_ALREADY_EXISTS"):
            self.create()
        self.assertEqual(len(self.calls), 1)

    def test_wrong_blob_does_not_promote_snapshot(self):
        with self.assertRaisesRegex(source.AuditError, "BLOB_MISMATCH"):
            source.acquire(self.root, self.policy, lambda *_: b"x" * len(self.data))
        self.assertFalse(self.target.exists())

    def test_wrong_size_rejected(self):
        with self.assertRaisesRegex(source.AuditError, "SIZE_MISMATCH"):
            source.acquire(self.root, self.policy, lambda *_: self.data + b"\n")
        self.assertFalse(self.target.exists())

    def test_outside_scope_rejected_before_fetch(self):
        policy = source.Policy(self.policy.repository, self.policy.commit,
                               (source.FileSpec("data/example.py", self.spec.size, self.spec.blob),))
        with self.assertRaisesRegex(source.AuditError, "PATH_NOT_ALLOWED"):
            source.acquire(self.root, policy, self.fetch)
        self.assertEqual(self.calls, [])

    def test_duplicate_path_rejected(self):
        with self.assertRaisesRegex(source.AuditError, "DUPLICATE_PATH"):
            source.validate_policy(source.Policy(self.policy.repository, self.policy.commit, (self.spec, self.spec)))

    def test_bad_commit_rejected(self):
        with self.assertRaisesRegex(source.AuditError, "COMMIT_INVALID"):
            source.validate_policy(source.Policy(self.policy.repository, "main", (self.spec,)))

    def test_synthetic_sensitive_marker_rejected(self):
        data = b"# " + b"-----BEGIN " + b"PRIVATE KEY-----\n"
        spec = source.FileSpec(self.spec.path, len(data), source.blob_sha(data))
        with self.assertRaisesRegex(source.AuditError, "CONTENT_SCREEN_REVIEW"):
            source.inspect_bytes(data, spec)

    def test_syntax_error_rejected_without_execution(self):
        data = b"def broken(\n"
        spec = source.FileSpec(self.spec.path, len(data), source.blob_sha(data))
        with self.assertRaisesRegex(source.AuditError, "SOURCE_PARSE_FAILED"):
            source.inspect_bytes(data, spec)

    def test_source_is_not_executed(self):
        data = b"raise RuntimeError('not executed')\n"
        spec = source.FileSpec(self.spec.path, len(data), source.blob_sha(data))
        source.inspect_bytes(data, spec)

    def test_manifest_tamper_rejected(self):
        self.create()
        f = self.target / "manifest.json"
        data = json.loads(f.read_text())
        data["content_classification"] = "APPROVED"
        f.write_text(json.dumps(data))
        with self.assertRaisesRegex(source.AuditError, "MANIFEST_MISMATCH"):
            source.verify_snapshot(self.target, self.policy)

    def test_extra_file_rejected(self):
        self.create()
        (self.target / "extra.py").write_text("pass\n")
        with self.assertRaisesRegex(source.AuditError, "SNAPSHOT_LAYOUT"):
            source.verify_snapshot(self.target, self.policy)

    def test_symlink_rejected(self):
        self.create()
        path = self.target / self.spec.path
        path.unlink()
        path.symlink_to(self.target / "manifest.json")
        with self.assertRaises(OSError):
            source.verify_snapshot(self.target, self.policy)

    def test_unsafe_permissions_rejected(self):
        self.create()
        (self.target / self.spec.path).chmod(0o644)
        with self.assertRaisesRegex(source.AuditError, "FILE_UNSAFE"):
            source.verify_snapshot(self.target, self.policy)

    def test_lock_contention_rejected(self):
        lock = self.root / ".pilot.lock"
        with lock.open("w") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaisesRegex(source.AuditError, "ACQUISITION_BUSY"):
                self.create()
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
