"""Restricted, offline-verifiable source acquisition. No inference or code execution."""
from __future__ import annotations

import argparse
import ast
import fcntl
import hashlib
import json
import os
import pwd
import re
import stat
import tempfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


class AuditError(Exception):
    """Bounded, safe reason code."""


def require(condition: bool, code: str) -> None:
    if not condition:
        raise AuditError(code)


@dataclass(frozen=True)
class FileSpec:
    path: str
    size: int
    blob: str


@dataclass(frozen=True)
class Policy:
    repository: str
    commit: str
    files: tuple[FileSpec, ...]


PILOT = Policy(
    "Kusanagi8200/Mini-Kuzai",
    "a47bd4341fb30269848c3571822b2272b7cb7a6f",
    (
        FileSpec("mini_kuzai/phase03_conversation.py", 1760, "6da3a9b9bdf85f91be297ee839bb1ba647156bc3"),
        FileSpec("mini_kuzai/phase03_segmentation.py", 5419, "c8f935901bba69ee3acdd9959c28cf2b5e3e325f"),
        FileSpec("mini_kuzai/phase03_v62_trainer.py", 82708, "d16da9eea359e5af50335e5b7d0745094ce9585b"),
        FileSpec("mini_kuzai/tokenizer_v56.py", 14775, "e36589a107fec75d13e77c0c88e03da337fab88f"),
    ),
)
SNAPSHOT_ROOT = Path("/var/lib/kuz-audit/snapshots")
PATTERNS = (
    rb"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    rb"gh[pousr]_[A-Za-z0-9]{20,}",
    rb"github_pat_[A-Za-z0-9_]{20,}",
    rb"(?:AKIA|ASIA)[A-Z0-9]{16}",
)


def validate_policy(policy: Policy) -> None:
    require(bool(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", policy.repository)), "REPOSITORY_INVALID")
    require(bool(re.fullmatch(r"[0-9a-f]{40}", policy.commit)), "COMMIT_INVALID")
    require(0 < len(policy.files) <= 64, "FILE_COUNT_INVALID")
    seen = set()
    for spec in policy.files:
        p = PurePosixPath(spec.path)
        require(
            not p.is_absolute() and p.as_posix() == spec.path
            and len(p.parts) == 2 and p.parts[0] == "mini_kuzai"
            and bool(re.fullmatch(r"[A-Za-z0-9_]+\.py", p.name)),
            "PATH_NOT_ALLOWED",
        )
        require(spec.path not in seen, "DUPLICATE_PATH")
        require(type(spec.size) is int and 0 < spec.size <= 1024 * 1024, "SIZE_INVALID")
        require(bool(re.fullmatch(r"[0-9a-f]{40}", spec.blob)), "BLOB_INVALID")
        seen.add(spec.path)
    require(sum(s.size for s in policy.files) <= 8 * 1024 * 1024, "TOTAL_SIZE_INVALID")


def private_directory(path: Path) -> None:
    info = path.lstat()
    require(path.is_absolute() and path.resolve(strict=True) == path, "DIRECTORY_UNSAFE")
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid()
            and stat.S_IMODE(info.st_mode) == 0o700, "DIRECTORY_PERMISSIONS")


def read_regular(path: Path, limit: int) -> bytes:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                and info.st_uid == os.geteuid()
                and stat.S_IMODE(info.st_mode) == 0o600, "FILE_UNSAFE")
        require(info.st_size <= limit, "FILE_TOO_LARGE")
        data = stream.read(limit + 1)
        require(len(data) <= limit and len(data) == info.st_size, "FILE_SIZE_CHANGED")
        return data


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def inspect_bytes(data: bytes, spec: FileSpec) -> tuple[dict, dict]:
    require(len(data) == spec.size, "SIZE_MISMATCH")
    require(blob_sha(data) == spec.blob, "BLOB_MISMATCH")
    require(b"\0" not in data and not data.startswith(b"version https://git-lfs.github.com/spec/v1"),
            "NON_SOURCE_CONTENT")
    try:
        source = data.decode("utf-8", errors="strict")
        tree = ast.parse(source)
    except (UnicodeError, SyntaxError, RecursionError, ValueError):
        raise AuditError("SOURCE_PARSE_FAILED") from None
    require(not any(re.search(p, data) for p in PATTERNS), "CONTENT_SCREEN_REVIEW")
    entry = {
        "path": spec.path,
        "size": spec.size,
        "git_blob": spec.blob,
        "sha256": hashlib.sha256(data).hexdigest(),
    }
    counts = {
        "lines": len(data.splitlines()),
        "functions": sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(tree)),
        "classes": sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree)),
    }
    return entry, counts


