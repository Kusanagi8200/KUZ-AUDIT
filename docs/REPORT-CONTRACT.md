# KUZ-AUDIT - REPORT CONTRACT

Status: PROPOSED SCHEMA 0.1 / NO AUDIT RESULTS

---

#### **`LOCAL ARTIFACTS`**

A run creates immutable TXT, Markdown and JSON equivalents. Detailed local reports may contain eligible path/line evidence, findings, recommendations, limitations and diagnostic metadata; keep them access-controlled. An incomplete/blocked run records the actual state and coverage, not fabricated successful results.

Every job uses a unique UTC audit ID, with a source-commit prefix and collision-resistant job suffix, e.g. <UTC>-<source-short-sha>-<job-id>. An ID is bound to the exact source SHA and analysis policy, not the later publication commit.

---

#### **`PROVENANCE AND COVERAGE`**

Required structured fields:
- schema_version, audit_id, timestamps in UTC, repository ID, source branch, full source SHA, source tree, manifest SHA-256, synchronization status and observed remote ref time.
- mode, audit policy version, actual model identity/profile or null, API qualification status, prompt/analyzer/schema versions, tool statuses.
- status (COMPLETE, INCOMPLETE, BLOCKED, FAILED, CANCELLED), stages and bounded reason codes; separate PUBLICATION_STATUS and qualification status.
- files inventoried, eligible, analyzed, excluded, skipped/failed, chunks planned/completed, actual coverage denominator and limitations.
- counts per severity, validation category and public classification; explicit unknown/null when not measurable.
- findings with immutable IDs and normalized fingerprints; validation status and evidence provenance; comparison ID and compatibility status when applicable.
- inference/CPU/runtime metrics where observed, including wall time and backend token metrics when provided. No guessed metrics.
- operator availability confirmation, configured local API/model verification and application-local single-audit admission status (when verified). These do not attest global GPU availability or other projects' training state.
- defense flags from actual proof: SOURCE_REMOTE_WRITE=0, TRAINING_STARTED_BY_KUZ_AUDIT=0, BLIND_ACCESS=0, ENGINE_RESTARTED_BY_KUZ_AUDIT=0 only if verified for the audit's own actions; otherwise report unknown and block qualification as appropriate. Do not imply global training or service state from these flags.

For every analyzed eligible file, record successful/partial/failed state. Define denominators; eligible=analyzed+not fully analyzed (including failed/unfinished), with categories disjoint and reconciled. A low finding count does not establish quality. For public reporting, omit unapproved names/paths/counts rather than guessing.

---

#### **`HUMAN READABLE FORMAT`**

```text
THE KUZ NETWORK / KUZ-AUDIT
REPOSITORY: <approved repository ID>
SOURCE_BRANCH: <branch>
SOURCE_COMMIT: <full SHA>
AUDIT_ID: <UTC identifier>
AUDIT_STATUS: <actual state>
PUBLICATION_STATUS: <actual state>
MODEL: <verified identity or UNKNOWN>

01. EXECUTIVE SUMMARY
02. SCOPE AND SOURCE PROVENANCE
03. COVERAGE AND EXCLUSIONS
04. DETERMINISTIC CHECKS
05. AI REVIEW / VALIDATED FINDINGS
06. RECOMMENDATIONS
07. COMPARISON TO PREVIOUS AUDIT
08. LIMITATIONS AND FAILED CHECKS
09. SAFETY AND PUBLICATION STATE
```

These are fields and section names, not an actual runtime result.

---

#### **`PUBLIC PROJECTION`**

The public GitHub artifact is separately generated from the private report and validated against a versioned per-repository publication policy. At minimum, use approved identity/provenance, state and safe coverage/aggregate metrics, with permitted non-sensitive findings and recommendations only when explicitly safe. No default source excerpt, raw private evidence, private code, sensitive security exploitation details, credential, filesystem secret, protected dataset sample or raw prompt/response. Private repositories default to withholding source-derived public content and metadata until approved. Flag or quarantine any uncertain text; no unsafe placeholder revealing content.

Public and private artifacts have distinct SHA-256 digests. The public manifest contains the published artifact hashes and approved provenance only; private artifact hashes/identities are omitted unless policy permits. Never present a redacted report as the complete unredacted report.

---

#### **`CENTRAL STORAGE AND RECEIPTS`**

Proposed repository structure:

```text
reports/<repository-id>/
    latest.json                   # pointer: audit ID, approved source SHA, path, status
    latest.txt                    # sanitized summary/pointer
    history/<audit-id>/
        report.json
        report.txt
        report.md
        manifest.json            # public artifact hashes + approved provenance
```

The previous history directory is immutable. Latest pointers are mutable on a verified successful publication under a frozen rule (only promote eligible completed audits; retain failed attempts locally or in a separately authorized public status artifact). A publication commit contains the public report and updated pointers; do not try to include its own Git SHA inside that commit. Verify the remote commit afterward, record the receipt privately and resolve remote publication commit through Git history when reading GOGIT. Any optional remote receipt must be a separate follow-up artifact to avoid circular provenance.

Artifact filenames and identifiers must be validated; downloads are mapped by job/artifact ID rather than filesystem location.

---

KUZNETWORK KUSANAGI 2026
