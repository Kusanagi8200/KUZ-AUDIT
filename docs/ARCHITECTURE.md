# KUZ-AUDIT - ARCHITECTURE

Status: PROPOSED / DESIGN ONLY
Target: FHC2
Baseline: 0.1 (2026-12-30)

---

#### **`SYSTEM BOUNDARY`**

KUZ-AUDIT is an independent local Apache/PHP application using an asynchronous Python audit engine. It consumes an existing local inference service; it is not an inference server or a scientific training service. It must not be coupled to an existing production repository checkout.

The UI and worker communicate through bounded application state. The model receives eligible committed source fragments and metadata, not direct filesystem, Git, operating-system or network access. Only the publisher can write Git objects to the KUZ-AUDIT remote.

```text
Operator -> authenticated PHP UI -> local bounded queue
                                  -> read-only report download
                                  -> job status and progress
Worker -> source sync helper -> dedicated clones -> pinned source manifest
       -> deterministic analyzer -> bounded model client -> Extensa
       -> finding validator -> private artifact store
       -> public projection validator -> separate publisher -> KUZ-AUDIT
```

---

#### **`COMPONENTS`**

| Component | Responsibility | Authority |
| --- | --- | --- |
| Apache / PHP | Inventory, submit/cancel jobs, display state and authorized downloads | No Git credentials, shell, direct service control or model-selected paths |
| Queue | Durable job state and progress, idempotency, claims and cancellation requests | Fixed operation and repository IDs |
| Sync helper | Clone/fetch verified source remotes and fast-forward dedicated clones | Read-only remote access, bounded local clone writes |
| Audit worker | Generate manifests, static findings, structured inference and reports | Read eligible snapshot, write private job state |
| GPU arbiter adapter | Obtain/release verified shared reservation | No ability to start or stop engine/training |
| Report validator | Validate schema, provenance, evidence, scope and output separation | Private report store; produce candidate public projection |
| Publisher | Validate the projection again and commit/push only to KUZ-AUDIT | Separate scoped Git write credential |
| Observer | Read bounded job state and operational telemetry | No write to training or agent state |

PHP does not invoke arbitrary subprocesses. Use a fixed, authenticated local service interface or Unix socket with a strictly defined request schema. The concrete transport is frozen during implementation. SQLite is the worker-controlled state store, not an externally writable command interface. A worker API mediates UI status reads and authorized downloads.

---

#### **`PROPOSED FHC2 LAYOUT`**

```text
/opt/KUZ-AUDIT/                     # deployed application, not a source audit clone
    public/                         # Apache DocumentRoot, only intended UI assets
    app/                            # PHP server code
    engine/                         # Python worker
    config/                         # non-secret defaults
    scripts/                        # reviewed operator/maintenance entrypoints
/etc/kuz-audit/                     # host-local configuration/credential references
/var/lib/kuz-audit/
    repositories/                   # isolated dedicated source clones
    snapshots/                      # bounded, commit-pinned eligible content
    jobs/                           # per-job state and private working directories
    reports/private/                # complete local reports
    reports/public-ready/           # validated publication candidates
    cache/                          # private analysis cache
    audit.sqlite3                   # worker-managed state
    publisher/                      # isolated KUZ-AUDIT publication checkout
/run/kuz-audit/                      # proposed socket and volatile runtime state
```

These are proposed paths, not discovered directories. Host-specific permissions, mount options, disk budget, operating accounts and service names must be verified/frozen before installation. Source clones and reports must not be inside the Apache DocumentRoot. The deploy checkout and the publisher checkout are different from source clones. No credential material is committed.

---

#### **`OPERATOR INTERFACE`**

Local-only management UI with the established KUZAI-MONITOR visual language. The repository table shows name, last synchronization, branch/SHA, audit status, last result, findings summary (public-safe or authenticated private view), elapsed time and report download controls.

Actions:
- SYNC ALL / SYNC REPO: manual clone or fast-forward update; CPU/network only.
- AUDIT CODE: fresh source synchronization followed by an evidence-based audit if all gates pass.
- AUDIT LOCAL: proposed option to generate private-only output; publication is never implicit for this operation.
- CANCEL: cooperative safe cancellation of a queued or active job, not a service kill.
- DOWNLOAD TXT / MD / JSON: immutable report identifier through authenticated download, never arbitrary filesystem path.
- HISTORY: inspect previous results for the same repository and source commit.

The user-visible AUDIT CODE flow may include publication only under a clearly displayed authorized-publication policy. No periodic inference schedule and no automatic restart of interrupted audits. UI requests return a job ID quickly; asynchronous polling reports the actual state. No artificial progress or success before verified completion.

---

#### **`JOB MODEL AND STATE`**

Proposed state machine:

```text
REQUESTED -> PREFLIGHT -> SYNCING -> PINNED -> STATIC_ANALYSIS
          -> GPU_GATE -> INFERENCE -> VALIDATING -> REPORT_READY
          -> PUBLICATION_GATE -> PUBLISHING -> VERIFIED -> COMPLETE

Any stage -> BLOCKED / FAILED / CANCELLED (with reason)
REPORT_READY -> COMPLETE_LOCAL (local-only or publication not authorized)
REPORT_READY -> PUBLICATION_BLOCKED (private report retained)
```

Every transition records job ID, UTC timestamp, stage result and bounded reason code. Only one inference audit at a time; synchronize with per-repository and publisher locks as needed. A training lock is a BLOCKED result, not a request to begin automatically later. Require an explicit retrigger/resume. Preserve partial evidence and actual coverage. A failed stage cannot be marked complete.

Proposed SQLite tables: repositories, jobs, stage_events, source_manifests, findings, report_artifacts, publication_receipts, cache_index (versioned schema). Store bounded telemetry, normalized finding IDs and artifact hashes; sensitive evidence stays inside restricted private artifacts. WAL mode and backup/restore procedures require qualification. No raw prompts, responses or secrets in public logs.

---

#### **`INFERENCE INTEGRATION`**

Use the existing application-compatible local Extensa API. The documented production reference is http://127.0.0.1:8087 with a 16,384-token context; actual endpoint identity, model ID, capabilities and live context must be checked on FHC2 before integration. No fallback or automatic context change. Use sequential bounded requests and inspect model output as untrusted data. See [inference coexistence](INFERENCE-COEXISTENCE.md) and [audit methodology](AUDIT-METHODOLOGY.md).

---

#### **`REPORTS AND OBSERVABILITY`**

Detailed TXT, Markdown and JSON reports are private artifacts. The public projection contains only authorized/redacted content with provenance and limitations. The central Git repository receives immutable historical reports, latest pointers and publication receipts under reports/<repository>/.

Provide per-job counters for file coverage, elapsed time, processed chunks, prompt/output tokens when reported by the backend, stage states, failure reasons and inference reservation state. Integration with KUZAI-MONITOR/KUZAI-AGENTS telemetry is optional and separately qualified; never claim it is deployed. Use the existing KUZ-TENSA API rather than loading an additional model.

---

#### **`FAILURE AND RECOVERY`**

No destructive source repair, no automatic service restart, no automatic training pause/resume, no unattended publication retries against changed Git state. Safe CPU stages may be resumed only after revalidating all previous evidence; a pinned source change is a new audit rather than silently mixing results. If a publication acknowledgment is lost, check remote immutable report ID and hashes before retrying. Unknown state fails closed.

See [security policy](SECURITY-POLICY.md), [GOGIT workflow](GOGIT-WORKFLOW.md) and [implementation roadmap](IMPLEMENTATION-ROADMAP.md).

---

KUZNETWORK KUSANAGI 2026
