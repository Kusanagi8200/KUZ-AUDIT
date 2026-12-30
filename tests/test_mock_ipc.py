"""Synthetic IPC and optional PHP CLI integration. No service or source network."""
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import threading
import unittest
import uuid

from engine.job_queue import JobQueue
from engine.mock_ipc import serve_connection


class MockProtocolTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.queue = JobQueue(self.root)

    def raw(self, payload, uid=None):
        client, server = socket.socketpair()
        thread = threading.Thread(target=serve_connection,
                                  args=(server, self.queue, os.geteuid() if uid is None else uid))
        thread.start()
        try:
            with client:
                client.settimeout(6)
                if payload is not None:
                    client.sendall(payload)
                    client.shutdown(socket.SHUT_WR)
                chunks = []
                while data := client.recv(4096):
                    chunks.append(data)
                return json.loads(b"".join(chunks))
        finally:
            thread.join(6)
            self.assertFalse(thread.is_alive())

    def request(self, obj):
        return self.raw(json.dumps(obj).encode() + b"\n")

    def submit(self, op):
        return self.request({"action":"submit", "repository":"Mini-Kuzai",
                             "operation":op, "request_id":str(uuid.uuid4()), "confirmed":True})

    def complete(self, op):
        job = self.submit(op)["job"]
        self.assertEqual(self.queue.claim()["id"], job["id"])
        return self.queue.finish(job["id"], "COMPLETE")

    def test_inventory(self):
        result = self.request({"action":"list"})
        self.assertTrue(result["mock_only"])
        self.assertFalse(result["active"])
        self.assertFalse(result["inference_enabled"])
        self.assertFalse(result["source_network_enabled"])
        self.assertEqual(len(result["repositories"]), 11)
        self.assertTrue(all(x["source_commit"] is None for x in result["repositories"]))

    def test_local_reuse(self):
        self.complete("CLONE")
        self.complete("AUDIT_CODE")
        self.complete("AUDIT_CODE")
        result = self.request({"action":"list"})
        self.assertTrue(result["repositories"][0]["mock_acquired"])
        self.assertEqual([x["operation"] for x in result["jobs"]], ["AUDIT_CODE","AUDIT_CODE","CLONE"])

    def test_active(self):
        job = self.submit("CLONE")["job"]
        self.assertTrue(self.request({"action":"list"})["active"])
        self.assertEqual(self.submit("CLONE")["error"], "ACTIVE_JOB_EXISTS")
        self.assertEqual(self.request({"action":"cancel","job_id":job["id"]})["job"]["state"], "CANCELLED")

    def test_peer_denied(self):
        self.assertEqual(self.raw(None, uid=os.geteuid()+1)["error"], "PEER_DENIED")

    def test_bad_frame(self):
        for payload in (b"{}", b"{}\n{}\n", b"", b'{"action":"list"}\n\n'):
            self.assertEqual(self.raw(payload)["error"], "INVALID_FRAME")

    def test_oversize(self):
        self.assertEqual(self.raw(b"x"*8193)["error"], "REQUEST_TOO_LARGE")

    def test_bad_json(self):
        for payload in (b"{broken}\n", b"[]\n", b"\xff\n", b'{"action":NaN}\n'):
            self.assertEqual(self.raw(payload)["error"], "INVALID_REQUEST")

    def test_duplicate_keys(self):
        self.assertEqual(self.raw(b'{"action":"list","action":"submit"}\n')["error"], "INVALID_REQUEST")

    def test_extra_fields(self):
        self.assertEqual(self.request({"action":"list","path":"/etc"})["error"], "INVALID_FIELDS")

    def test_worker_commands_not_exposed(self):
        for action in ("claim","finish","shell"):
            self.assertEqual(self.request({"action":action})["error"], "ACTION_NOT_ALLOWED")

    def test_report_formats(self):
        self.complete("CLONE")
        job = self.complete("AUDIT_CODE")
        for fmt in ("txt","md","json"):
            result = self.request({"action":"report","job_id":job["id"],"format":fmt})
            self.assertTrue(result["ok"])
            self.assertIn("MOCK_ONLY", result["content"])
            self.assertIn("No source was read or audited", result["content"])
            self.assertEqual(result["job_id"], job["id"])

    def test_report_denied(self):
        clone = self.complete("CLONE")
        active = self.submit("AUDIT_CODE")["job"]
        for job in (clone,active,{"id":str(uuid.uuid4())}):
            self.assertEqual(self.request({"action":"report","job_id":job["id"],"format":"txt"})["error"], "REPORT_UNAVAILABLE")
        self.assertEqual(self.request({"action":"report","job_id":"../etc","format":"txt"})["error"], "INVALID_REPORT_ID")
        self.assertEqual(self.request({"action":"report","job_id":active["id"],"format":"html"})["error"], "INVALID_REPORT_ID")

    @unittest.skipUnless(shutil.which("php"), "PHP CLI unavailable")
    def test_php_transport(self):
        address = str(self.root / "test.sock")
        listener = socket.socket(socket.AF_UNIX)
        self.addCleanup(listener.close)
        listener.bind(address)
        listener.listen(1)
        listener.settimeout(5)
        def handle():
            conn, _ = listener.accept()
            serve_connection(conn, self.queue, os.geteuid())
        thread = threading.Thread(target=handle)
        thread.start()
        try:
            proc = subprocess.run(["php", "-r",
                'require "app/mock_client.php"; echo json_encode(validateStatus(mockRequest(["action"=>"list"], $argv[1])));',
                address], check=True, capture_output=True, text=True, timeout=10)
            self.assertEqual(len(json.loads(proc.stdout)["repositories"]), 11)
        finally:
            thread.join(6)
            self.assertFalse(thread.is_alive())


if __name__ == "__main__":
    unittest.main()
