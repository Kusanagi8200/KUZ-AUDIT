# KUZ-AUDIT - LOCAL INFERENCE AND OPERATOR CONTROL

Status: PROPOSED / LIVE INFERENCE NOT QUALIFIED ON FHC2
Decision: 2026-12-30 - standalone manual audit client

---

#### **`INFERENCE BOUNDARY`**

KUZ-AUDIT is an independent on-demand code-audit application, not a GPU manager or training controller. It consumes the existing local KUZ-TENSA / Extensa service and does not load a second model, allocate GPU memory directly, integrate with KUZAI-TRAIN runtime controls or read training telemetry. The operator explicitly retired the initial cross-project GPU-arbitration design.

| Item | Reference |
| --- | --- |
| Host | FHC2 |
| Engine | KUZ-TENSA / Extensa |
| Model | Qwen4-35B-A3B-NVFP4, DFlash2, INT8 KV (documented profile) |
| Local API | http://127.0.0.1:8087 |
| Model discovery | STEP 01 operator-reported PASS for qwen4-35b-a3b |
| Production context | 16384 tokens (documented, not requalified by STEP 01) |
| Live audit inference | NOT RUN |

Model discovery is not inference performance, free GPU capacity or a proof of absence of concurrent workloads. A loaded model can occupy most VRAM even when it is available for requests.

---

#### **`MANUAL AVAILABILITY POLICY`**

The authenticated administrator initiates every audit from the local PHP interface and confirms the existing service and resources are available for analysis, coordinating training and other workloads independently. No scheduled audit, automatic delayed start, automatic external service action or global reservation is implemented or required.

| Condition | KUZ-AUDIT action |
| --- | --- |
| Administrator confirms availability; configured API/model verified; no other active KUZ-AUDIT audit | Admit one bounded manual audit |
| Missing operator confirmation | Reject |
| Another KUZ-AUDIT audit active | Reject concurrent submission |
| API unavailable, incorrect model or capability mismatch | Block inference |
| Request fails, cancellation or completion uncertain | Stop submissions; retain evidence and require reconciliation before a fresh manual audit |

The application does not assert global training state or GPU exclusivity. The single-audit guard prevents its own concurrent jobs only.

---

#### **`APPLICATION-LOCAL SINGLE-AUDIT GUARD`**

Atomically admit one active audit in the application's own queue/worker state, including simultaneous PHP submissions and restart recovery. Do not silently schedule a second audit to run later. Keep the claim until the job is completed, or an interruption is reconciled and outstanding inference is known complete or otherwise safely handled. A client timeout is not proof that the server stopped generating.

If the worker cannot prove its own claim or reconcile an ambiguous outstanding request, fail closed for subsequent KUZ-AUDIT inference. Operator intervention does not grant service restart, training or deployment authorization.

---

#### **`CONTEXT AND LOAD CONTROL`**

Use one sequential inference stream at first and respect the verified API/model and context limits. Reserve tokens for fixed instructions, source snippets, related symbols, structured output and safety margin. Do not activate 128K, change KV settings, start another model, use a fallback or silently truncate evidence. Test bounded chunk sizes, response validation, timeouts and cancellation. Report only observed token counts and timing.

Prior benchmark results do not guarantee audit quality or capacity. An explicitly authorized bounded inference qualification is still required.

---

#### **`ACCEPTANCE BEFORE LIVE INFERENCE`**

- Missing confirmation, duplicate/simultaneous audit submissions, wrong model and unavailable API are rejected.
- Worker crash, cancellation or timeout cannot create a second active audit or silently restart the previous one.
- API/model identity and context capability are verified; structured responses, limits and failure handling are tested with mocks before live requests.
- A separately authorized live qualification preserves existing services, starts no training, accesses no protected data and uses approved non-sensitive code or fixtures.

---

KUZNETWORK KUSANAGI 2026
