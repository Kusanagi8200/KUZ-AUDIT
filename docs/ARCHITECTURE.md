# KUZ-AUDIT - ARCHITECTURE

Status: PILOT SKELETON AND SOURCE MODULE IMPLEMENTED / APPLICATION RUNTIME NOT DEPLOYED
Target: FHC2
Baseline: 0.2 (2026-12-30) - operator-controlled inference

---

#### **`SYSTEM BOUNDARY`**

KUZ-AUDIT is an independent local Apache/PHP application using an asynchronous Python audit engine. It consumes an existing local inference service; it is not an inference server or a scientific training service. It must not be coupled to an existing production repository checkout.

The UI and worker communicate through bounded application state. The model receives eligible committed source fragments and metadata, not direct filesystem, Git, operating-system or network access. Only the publisher can write Git objects to the KUZ-AUDIT remote.

```text
Operator -> authenticated PHP UI -> local bounded queue
                                  -> read-only report download
                                  -> job status and progress
CLONE / SYNC GITHUB -> source sync helper -> dedicated local clones or approved snapshots
AUDIT CODE -> single-audit guard -> local pinned source manifest (no source network)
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
| Inference client | Verify the configured local API/model and issue sequential bounded requests after operator confirmation and single-audit admission | No GPU reservation or control of external workloads |
| Report validator | Validate schema, provenance, evidence, scope and output separation | Private report store; produce candidate public projection |
| Publisher | Validate the projection again and commit/push only to KUZ-AUDIT | Separate scoped Git write credential |
| Observer | Read bounded KUZ-AUDIT job and response telemetry | No training telemetry access or write to other project state |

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
    state/                          # private worker-owned state directory
        audit.sqlite3               # planned worker-managed database
    publisher/                      # isolated KUZ-AUDIT publication checkout
/run/kuz-audit/                      # proposed socket and volatile runtime state
```

The operator-reported 03A/03B receipts verify the persistent skeleton and restricted worker identity; the SQLite database, runtime socket and deployed application files remain proposed. Host-specific permissions, mount options, disk budget, operating accounts and service names must be verified/frozen before installation. Source clones and reports must not be inside the Apache DocumentRoot. The deploy checkout and the publisher checkout are different from source clones. No credential material is committed.

---

#### **`OPERATOR INTERFACE`**

Local-only management UI with the established KUZAI-MONITOR visual language. The repository table shows name, last synchronization, branch/SHA, audit status, last result, findings summary (public-safe or authenticated private view), elapsed time and report download controls.

Actions:
- CLONE: manual first acquisition into the isolated repository root, subject to per-repository acquisition policy. An approved restricted snapshot replaces a full clone where required.
- SYNC GITHUB: manual fast-forward update of a qualified dedicated clone (or reviewed restricted snapshot renewal); CPU/network only. No background synchronization.
- AUDIT CODE: use only the already acquired qualified local revision; no GitHub request, fetch, pull or implicit sync. Display local commit and last acquisition time. Reject missing/unqualified local source and concurrent jobs. Operator confirms availability of Extensa and coordinates other workloads.
- AUDIT LOCAL: same local-source-only analysis, availability confirmation and single-audit checks, with private-only output; publication is never implicit for this operation.
- CANCEL: cooperative safe cancellation of a queued or active job, not a service kill.
- DOWNLOAD TXT / MD / JSON: immutable report identifier through authenticated download, never arbitrary filesystem path.
- HISTORY: inspect previous results for the same repository and source commit.

The user-visible AUDIT CODE flow may include publication only under a clearly displayed authorized-publication policy. No periodic inference schedule and no automatic restart of interrupted audits. UI requests return a job ID quickly; asynchronous polling reports the actual state. No artificial progress or success before verified completion.

---

#### **`JOB MODEL AND STATE`**

Proposed state machine:

```text
CLONE / SYNC: REQUESTED -> PREFLIGHT -> ACQUIRING -> VERIFIED -> COMPLETE
AUDIT: REQUESTED -> PREFLIGHT -> LOCAL_PINNED -> STATIC_ANALYSIS
          -> INFERENCE_API_CHECK -> INFERENCE -> VALIDATING -> REPORT_READY
          -> PUBLICATION_GATE -> PUBLISHING -> VERIFIED -> COMPLETE

Any stage -> BLOCKED / FAILED / CANCELLED (with reason)
REPORT_READY -> COMPLETE_LOCAL (local-only or publication not authorized)
REPORT_READY -> PUBLICATION_BLOCKED (private report retained)
```

Every transition records job ID, UTC timestamp, stage result and bounded reason code. Atomically claim at most one active job within KUZ-AUDIT in the initial implementation, serializing acquisition and audit to avoid source races; use publisher synchronization as needed. Audit jobs pin the local commit; remote freshness is not checked during audit. This is an application scope guard, not a cross-project GPU reservation. An API/model failure, timeout, cancellation or uncertain outstanding inference blocks further requests and requires safe reconciliation before the next manual audit. No automatic retrigger when the service recovers. Preserve partial evidence and actual coverage. A failed stage cannot be marked complete.

Proposed SQLite tables: repositories, jobs, stage_events, source_manifests, findings, report_artifacts, publication_receipts, cache_index (versioned schema). Store bounded telemetry, normalized finding IDs and artifact hashes; sensitive evidence stays inside restricted private artifacts. WAL mode and backup/restore procedures require qualification. No raw prompts, responses or secrets in public logs.

---

#### **`INFERENCE INTEGRATION`**

Use the existing application-compatible local Extensa API. The documented production reference is http://127.0.0.1:8087 with a 16,384-token context; the STEP 01 operator preflight confirmed model discovery, not live inference or context capacity. Verify actual capabilities and live context before integration. The authenticated administrator decides whether resources and the service are available and coordinates other workloads. KUZ-AUDIT has no runtime integration with KUZAI-TRAIN, does not inspect training telemetry and does not allocate or reserve GPU memory. No fallback or automatic context change. Use sequential bounded requests and inspect model output as untrusted data. See [inference and operator control](INFERENCE-COEXISTENCE.md) and [audit methodology](AUDIT-METHODOLOGY.md).

---

#### **`REPORTS AND OBSERVABILITY`**

Detailed TXT, Markdown and JSON reports are private artifacts. The public projection contains only authorized/redacted content with provenance and limitations. The central Git repository receives immutable historical reports, latest pointers and publication receipts under reports/<repository>/.

Provide per-job counters for file coverage, elapsed time, processed chunks, prompt/output tokens when reported by the backend, stage states, failure reasons and application-local single-audit guard state. Integration with KUZAI-MONITOR/KUZAI-AGENTS telemetry is optional and separately qualified; never claim it is deployed. Use the existing KUZ-TENSA API rather than loading an additional model.

---

#### **`FAILURE AND RECOVERY`**

No destructive source repair, no automatic service restart, no automatic training pause/resume, no unattended publication retries against changed Git state. Safe CPU stages may be resumed only after revalidating all previous evidence; a pinned source change is a new audit rather than silently mixing results. If a publication acknowledgment is lost, check remote immutable report ID and hashes before retrying. Unknown state fails closed.

See [security policy](SECURITY-POLICY.md), [GOGIT workflow](GOGIT-WORKFLOW.md) and [implementation roadmap](IMPLEMENTATION-ROADMAP.md).

---

KUZNETWORK KUSANAGI 2027
