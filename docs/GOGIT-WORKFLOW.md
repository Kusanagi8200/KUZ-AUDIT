# KUZ-AUDIT - CENTRAL GOGIT WORKFLOW

Status: DESIGN ONLY / AUTOMATIC PUBLICATION NOT IMPLEMENTED

---

#### **`PUBLICATION AUTHORITY`**

The only publication destination is https://github.com/Kusanagi8200/KUZ-AUDIT on the verified configured branch (initial target main). Audited source repositories are read-only remotes and must never receive audit commits, issues, comments, branches or pushes.

An explicit operator audit action may authorize automatic publication of that operation's validated public-safe projection only when the UI clearly signals that behavior and the repository policy permits it. AUDIT LOCAL never authorizes publication. GOGIT as a ChatGPT review command is read-only and does not authorize corrections, new publications, training or deployment. Publication logic is not active in this documentation baseline.

---

#### **`GIT TRANSACTION`**

Use a dedicated publisher checkout and isolated narrowly scoped write credential. Before any mutation, verify remote identity, configured branch, clean/staged state, no in-progress operation, remote synchronization, source report schema, public-safety validation, immutable ID and expected SHA-256 hashes.

1. Acquire exclusive publisher lock. Check authorization and policy version.
2. Fetch and verify the central repository branch/revision. Stop if divergent or dirty; fast-forward only where safe.
3. Preserve a timestamped verified backup of any replaced latest pointers and record prior commit/blob IDs. If backup or integrity fails, stop.
4. Stage only the exact allowlisted report files under reports/<repository-id>/ and intended latest pointers. Reject path traversal, symlinks, unexpected assets or file types. A history ID already published with identical hashes is an idempotent success only after remote verification; different content under same ID is a conflict.
5. Validate artifact hashes, required fields and public policy after staging; inspect staged path list, diff and `git diff --cached --check`. Do not stage private files. Stop on any failure.
6. Create one descriptive audit commit; push non-force to the verified destination. No push to a source remote; no branch overwrite.
7. Re-fetch/verify remote commit ancestry, expected paths, artifact hashes and latest pointer against published remote state. Latest pointers cannot regress due to retrying an older job.
8. Store publication receipt with destination, branch, report ID, source SHA (when public-approved), publication commit SHA, artifact manifest SHA-256, timestamps and verification status. Keep private details local.

Use a distinct publication commit from the source commit audited. A completed audit is not published until a verified remote receipt exists. A push conflict or interrupted transaction is reconciled by IDs and remote hashes before any retry; if uncertain, stop rather than force-push or overwrite a prior immutable report.

Do not reuse existing root-level GOGIT publishers blindly; qualify an isolated KUZ-AUDIT-specific allowlist and adapter consistent with the project conventions. No change to existing gogit-lite configuration or other projects during this design stage.

---

#### **`CHATGPT COUNTER-REVIEW`**

Operator commands (proposed convention):

```text
GOGIT AUDIT MINI-KUZAI
GOGIT AUDIT KUZAI-AGENTS
GOGIT AUDIT <repository-id>
```

ChatGPT reads only the central repository's latest pointer and referenced historical artifacts, validates repository identity and source commit, checks publication and audit statuses, reviews coverage/evidence limits and analyzes findings. Public projection may intentionally omit details; counter-review must distinguish what it can independently verify from withheld or unconfirmed findings. If needed, the operator can provide an authorized redacted local artifact.

The outcome is advisory: accepted findings, questions, potential false positives, prioritized recommendations and a proposed NEXT_ACTION. Source corrections use the existing independent repository workflow and require their own authorization. A new audit can then document verified regressions/corrections without modifying historic reports.

---

#### **`GOGIT RESULT CONVENTION`**

A future CLI must emit one bounded result block with the exact marker after two blank lines and before the returned fields (no raw prompts, secrets or private code):

```text


##### SECTION RESULTS FOR ASSISTANT ######
STEP_ID=<versioned audit/qualification gate>
STEP_STATUS=<PASS|FAIL|BLOCKED>
AUDIT_ID=<approved ID>
AUDIT_STATUS=<observed state>
PUBLICATION_STATUS=<observed state>
REMOTE_SYNC=<PASS|FAIL|UNKNOWN>
NEXT_ACTION=<bounded reason/action>
```

These are placeholders, not actual execution results. Additional source provenance and safety fields are permitted only under the corresponding release policy. Never report PASS for an incomplete or unverified operation.

---

KUZNETWORK KUSANAGI 2026
