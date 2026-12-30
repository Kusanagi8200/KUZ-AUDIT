"""Offline-only queue prototype. No Git, source access, inference or execution backend."""
from __future__ import annotations

from contextlib import contextmanager
import datetime as dt
import os
import re
import sqlite3
import stat
import uuid
from pathlib import Path


ACTIVE = ("QUEUED", "RUNNING", "CANCEL_REQUESTED", "RECOVERY_REQUIRED")
REPOS = (
    "Mini-Kuzai", "KUZAI-AGENTS", "KUZAI-TRAIN", "KUZ-TENSA", "KUZAI-CHAT",
    "KUZAI-MONITOR", "KUZAI.ORG-VS2", "KUZ-DIN", "Mini-Kuzai_YOUTUBE",
    "KUZ-TERMUX-RESULTS", "KUZCOIN",
)
OPERATIONS = ("CLONE", "SYNC_GITHUB", "AUDIT_CODE")


class QueueError(Exception):
    """Public-safe fixed reason code."""


def require(condition, reason):
    if not condition:
        raise QueueError(reason)


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def valid_id(value):
    return isinstance(value, str) and bool(re.fullmatch(
        r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}", value))


class JobQueue:
    def __init__(self, directory: Path):
        require(directory.is_absolute() and directory.resolve(strict=True) == directory, "STATE_PATH")
        info = directory.lstat()
        require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid()
                and stat.S_IMODE(info.st_mode) == 0o700, "STATE_PERMISSIONS")
        self.path = directory / "mock-queue.sqlite3"
        fd = os.open(self.path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        try:
            info = os.fstat(fd)
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                    and info.st_uid == os.geteuid() and stat.S_IMODE(info.st_mode) == 0o600,
                    "DB_PERMISSIONS")
        finally:
            os.close(fd)
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=DELETE")
            db.execute("BEGIN IMMEDIATE")
            version = db.execute("PRAGMA user_version").fetchone()[0]
            require(version in (0, 1), "SCHEMA_VERSION")
            if version == 0:
                require(db.execute("SELECT COUNT(*) FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchone()[0] == 0,
                        "SCHEMA_UNRECOGNIZED")
                db.execute("""
                    CREATE TABLE jobs (
                        id TEXT PRIMARY KEY, request_id TEXT UNIQUE NOT NULL,
                        repository TEXT NOT NULL CHECK(repository='Mini-Kuzai'),
                        operation TEXT NOT NULL CHECK(operation IN ('CLONE','SYNC_GITHUB','AUDIT_CODE')),
                        state TEXT NOT NULL CHECK(state IN ('QUEUED','RUNNING','CANCEL_REQUESTED',
                            'RECOVERY_REQUIRED','CANCELLED','COMPLETE','FAILED')),
                        created TEXT NOT NULL, updated TEXT NOT NULL
                    )
                """)
                db.execute("""CREATE UNIQUE INDEX one_active_job ON jobs((1))
                    WHERE state IN ('QUEUED','RUNNING','CANCEL_REQUESTED','RECOVERY_REQUIRED')""")
                db.execute("PRAGMA user_version=1")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        try:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA busy_timeout=5000")
            with db:
                yield db
        finally:
            db.close()

    def list(self):
        with self.connect() as db:
            return [dict(row) for row in db.execute(
                "SELECT * FROM jobs ORDER BY created DESC, id DESC LIMIT 50")]

    def submit(self, repository, operation, request_id, confirmed):
        require(repository == "Mini-Kuzai" and operation in OPERATIONS, "OPERATION_NOT_ENABLED")
        require(confirmed is True, "OPERATOR_CONFIRMATION_REQUIRED")
        require(valid_id(request_id), "REQUEST_ID_INVALID")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute("SELECT * FROM jobs WHERE request_id=?", (request_id,)).fetchone()
            if existing is not None:
                require(existing["repository"] == repository and existing["operation"] == operation, "REQUEST_ID_CONFLICT")
                return dict(existing)
            require(db.execute("SELECT 1 FROM jobs WHERE state IN (?,?,?,?)", ACTIVE).fetchone() is None,
                    "ACTIVE_JOB_EXISTS")
            acquired = db.execute("SELECT 1 FROM jobs WHERE operation IN ('CLONE','SYNC_GITHUB') AND state='COMPLETE'").fetchone() is not None
            require(operation == "CLONE" or acquired, "LOCAL_SOURCE_REQUIRED")
            require(operation != "CLONE" or not acquired, "LOCAL_SOURCE_EXISTS")
            identifier = str(uuid.uuid4())
            created = now()
            db.execute("INSERT INTO jobs VALUES (?,?,?,?,?,?,?)",
                       (identifier, request_id, repository, operation, "QUEUED", created, created))
            return dict(db.execute("SELECT * FROM jobs WHERE id=?", (identifier,)).fetchone())

    def cancel(self, identifier):
        require(valid_id(identifier), "JOB_ID_INVALID")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM jobs WHERE id=?", (identifier,)).fetchone()
            require(row is not None, "JOB_NOT_FOUND")
            target = {"QUEUED": "CANCELLED", "RUNNING": "CANCEL_REQUESTED"}.get(row["state"])
            if target:
                db.execute("UPDATE jobs SET state=?, updated=? WHERE id=?", (target, now(), identifier))
            return dict(db.execute("SELECT * FROM jobs WHERE id=?", (identifier,)).fetchone())

    def claim(self):
        """Internal worker-only API; not exposed over operator IPC."""
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM jobs WHERE state='QUEUED'").fetchone()
            if row is None:
                return None
            db.execute("UPDATE jobs SET state='RUNNING', updated=? WHERE id=?", (now(), row["id"]))
            return dict(db.execute("SELECT * FROM jobs WHERE id=?", (row["id"],)).fetchone())

    def finish(self, identifier, outcome):
        """Caller must establish that outstanding work is complete."""
        require(valid_id(identifier), "JOB_ID_INVALID")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM jobs WHERE id=?", (identifier,)).fetchone()
            require(row is not None, "JOB_NOT_FOUND")
            allowed = {
                "RUNNING": ("COMPLETE", "FAILED", "RECOVERY_REQUIRED"),
                "CANCEL_REQUESTED": ("CANCELLED", "RECOVERY_REQUIRED"),
            }
            require(outcome in allowed.get(row["state"], ()), "TRANSITION_DENIED")
            db.execute("UPDATE jobs SET state=?, updated=? WHERE id=?", (outcome, now(), identifier))
            return dict(db.execute("SELECT * FROM jobs WHERE id=?", (identifier,)).fetchone())


def dispatch(queue, request):
    require(isinstance(request, dict), "INVALID_REQUEST")
    action = request.get("action")
    if action == "list":
        require(set(request) == {"action"}, "INVALID_FIELDS")
        return {"ok": True, "jobs": queue.list(),
                "repositories": [{"id": name, "mock_enabled": name == "Mini-Kuzai"} for name in REPOS],
                "mock_only": True, "inference_enabled": False, "source_network_enabled": False}
    if action == "submit":
        require(set(request) == {"action", "repository", "operation", "request_id", "confirmed"},
                "INVALID_FIELDS")
        return {"ok": True, "job": queue.submit(request["repository"], request["operation"],
                                                request["request_id"], request["confirmed"])}
    if action == "cancel":
        require(set(request) == {"action", "job_id"}, "INVALID_FIELDS")
        return {"ok": True, "job": queue.cancel(request["job_id"])}
    raise QueueError("ACTION_NOT_ALLOWED")
