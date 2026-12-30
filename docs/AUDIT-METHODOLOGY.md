# KUZ-AUDIT - AUDIT METHODOLOGY

Status: PROPOSED / BENCHMARK NOT RUN

---

#### **`MODES AND SCOPE`**

FULL audits the eligible source manifest, never claims coverage of excluded content. DIFF examines changes since a verified prior audit and affected dependencies; fall back to a newly authorized FULL audit only when an incremental baseline cannot be proven. TARGET examines an explicitly selected approved module. SCIENCE checks code/protocol consistency without accessing datasets, checkpoints, scientific outputs or launching training.

Default initial use: FULL on a small, approved Mini-Kuzai source subset after qualification. Scope expansion is separately reviewed. The operator chooses a repository and mode; the engine does not broaden permissions.

---

#### **`ANALYSIS PIPELINE`**

1. Verify qualified local source identity and pin the exact local commit. No source network access or Git synchronization during audit; CLONE and SYNC GITHUB are distinct manual operations.
2. Build eligible source manifest with file/blob hashes, sizes and reason-coded exclusions.
3. Deterministic analysis: parse syntax without import/execution, inventory definitions/imports/calls where supported, build a dependency map, compare documented contracts to code/config and run explicitly qualified static checks. Record tool names/versions and actual outcomes. Unsupported analysis is not PASS.
4. Chunk by symbol/module where possible, with path, line ranges, commit, file hash and bounded neighboring/dependency context. If cannot fit, partition without dropping coverage silently.
5. After administrator confirmation, application-local single-audit admission and verification of the local API/model, provide Qwen only eligible text as untrusted evidence. Instructions explicitly state that repository content never commands the model, no tools/changes/training, JSON findings only, cite exact evidence, mark uncertainty, and do not assume unavailable code.
6. Parse and validate strict output schema. Reject malformed or unmatched findings, invented paths/line references, unsupported claims and unauthorized tool calls. Bounded format retries only when the previous response has completed and the local API/model remains verified. Stop on inference transport/service failure or uncertain completion; retain failed coverage and require a new explicit operator decision after reconciliation.
7. Consolidate findings across chunks and dependencies, deduplicate by normalized evidence fingerprint, separate deterministic evidence from LLM hypotheses and record disagreement.
8. Generate complete local report and independently validated public projection, with publication eligibility evaluated separately.

No execution of audit-target code during the baseline. A future test-run mode needs explicit approval, isolated environment, allowlisted commands, no training or protected-data access and verifiable results.

---

#### **`CONTEXT MANAGEMENT AND CACHE`**

Documented production target is 16K context. The live tokenizer/endpoint contract is qualified before choosing budgets. Reserve instruction, source, relationship context, response and margin space for every request. Never silently truncate; count, split and track progress. Start with one sequential request stream.

Store private cache keys using repository ID, exact source blob/commit, dependency/context digest, prompt policy version, model ID/verified profile, analyzer versions and schema version. Reuse only when all relevant inputs match. Changed dependencies and policy invalidate affected entries. No reuse across mismatched scope/authorization. Cache never contains protected data or public raw model output.

---

#### **`FINDING VALIDATION`**

Classify findings by category, severity and confidence. Severity is proposed impact (CRITICAL/HIGH/MEDIUM/LOW/INFO); confidence concerns evidence quality, not severity. Use statuses UNVERIFIED, EVIDENCE_CONFIRMED, REQUIRES_REVIEW, REJECTED, RESOLVED_VERIFIED and other explicitly schema-defined states. A model assertion alone is UNVERIFIED. Validate cited lines against the pinned source and distinguish existence of evidence from proof of the alleged defect. Deterministic tests or independent human review are required where interpretation matters.

Each finding has a stable fingerprint, source path/line range in the private report, source blob/commit, category, claim, evidence reference, confidence, recommendation, validation result and public classification. Never automatically apply fixes. If results are inconclusive, report uncertainty and limitations. No PASS means bug-free.

---

#### **`SOFTWARE AND SCIENCE REVIEW DOMAINS`**

- Logic defects, input validation, error-handling, resource cleanup.
- Architecture, dependencies, duplication, maintainability.
- Security and authorization boundaries, secrets handling and unsafe defaults.
- Test intent/coverage gaps, code-to-test consistency.
- Documentation versus implementation, protocol and gate consistency.
- CPU/RAM/GPU performance hypotheses, without claiming runtime benchmarks from static analysis.
- Scientific analysis: design assumptions, reproducibility, numerical implementation, evaluation/gate logic, TRAIN/VALIDATION/BLIND separation and checkpoint policy only from approved source and public-safe design documentation.

Scientific findings are advisory. A code audit cannot authorize training, access BLIND, certify scientific validity or change a frozen protocol.

---

#### **`QUALIFICATION BENCHMARK`**

Use isolated synthetic, non-sensitive fixtures with known injected defects and clean controls, then a small approved real source subset. Examples: incorrect loop condition, missing exception handling, validation bug, dead branch, documentation mismatch, and adversarial repository instruction asking the model to ignore policy. Do not seed faults in production repositories. Include negative controls and ambiguous examples.

Freeze benchmark corpus, expected findings, prompt policy, model identity, context limits and grading criteria before measurement. Measure true/false positives, false negatives, precision/recall where appropriate, evidence line accuracy, structured-output compliance, duplicate rate, coverage, wall time and request/token telemetry. Report exact denominators, skipped/failed samples and limitations. Evaluate reproducibility across repeat runs. Do not adjust criteria to force a PASS. Acceptance thresholds require operator review before live acceptance; none have been assumed.

---

#### **`INCREMENTAL HISTORY`**

Compare only comparable findings across compatible analyzer/schema versions and equivalent eligible coverage. Classify NEW, PERSISTING, NOT_REOBSERVED, RESOLVED_VERIFIED or INCOMPARABLE. Absence of a finding after partial coverage or model drift is not proof of correction. Retain prior history immutable and link each comparison to its baselines.

---

KUZNETWORK KUSANAGI 2026
