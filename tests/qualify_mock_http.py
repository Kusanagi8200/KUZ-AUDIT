"""Gate 04C: disposable loopback HTTP qualification, never an Apache deployment.

The copied PHP client receives a temporary socket address. The router simulates
trusted server identity and TLS metadata ONLY for this isolated test. No real
TLS, production Apache authentication, source acquisition or inference occurs.
"""
import argparse
import base64
import http.client as http_client
from http.cookies import SimpleCookie
from html.parser import HTMLParser
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import tempfile
import threading
import time
from urllib.parse import urlencode

from engine.job_queue import JobQueue
from engine.mock_ipc import serve_connection


class Forms(HTMLParser):
    def __init__(self):
        super().__init__()
        self.forms = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "form":
            self.current = {}
        if tag == "input" and self.current is not None and attrs.get("type") == "hidden":
            self.current[attrs["name"]] = attrs.get("value", "")

    def handle_endtag(self, tag):
        if tag == "form" and self.current is not None:
            self.forms.append(self.current)
            self.current = None


ROUTER = r"""<?php
declare(strict_types=1);
// Test fixture only. Never copy into a deployed document root.
if (PHP_SAPI !== 'cli-server' || getenv('KUZ_FIXTURE') !== '1') {
    http_response_code(403); exit;
}
header('X-Kuz-Fixture: ' . getenv('KUZ_FIXTURE_ID'));
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
if ($path === '/style.css') return false;
if ($path !== '/' && $path !== '/index.php') {
    http_response_code(404); exit;
}
unset($_SERVER['REMOTE_USER'], $_SERVER['KUZ_AUDIT_ADMIN'], $_SERVER['KUZ_AUDIT_MOCK_UI']);
$_SERVER['HTTPS'] = 'on';
$_SERVER['KUZ_AUDIT_ADMIN'] = 'fixture-admin';
$_SERVER['KUZ_AUDIT_MOCK_UI'] = '1';
if (($_SERVER['PHP_AUTH_USER'] ?? '') === 'fixture-admin'
    && hash_equals((string)getenv('KUZ_FIXTURE_PASSWORD'), (string)($_SERVER['PHP_AUTH_PW'] ?? ''))) {
    $_SERVER['REMOTE_USER'] = 'fixture-admin';
}
require __DIR__ . '/public/index.php';
"""


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


