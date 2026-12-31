# KUZ-AUDIT - GATE 04B MOCK UI AND IPC

Status: SOURCE IMPLEMENTATION / FHC2 QUALIFICATION PENDING

---

#### **`UI AND TRANSPORT`**

The PHP source in public/index.php and app/mock_client.php uses a fixed local Unix socket address and bounded newline-delimited JSON. The mock protocol in engine/mock_ipc.py has no listener entry point; it accepts one already connected socket and checks Linux SO_PEERCRED against a caller-supplied allowed UID. Only list, submit, cancel and synthetic report requests are exposed. A fixture controls mock completion. No source acquisition, inference, production service, Git or report publication is implemented by this transport.

The UI lists the eleven inventory IDs and separates CLONE, SYNC GITHUB and AUDIT CODE. Only Mini-Kuzai is mock-enabled. The local source commit is deliberately unavailable in simulation. Status is refreshed independently of submission with an explicit refresh action. The 50 most recent synthetic jobs can be inspected and eligible simulated reports downloaded as TXT, MD or JSON. Reports are generated in memory from a completed mock audit ID; these are not real audit artifacts.

Fail-closed HTTP entry conditions: HTTPS=on, trusted Apache REMOTE_USER matching the explicitly configured KUZ_AUDIT_ADMIN, KUZ_AUDIT_MOCK_UI=1, secure session and CSRF validation. Do not populate those server-side variables from headers or browser input. The Apache vhost, real authentication configuration, Unix socket permissions, peer UID, web server rate limits and production process isolation are NOT provisioned here. The interface remains disabled unless explicitly configured. The PHP CLI test can use a temporary socket path; HTTP cannot override it.

---

#### **`QUALIFICATION`**

04A verified 16 queue tests under the FHC2 worker identity (GOGIT receipt 2026-12-30). 04B adds 12 Python IPC tests, one PHP CLI transport test (skips only where PHP is unavailable), and 20 PHP CLI helper assertions. Run in a temporary readable checkout under the unprivileged worker: python3 -B -m unittest discover -s tests -p test_job_queue.py -v; python3 -B -m unittest discover -s tests -p test_mock_ipc.py -v; php -l app/mock_client.php; php -l public/index.php; php tests/test_mock_client.php. The PHP transport test must not skip on FHC2. No permanent socket or database is created. Production HTTP/authentication, visual browser review and actual report artifact downloads remain to be qualified separately before deployment.

---

KUZNETWORK KUSANAGI 2027
