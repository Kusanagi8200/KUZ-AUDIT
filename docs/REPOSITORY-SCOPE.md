# KUZ-AUDIT - REPOSITORY SCOPE

Status: FOUR-FILE PILOT SNAPSHOT ACQUIRED / NO FULL SOURCE CLONES

---

#### **`INITIAL INVENTORY`**

The 11 repository names in [the example inventory](../config/repositories.example.json) reflect the THE KUZ NETWORK public project navigation inspected on 2026-12-30. An account-wide repository enumeration is not the scope. New repositories require an explicit reviewed configuration change. KUZ-AUDIT itself is the publisher destination and is not included in the initial source inventory; a future self-audit must exclude generated reports and use its own authorized source policy.

Before the first clone, verify each actual remote identity, visibility, default branch, allowed Git transport, access method, available disk space and source scope. Resolve and pin the branch in a reviewed operational manifest. Private repositories are read-only and local-only by default for detailed findings; publishing even metadata must be explicitly permitted.

---

#### **`STEP 02A - REMOTE METADATA CHECKPOINT (2026-12-30)`**

The 11 inventory identities, canonical HTTPS remotes and default branch refs were verified through the authorized GitHub connection. This is a remote metadata qualification, not proof of FHC2 access, credentials, actual checkout size, source-content classification or permission to clone. The disabled example inventory is unchanged. For repositories requiring authenticated access, separately qualify a restricted read-only credential before enabling them; do not reuse publishing credentials. Do not publish private repository-specific metadata without authorization.

The first candidate pilot remains Mini-Kuzai. At the observed public source commit `a47bd4341fb30269848c3571822b2272b7cb7a6f`, regular tracked Python blobs were identified by Git tree metadata only:

| Candidate source path | Bytes |
| --- | ---: |
| `mini_kuzai/phase03_conversation.py` | 1760 |
| `mini_kuzai/phase03_segmentation.py` | 5419 |
| `mini_kuzai/phase03_v62_trainer.py` | 82708 |
| `mini_kuzai/tokenizer_v56.py` | 14775 |

These are candidate allowlist entries, not approved content or a completed source review. No source blob, scientific data, checkpoint or BLIND path was acquired by this metadata check. The initial pilot must retrieve only explicitly approved, commit-pinned code files through a narrow read-only acquisition path; the full clone remains blocked until protected-data exclusion can be independently established. Validate size, type, provenance and content sensitivity before model ingestion. Do not run/import the source code.

#### **`STEP 02B-R1 - PUBLIC REMOTE ACCESS CHECKPOINT (2026-12-30)`**

Operator-reported FHC2 result: 9/9 public repository main refs accessible via read-only Git remote queries; two authenticated repositories deferred. No clone, BLIND access or installation. This verifies public remote reachability only, not private credential scope or source-content safety. The initial storage preflight passed; the four candidate code blobs total 104662 bytes of observed Git metadata size, not actual clone size. No source was acquired.

---

#### **`STEP 02C - PILOT SOURCE POLICY APPROVED (2026-12-30)`**

The operator approved only the four exact candidate Python paths above at the verified Mini-Kuzai commit for the initial code-only pilot. Use exact commit-pinned, allowlisted regular-file retrieval, not a full clone or an unrestricted checkout. Verify Git blob SHA, size and local SHA-256, reject unexpected types, symlinks, LFS pointers, binary material, sensitive content and any path outside the approved manifest. Review candidate code for protected content before model ingestion; do not import or execute it. Additional code requires explicit scope expansion, and excluded dependencies must be identified as coverage limitations. Other repositories remain disabled until their own source policies are qualified.

The pilot allowlist is approved, not enabled for application runtime. Step 02 is closed for the initial pilot design. Subsequent 03C and 03D-R1 operator receipts attest retrieval of the four exact pinned Git blobs, SHA-256 integrity and basic static screening (3388 lines, 87 functions, 8 classes); no full clone or inference. These results do not certify content safety. Step 03E adds [the versioned pilot source module](../engine/pilot_source.py) and [synthetic tests](../tests/test_pilot_source.py); 03F qualified the module and its 15 offline tests on FHC2; content review before inference remains pending. All other repositories remain disabled pending qualification.

---

#### **`DEDICATED CLONES AND SYNCHRONIZATION`**

CLONE and SYNC GITHUB are separate, explicitly initiated web operations. Their only source storage root is `/var/lib/kuz-audit/repositories/` (restricted approved snapshots under `/var/lib/kuz-audit/snapshots/`). No scheduled synchronization. AUDIT CODE does not contact GitHub or refresh source automatically. It uses an already-qualified local revision and fails closed if unavailable. The four-file pilot remains restricted; a full clone is not yet authorized.

1. Resolve repository ID from the trusted inventory, never from a browser-supplied path or URL.
2. Use a dedicated checkout under the verified audit repository root; no production worktrees, external backup disks or scientific runtime data.
3. Clone only the approved remote with read-only credentials where necessary, no submodule recursion or automatic Git LFS payload download.
4. Before update, verify exact remote identity, expected branch, clean/staged/untracked state and no in-progress operation. Verify local path containment and ownership.
5. Fetch the intended branch; reject divergence, unexpected remote/branch, history rewind or local-only commits. Fast-forward only (equivalent to `git pull --ff-only` under the verified configuration).
6. During the explicit acquisition job, confirm HEAD equals the fetched expected remote commit and record observation time; if the verified remote ref advanced, bounded re-sync or stop. During an audit, verify only local state and pin the already acquired revision. Remote freshness is intentionally not asserted.
7. Record commit SHA, tree SHA, branch, remote identity and local manifest SHA-256. Audit that exact commit, not a live mutable checkout.

Do not force-pull, reset, clean, fetch arbitrary remotes, write audited refs remotely or recover a divergent clone automatically. Source remote credentials must be incapable of publishing. No audited repository receives reports or modifications.

---

#### **`FILE SCOPE POLICY`**

Start with deny-all. Before sending source to Qwen, qualify a per-repository file allowlist based on allowed paths and file types. A repository-wide clone is not permission for the auditor to read all content. Use Git tree/blob metadata to identify eligible tracked regular text files by commit, then validate real containment/type, size, sensitivity and scope before materializing them. Reject symlinks, submodules, binaries, generated artifacts, private configuration, credential files, caches, large data and any path that cannot be confidently classified. Do not follow links or import/execute source.

Mini-Kuzai is a particularly strict boundary:
- No BLIND dataset access, including examples, identifiers/content, derived artifacts or outputs.
- No raw datasets (TRAIN, VALIDATION or BLIND), model weights, checkpoints, optimizer state or training outputs in the audit.
- No traversal of scientific data directories or ingestion of reports with protected samples.
- Review code/documentation files only under explicit file-level authorization. Tests with embedded protected material are denied.
- Before any sync or clone, verify the remote does not itself contain restricted BLIND material that would be acquired. If it does or this cannot be established by approved metadata/provenance, do not clone; use a trusted exporter of a sanitized approved source subset instead.
- No scientific execution or V87 start. A code audit does not confer scientific authorization.

The same principles apply to any other sensitive repository. Content classification, secret detection and output validation are independent controls; an extension alone is insufficient. Report excluded counts and reason categories without exposing protected identities.

---

#### **`SCOPE ACCEPTANCE`**

A source policy change is a distinct reviewed transition. Audit coverage is measured only against the eligible manifest; exclusions, unsupported file types, skipped files and incomplete work are explicit. No claim of whole-repository coverage when the approved scope is limited.

Reference inventory: https://github.com/Kusanagi8200

---

KUZNETWORK KUSANAGI 2026