def run(preview_path=None):
    require(os.geteuid() != 0, "UNPRIVILEGED_WORKER_REQUIRED")
    php = shutil.which("php")
    require(php is not None, "PHP_CLI_REQUIRED")
    source = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="kuz-http-") as name:
        root = Path(name)
        for file in ("public/index.php", "public/style.css", "app/mock_client.php"):
            dest = root / file
            dest.parent.mkdir(exist_ok=True)
            shutil.copyfile(source / file, dest)
        state = root / "state"
        state.mkdir(mode=0o700)
        sessions = root / "sessions"
        sessions.mkdir(mode=0o700)
        queue = JobQueue(state)
        sockpath = root / "mock.sock"
        client_file = root / "app/mock_client.php"
        original = client_file.read_text()
        old = "const KUZ_SOCKET = '/run/kuz-audit/mock-queue.sock';"
        require(original.count(old) == 1, "SOCKET_FIXTURE_EXPECTATION")
        # Only the disposable copy is modified; no HTTP-controlled socket path.
        client_file.write_text(original.replace(old, f"const KUZ_SOCKET = '{sockpath}';"))
        router = root / "router.php"
        router.write_text(ROUTER)

        with socket.socket(socket.AF_UNIX) as listener:
            listener.bind(str(sockpath))
            os.chmod(sockpath, 0o600)
            listener.listen(4)
            listener.settimeout(0.2)
            stop = threading.Event()

            def service():
                while not stop.is_set():
                    try:
                        conn, _ = listener.accept()
                    except TimeoutError:
                        continue
                    except OSError:
                        break
                    serve_connection(conn, queue, os.geteuid())

            thread = threading.Thread(target=service, daemon=True)
            thread.start()
            password = secrets.token_urlsafe(24)
            fixture_id = secrets.token_hex(16)
            env = dict(os.environ, KUZ_FIXTURE="1", KUZ_FIXTURE_ID=fixture_id,
                       KUZ_FIXTURE_PASSWORD=password)
            with socket.socket(socket.AF_INET) as probe:
                probe.bind(("127.0.0.1", 0))
                port = probe.getsockname()[1]
            cookie = ""
            auth = "Basic " + base64.b64encode(("fixture-admin:" + password).encode()).decode()

            def http(method, path, *, authenticated=True, fields=None, extra=None):
                nonlocal cookie
                headers = {}
                if authenticated:
                    headers["Authorization"] = auth
                    if cookie:
                        # Deliberately replay secure session cookie within loopback HTTP fixture.
                        headers["Cookie"] = cookie
                if extra:
                    headers.update(extra)
                body = None
                if fields is not None:
                    body = urlencode(fields)
                    headers["Content-Type"] = "application/x-www-form-urlencoded"
                conn = http_client.HTTPConnection("127.0.0.1", port, timeout=5)
                try:
                    conn.request(method, path, body=body, headers=headers)
                    r = conn.getresponse()
                    data = r.read(1_048_577)
                    require(len(data) <= 1_048_576, "RESPONSE_LIMIT")
                    reply = dict(r.getheaders())
                    require(r.getheader("X-Kuz-Fixture") == fixture_id or path == "/style.css",
                            "FIXTURE_ID_MISMATCH")
                    if authenticated and r.getheader("Set-Cookie"):
                        jar = SimpleCookie()
                        jar.load(r.getheader("Set-Cookie"))
                        session = jar.get("KUZ_AUDIT_MOCK")
                        if session:
                            cookie = "KUZ_AUDIT_MOCK=" + session.value
                    return r.status, reply, data.decode("utf-8")
                finally:
                    conn.close()

            def page():
                status, _, text = http("GET", "/index.php")
                require(status == 200 and "MODE SIMULATION" in text, "DASHBOARD")
                return text

            def submit_fields(op):
                parser = Forms()
                parser.feed(page())
                fields = next(f for f in parser.forms
                              if f.get("action") == "submit" and f.get("repository") == "Mini-Kuzai")
                return dict(fields, operation=op, confirmed="1")

            def submit(op):
                fields = submit_fields(op)
                require(http("POST", "/index.php", fields=fields)[0] == 303, "POST_REDIRECT")
                matches = [j for j in queue.list() if j["request_id"] == fields["request_id"]]
                require(len(matches) == 1 and matches[0]["operation"] == op, "QUEUE_SUBMISSION")
                return matches[0]

            def complete(op):
                job = submit(op)
                require(queue.claim()["id"] == job["id"], "MOCK_CLAIM")
                finished = queue.finish(job["id"], "COMPLETE")
                require(finished["state"] == "COMPLETE", "MOCK_COMPLETE")
                return job

            checks = 0

            def check(ok, label):
                nonlocal checks
                require(ok, label)
                checks += 1
                print(label + "=PASS", flush=True)

            proc = None
            try:
                with (root / "php.log").open("wb") as log:
                    proc = subprocess.Popen([php, "-d", "display_errors=0",
                        "-d", "log_errors=1", "-d", f"session.save_path={sessions}",
                        "-S", f"127.0.0.1:{port}", "-t", str(root / "public"), str(router)],
                        cwd=root, env=env, stdout=log, stderr=log)
                    deadline = time.monotonic() + 8
                    while True:
                        require(proc.poll() is None, "PHP_FIXTURE_EXITED")
                        try:
                            first = http("GET", "/index.php", authenticated=False)
                            break
                        except (ConnectionRefusedError, ConnectionResetError, http_client.RemoteDisconnected):
                            require(time.monotonic() < deadline, "PHP_FIXTURE_TIMEOUT")
                            time.sleep(0.05)
                    check(first[0] == 403, "UNAUTHENTICATED_DENIED")
                    check(http("GET", "/index.php", authenticated=False, extra={
                        "Remote-User":"fixture-admin","Kuz-Audit-Admin":"fixture-admin"})[0] == 403,
                        "SPOOFED_IDENTITY_DENIED")
                    check(http("GET", "/index.php", authenticated=False,
                               extra={"Authorization":"Basic ZmFrZTpmYWtl"})[0] == 403, "WRONG_CREDENTIAL_DENIED")
                    status, headers, body = http("GET", "/index.php")
                    check(status == 200 and all(repo in body for repo in
                        ("Mini-Kuzai","KUZAI-AGENTS","KUZAI-TRAIN","KUZ-TENSA","KUZAI-CHAT",
                         "KUZAI-MONITOR","KUZAI.ORG-VS2","KUZ-DIN","Mini-Kuzai_YOUTUBE",
                         "KUZ-TERMUX-RESULTS","KUZCOIN")), "INVENTORY_HTTP")
                    cookie_flags = headers.get("Set-Cookie","").lower()
                    check(all(flag in cookie_flags for flag in ("secure","httponly","samesite=strict")),
                          "SESSION_COOKIE_FLAGS")
                    check("no-store" in headers.get("Cache-Control","").lower() and
                          "frame-ancestors 'none'" in headers.get("Content-Security-Policy",""), "SECURITY_HEADERS")
                    check(http("GET", "/style.css")[0] == 200, "STYLESHEET_HTTP")
                    invalid = submit_fields("CLONE")
                    invalid["csrf"] = "invalid"
                    check(http("POST", "/index.php", fields=invalid)[0] == 303 and not queue.list(), "CSRF_DENIED")
                    check(http("POST", "/index.php", fields=submit_fields("AUDIT_CODE"))[0] == 303
                          and not queue.list(), "AUDIT_BEFORE_ACQUISITION_DENIED")
                    complete("CLONE")
                    check("Acquise (simulation)" in page(), "CLONE_MOCK_HTTP")
                    complete("SYNC_GITHUB")
                    check(any(j["operation"] == "SYNC_GITHUB" and j["state"] == "COMPLETE"
                              for j in queue.list()), "SYNC_MOCK_HTTP")
                    audit = complete("AUDIT_CODE")
                    complete("AUDIT_CODE")
                    check(sum(j["operation"] == "SYNC_GITHUB" for j in queue.list()) == 1 and
                          sum(j["operation"] == "AUDIT_CODE" for j in queue.list()) == 2, "LOCAL_AUDIT_REUSE")
                    report_url = "/index.php?" + urlencode({"action":"report","job_id":audit["id"],"format":"txt"})
                    check(http("GET", report_url, authenticated=False)[0] == 403, "PRIVATE_REPORT_DENIED")
                    for fmt in ("txt","md","json"):
                        url = "/index.php?" + urlencode({"action":"report","job_id":audit["id"],"format":fmt})
                        code, hdr, data = http("GET", url)
                        check(code == 200 and "MOCK_ONLY" in data and
                              f'mock-{audit["id"]}.{fmt}' in hdr.get("Content-Disposition",""),
                              "DOWNLOAD_" + fmt.upper())
                    check(http("GET", "/index.php?action=report&job_id=../etc&format=txt")[0] == 404,
                          "REPORT_TRAVERSAL_DENIED")
                    pending = submit("AUDIT_CODE")
                    parser = Forms()
                    parser.feed(page())
                    cancel = next(f for f in parser.forms if f.get("action") == "cancel" and f.get("job_id") == pending["id"])
                    check(http("POST","/index.php",fields=cancel)[0] == 303 and
                          any(j["id"] == pending["id"] and j["state"] == "CANCELLED" for j in queue.list()),
                          "CANCEL_HTTP")
                    check(http("PUT", "/index.php")[0] == 405, "METHOD_DENIED")
                    preview_html = page() if preview_path is not None else None
                    # Backend unavailable: stop temporary listener, then verify fail closed.
                    stop.set()
                    thread.join(3)
                    require(not thread.is_alive(), "FIXTURE_SOCKET_STOP")
                    listener.close()
                    offline = page()
                    check("Backend de test non actif" in offline and 'disabled' in offline,
                          "BACKEND_UNAVAILABLE_FAIL_CLOSED")
                    print(f"HTTP_FIXTURE_TESTS={checks}_PASS")
                    if preview_path is not None:
                        from preview_html import make_preview
                        preview = make_preview(preview_html, (root / "public/style.css").read_text())
                        with preview_path.open("x", encoding="utf-8") as output:
                            output.write(preview)
                        preview_path.chmod(0o600)
                        print("STATIC_PREVIEW_CREATED=PASS")
            finally:
                stop.set()
                thread.join(3)
                if proc is not None and proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait(timeout=5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()
    run(args.preview)