def expected_manifest(policy: Policy, entries: list[dict]) -> dict:
    return {
        "repository": policy.repository.split("/")[-1],
        "source_commit": policy.commit,
        "content_classification": "PENDING",
        "files": entries,
    }


def snapshot_name(policy: Policy) -> str:
    return policy.repository.split("/")[-1] + "-" + policy.commit[:12]


def verify_snapshot(path: Path, policy: Policy = PILOT) -> dict:
    validate_policy(policy)
    private_directory(path)
    require({p.name for p in path.iterdir()} == {"mini_kuzai", "manifest.json"}, "SNAPSHOT_LAYOUT")
    code = path / "mini_kuzai"
    private_directory(code)
    require({p.name for p in code.iterdir()} == {PurePosixPath(f.path).name for f in policy.files},
            "SNAPSHOT_FILES")
    try:
        manifest = json.loads(read_regular(path / "manifest.json", 128 * 1024))
    except (UnicodeError, ValueError):
        raise AuditError("MANIFEST_INVALID") from None
    entries, counts = [], {"lines": 0, "functions": 0, "classes": 0}
    for spec in policy.files:
        entry, metrics = inspect_bytes(read_regular(path / spec.path, spec.size), spec)
        entries.append(entry)
        for key in counts:
            counts[key] += metrics[key]
    require(manifest == expected_manifest(policy, entries), "MANIFEST_MISMATCH")
    return {"files": len(entries), **counts, "content_classification": "PENDING"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch_exact(url: str, limit: int) -> bytes:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with opener.open(url, timeout=30) as response:
        require(response.status == 200 and response.geturl() == url, "HTTP_RESPONSE_INVALID")
        return response.read(limit + 1)


def acquire(root: Path, policy: Policy = PILOT, fetcher=fetch_exact) -> dict:
    validate_policy(policy)
    private_directory(root)
    target = root / snapshot_name(policy)
    lock = os.open(root / ".pilot.lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        info = os.fstat(lock)
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid()
                and info.st_nlink == 1 and stat.S_IMODE(info.st_mode) == 0o600, "LOCK_UNSAFE")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise AuditError("ACQUISITION_BUSY") from None
        require(not os.path.lexists(target), "SNAPSHOT_ALREADY_EXISTS")
        stage = Path(tempfile.mkdtemp(prefix=".pilot-", dir=root))
        (stage / "mini_kuzai").mkdir(mode=0o700)
        entries = []
        for spec in policy.files:
            url = f"https://raw.githubusercontent.com/{policy.repository}/{policy.commit}/{spec.path}"
            data = fetcher(url, spec.size)
            entry, _ = inspect_bytes(data, spec)
            with (stage / spec.path).open("xb") as stream:
                stream.write(data)
            entries.append(entry)
        with (stage / "manifest.json").open("x", encoding="utf-8") as stream:
            json.dump(expected_manifest(policy, entries), stream, indent=2)
            stream.write("\n")
        metrics = verify_snapshot(stage, policy)
        require(not os.path.lexists(target), "SNAPSHOT_ALREADY_EXISTS")
        stage.rename(target)
        return metrics
    finally:
        os.close(lock)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("verify", "acquire"))
    args = parser.parse_args()
    os.umask(0o077)
    try:
        require(os.geteuid() != 0 and pwd.getpwuid(os.geteuid()).pw_name == "kuz-audit",
                "WORKER_REQUIRED")
        private_directory(SNAPSHOT_ROOT)
        metrics = (verify_snapshot(SNAPSHOT_ROOT / snapshot_name(PILOT))
                   if args.operation == "verify" else acquire(SNAPSHOT_ROOT))
    except AuditError as exc:
        print(f"PILOT_SOURCE_STATUS=FAIL\nREASON={exc}")
        return 1
    except Exception:
        print("PILOT_SOURCE_STATUS=FAIL\nREASON=IO_OR_VALIDATION_ERROR")
        return 1
    print("PILOT_SOURCE_STATUS=PASS")
    print(f"FILES_VERIFIED={metrics['files']}\nSOURCE_LINES={metrics['lines']}")
    print(f"FUNCTIONS={metrics['functions']}\nCLASSES={metrics['classes']}")
    print("CONTENT_CLASSIFICATION=PENDING\nSOURCE_EXECUTED=0\nINFERENCE_STARTED=0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
