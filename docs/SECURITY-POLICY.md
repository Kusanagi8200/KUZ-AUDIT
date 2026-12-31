# KUZ-AUDIT - SECURITY POLICY

Status: DESIGN / CONTROLS REQUIRE IMPLEMENTATION AND TESTS

---

#### **`THREAT MODEL AND NON-GOALS`**

Treat Git content, repository instructions/comments, model responses, browser requests and generated reports as untrusted input. Threats include prompt injection, shell/argument injection, path traversal, symlink escape, malformed JSON, unauthorized Git writes, exposed credentials, protected scientific data leakage, false findings, duplicate audit submissions and ambiguous inference cancellation. The system is an advisory auditor, not an autonomous developer, deployment controller or training authority.

---

#### **`PROCESS AND ACCESS SEPARATION`**

- Local authenticated operator interface; explicit authentication, CSRF defenses, fixed action schemas, rate/request limits, output escaping and access checks on every job/download.
- Apache/PHP has no root, shell-command interface, Git credentials, private filesystem traversal or direct systemd access.
- Dedicated unprivileged worker and separate restricted sync/publisher roles. Apply least privilege, local IPC peer authorization, restrictive umask, filesystem permissions and service sandboxing. Verify positive and negative access tests.
- The inference client can call only the configured loopback inference service; no external model fallback or arbitrary tool/function execution.
- Source remotes use anonymous read access when sufficient or narrowly scoped read-only credentials. Disable recursive submodule/LFS fetching and unapproved credential helpers/configuration from source content; never expose keys/tokens in prompts/logs.
- Publisher uses an independent credential restricted to KUZ-AUDIT. The model, Apache and source worker never possess the publisher credential.
- No arbitrary URL, file path, shell or Git argument supplied by web input or model response. Use fixed inventory IDs and validated internal paths. Do not execute repository code, hooks, build scripts or tests merely because a repository requests it.
- Explicit command allowlists and timeout/resource limits; no shell eval. Static tools are reviewed and qualified separately. Any future test execution is isolated, explicitly approved, non-training and unable to access protected data.

---

#### **`PROTECTED SCIENTIFIC BOUNDARY`**

No BLIND access, training, optimizer steps, checkpoint reads/mutation, scientific data release, V87 scientific execution or approval changes. No service state mutations. The source allowlist and filesystem controls must demonstrate this. The audit never receives ownership of a production scientific workflow. See [repository scope](REPOSITORY-SCOPE.md) for strict acquisition constraints.

---

#### **`PRIVATE AND PUBLIC REPORTS`**

KUZ-AUDIT is currently public. Full evidence, source excerpts, exact security exploitation details, private repository content, credentials, protected data and internal infrastructure secrets stay local; do not commit them to any Git remote. Public projection is independently derived from private findings using explicit repository publication rules, structured fields and validated allowlists. No raw model response or unreviewed free-form content in public reports. For private repositories, the default is no public source-derived findings or metadata unless the specific public fields are separately approved.

Before publishing, validate the artifact schema, source provenance, redaction/secret detection and policy. Findings involving sensitive security issues or uncertain content are withheld or reduced to explicitly permitted non-sensitive aggregate counts. Unknown classifications block publication. Retain the full report locally, with a reason code for withholding. An operator must review exceptions; never bypass redaction to achieve a PASS.

Authenticated downloads map immutable job/artifact IDs to known paths and content types. Private artifacts are not under the DocumentRoot and cannot be served by arbitrary path. Use owner-only or narrowly group-readable permissions and bounded retention; no automatic destructive retention cleanup until separately authorized. No private prompt, response or artifact content in public telemetry.

---

#### **`OPERATIONAL GATES`**

Require explicit authenticated operator confirmation of resource availability and coordination of other workloads. Before model requests verify the configured loopback API/model identity and the application-local single-audit guard. Reject duplicate/concurrent KUZ-AUDIT jobs and stop on service/model or inference failure. No shared GPU reservation, training telemetry access or cross-project admission control. No automatic start/stop/restart of kuz-tensa.service, KUZAI-AGENTS, training or other services. Changes to live service definitions or privileges require a separate deployment authorization and verified timestamped backup with SHA-256. Audit jobs cannot grant their own privileges.

A failed integrity, authorization, scope or publication control blocks the next stage. Treat an incomplete audit as incomplete, not evidence of no defects. External Git writes are restricted to reviewed reports in this repository only.

---

#### **`REQUIRED NEGATIVE TESTS`**

Demonstrate rejection of invalid repository IDs, path traversal, symlinks/submodules, dirty/divergent source, disallowed files, protected-data acquisition, credential-like output, prompt injection, malformed model responses, arbitrary tool requests, duplicate/concurrent jobs, missing operator confirmation, incorrect/unavailable API or model, inference timeout and ambiguous cancellation/recovery, unauthorized downloads, unexpected staged paths and publication destination other than KUZ-AUDIT.

---

KUZNETWORK KUSANAGI 2027
