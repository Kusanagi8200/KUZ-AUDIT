# KUZ-AUDIT - INFERENCE AND GPU COEXISTENCE

Status: PROPOSED / NOT QUALIFIED ON FHC2

---

#### **`DOCUMENTED EXISTING REFERENCE`**

| Item | Reference (not a live measurement) |
| --- | --- |
| Host | FHC2, Ubuntu 24.04.4 LTS |
| GPU | NVIDIA RTX 5060 Laptop GPU, documented 8151 MiB |
| Host RAM | 32 GB |
| Engine | KUZ-TENSA / Extensa |
| Model | Qwen4-35B-A3B-NVFP4, DFlash2, INT8 KV |
| Local API | http://127.0.0.1:8087 |
| Production context | 16384 tokens |
| Experimental context | 131072 tokens, not enabled by KUZ-AUDIT |

Source: [Mini-Kuzai inference architecture](https://github.com/Kusanagi8200/Mini-Kuzai/blob/main/INFERENCE-ARCHITECTURE.md), [KUZ-TENSA](https://github.com/Kusanagi8200/KUZ-TENSA). Runtime facts and API capabilities must be independently verified at deployment. The model is external assistance to Mini-Kuzai, not its scientific model.

---

#### **`AVAILABILITY POLICY`**

| Observed state | Permitted action |
| --- | --- |
| Extensa identity/health verified, training idle, reservation acquired | Bounded inference audit |
| Mini-Kuzai training active or starting | Block inference audit |
| Shared reservation unavailable | Block inference audit |
| Extensa stopped, health/identity unknown | Block inference audit |
| Another audit in progress | Block inference audit |
| Unknown training, lease or GPU state | Block inference audit |

Manual repository synchronization and CPU inventory can be independent of inference when safe and explicitly requested. The user must initiate the audit; no scheduled jobs or automatic start when Extensa later becomes available. Do not restart the engine, alter its model/context configuration or provide fallback inference.

---

#### **`SHARED COOPERATIVE RESERVATION`**

A check of process names, VRAM or HTTP health alone is not sufficient; it leaves a race between audit start and training start. A common arbitration interface must be designed and qualified with the actual training launcher/control path and any conflicting inference consumers. The authoritative reservation and authoritative training status must be checked atomically or within the same critical section, before any GPU work. Every authorized training start path must participate. If any training path bypasses this interface or status is unknown, disable KUZ-AUDIT live inference.

Proposed semantics:
1. AUDIT requests a bounded, single-job reservation.
2. Arbiter checks no training/starting lease, engine identity/health and policy, then grants a lease with owner and job ID.
3. TRAINING must request an exclusive incompatible reservation before starting training. It has priority for future reservations and must wait for safe audit release; no forced GPU preemption or automatic killing.
4. Audit rechecks reservation ownership and engine identity immediately before each request and at safe chunk boundaries. It stops submitting new work if the reservation is lost or training is pending under the agreed handoff policy.
5. Cancellation/release occurs only after outstanding inference is known complete or safely handled. A client timeout is not proof server GPU work has stopped.
6. Stale leases or worker crashes require authoritative reconciliation and fail closed. No inferred success from a removed lock file.

The concrete lock/lease storage, ownership, timeout, heartbeat and recovery mechanism are not yet selected. It must be shared, atomic and proven across the actual KUZAI-TRAIN and KUZ-TENSA control paths. Never alter those production services during the design stage.

---

#### **`CONTEXT AND LOAD CONTROL`**

Use one sequential inference stream at first; preserve existing agent/chat consumers. Derive request budgets using the actual tokenizer or conservative measured service limits. Reserve tokens for fixed instructions, source snippets, related symbols, structured output and safety margin within the verified context. Do not activate 128K, change KV settings, start another model or silently truncate evidence. Adaptive chunk sizes, bounded retries, timeouts and cancellation must be tested. Track input/output token counts and timing when the backend exposes them; unknown metrics remain null.

Benchmarks of previous Extensa throughput are not guarantees of audit quality, latency or concurrent workload capacity. Qualify request success, JSON output, VRAM/RAM, contention, latency and shutdown behavior on representative authorized code.

---

#### **`ACCEPTANCE BEFORE LIVE INFERENCE`**

- Simulated lease contention and unknown state: all unsafe grants rejected.
- Training-start versus audit-start race: exactly one incompatible reservation succeeds.
- Expired lease, worker crash, lost reservation, API timeout and cancellation: no false release or hidden restart.
- No training run is required for initial tests; use synthetic ownership signals and controlled local mocks.
- Before any live integration, verify the actual service and training authorization path, preserve PIDs/configuration, run an explicitly authorized bounded inference qualification and prove no training or BLIND access.

---

KUZNETWORK KUSANAGI 2026
