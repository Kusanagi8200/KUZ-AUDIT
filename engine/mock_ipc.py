"""Synthetic local protocol only. No listener or production entrypoint."""
import json
import socket
import sqlite3
import struct
import time

from engine.job_queue import ACTIVE, REPOS, QueueError, dispatch, require, valid_id

MAX_REQUEST = 8192
MAX_RESPONSE = 65536
TIMEOUT = 3.0
FORMATS = ("txt", "md", "json")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "INVALID_REQUEST")
        result[key] = value
    return result


def read_request(conn):
    deadline = time.monotonic() + TIMEOUT
    data = b""
    while True:
        remaining = deadline - time.monotonic()
        require(remaining > 0, "REQUEST_TIMEOUT")
        conn.settimeout(remaining)
        chunk = conn.recv(min(4096, MAX_REQUEST + 1 - len(data)))
        if not chunk:
            break
        data += chunk
        require(len(data) <= MAX_REQUEST, "REQUEST_TOO_LARGE")
    require(data.endswith(b"\n") and data.count(b"\n") == 1, "INVALID_FRAME")
    try:
        request = json.loads(data[:-1].decode("utf-8"), object_pairs_hook=unique_object,
                             parse_constant=lambda value: require(False, "INVALID_REQUEST"))
    except (ValueError, UnicodeError, RecursionError):
        raise QueueError("INVALID_REQUEST") from None
    require(isinstance(request, dict), "INVALID_REQUEST")
    return request


def inventory(queue):
    with queue.connect() as db:
        db.execute("BEGIN")
        jobs = [dict(row) for row in db.execute(
            "SELECT * FROM jobs ORDER BY rowid DESC LIMIT 50")]
        last = db.execute(
            "SELECT updated FROM jobs WHERE operation IN ('CLONE','SYNC_GITHUB') "
            "AND state='COMPLETE' ORDER BY rowid DESC LIMIT 1").fetchone()
        active = db.execute("SELECT 1 FROM jobs WHERE state IN (?,?,?,?)", ACTIVE).fetchone()
    return {"ok": True, "jobs": jobs, "active": active is not None,
            "repositories": [
                {"id": name, "mock_enabled": name == "Mini-Kuzai",
                 "mock_acquired": name == "Mini-Kuzai" and last is not None,
                 "last_mock_acquisition": last[0] if name == "Mini-Kuzai" and last else None,
                 "source_commit": None}
                for name in REPOS],
            "inference_enabled": False, "source_network_enabled": False}


def report(queue, request):
    require(set(request) == {"action", "job_id", "format"}, "INVALID_FIELDS")
    identifier, fmt = request["job_id"], request["format"]
    require(valid_id(identifier) and fmt in FORMATS, "INVALID_REPORT_ID")
    with queue.connect() as db:
        row = db.execute("SELECT * FROM jobs WHERE id=?", (identifier,)).fetchone()
    require(row is not None and row["operation"] == "AUDIT_CODE"
            and row["state"] == "COMPLETE", "REPORT_UNAVAILABLE")
    fields = {"mode": "MOCK_ONLY", "job_id": identifier, "repository": row["repository"],
              "source_commit": None, "completed_at": row["updated"],
              "message": "Synthetic report. No source was read or audited; no inference."}
    if fmt == "json":
        content = json.dumps(fields, indent=2) + "\n"
    else:
        heading = "# KUZ-AUDIT - MOCK REPORT\n" if fmt == "md" else "KUZ-AUDIT - MOCK REPORT\n"
        content = heading + "".join(f"{key}: {value if value is not None else 'NOT_APPLICABLE'}\n"
                                    for key, value in fields.items())
    return {"ok": True, "job_id": identifier, "format": fmt, "content": content}


def serve_connection(conn, queue, allowed_uid):
    """Serve one bounded exchange; peer checked before accepting any request."""
    with conn:
        try:
            require(type(allowed_uid) is int and allowed_uid >= 0, "PEER_DENIED")
            peer = conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
            _, uid, _ = struct.unpack("3i", peer)
            require(uid == allowed_uid, "PEER_DENIED")
            request = read_request(conn)
            action = request.get("action")
            if action == "list":
                require(set(request) == {"action"}, "INVALID_FIELDS")
                result = inventory(queue)
            elif action == "report":
                result = report(queue, request)
            else:
                result = dispatch(queue, request)
        except QueueError as error:
            result = {"ok": False, "error": str(error)}
        except (socket.timeout, TimeoutError):
            result = {"ok": False, "error": "REQUEST_TIMEOUT"}
        except (OSError, sqlite3.Error, TypeError, ValueError, RecursionError):
            result = {"ok": False, "error": "REQUEST_FAILED"}
        result["mock_only"] = True
        payload = json.dumps(result, ensure_ascii=True, separators=(",", ":")).encode() + b"\n"
        if len(payload) > MAX_RESPONSE:
            payload = b'{"ok":false,"error":"RESPONSE_TOO_LARGE","mock_only":true}\n'
        try:
            conn.settimeout(TIMEOUT)
            conn.sendall(payload)
        except OSError:
            pass
