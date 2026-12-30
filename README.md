#### **`KUZ-AUDIT`**

[![GITHUB](https://img.shields.io/badge/GITHUB-555555?style=flat-square&logo=github&logoColor=white)](https://github.com/Kusanagi8200/KUZ-AUDIT)&#8202;![KUZ-AUDIT](https://img.shields.io/badge/KUZ--AUDIT-FFFFFF?style=flat-square)&#8202;![PHP](https://img.shields.io/badge/PHP-555555?style=flat-square)&#8202;![PYTHON](https://img.shields.io/badge/PYTHON-555555?style=flat-square)&#8202;![SQLITE](https://img.shields.io/badge/SQLITE-555555?style=flat-square)&#8202;![EXTENSA](https://img.shields.io/badge/EXTENSA-555555?style=flat-square)&#8202;![QWEN4-35B-A3B](https://img.shields.io/badge/QWEN4--35B--A3B-555555?style=flat-square)&#8202;![GOGIT](https://img.shields.io/badge/GOGIT-555555?style=flat-square)&#8202;![STATUS](https://img.shields.io/badge/STATUS-PILOT%20SOURCE%20IMPLEMENTATION-FFFFFF?style=flat-square)

---

#### **`LOCAL AI CODE AUDIT AND VERSIONED TECHNICAL REVIEW PLATFORM`**

KUZ-AUDIT is a proposed self-hosted application for on-demand repository audits across THE KUZ NETWORK. It combines deterministic source analysis and local Qwen4 inference through KUZ-TENSA / Extensa, with an Apache / PHP interface, a bounded Python worker, local SQLite state and versioned public-safe reports.

It is a separate project. Audited repositories are never modified or used as publication destinations. **KUZ-AUDIT is the only audit-report publication repository.**

No third-party inference service or additional AI subscription is required by the design.


**BUILD LOCAL. KEEP CONTROL. OWN THE STACK.**

---

#### **`TABLE OF CONTENTS`**

Select a section to expand or collapse its contents. All sections are closed by default.

<details>
<summary><strong><code>PROJECT STATUS</code></strong></summary>

<br>

| Item | State |
| --- | --- |
| Design baseline | DOCUMENTED |
| GitHub repository | INITIALIZED |
| Software implementation | PILOT SOURCE MODULE / 15 FHC2 OFFLINE TESTS PASS; UI AND QUEUE IN PREPARATION |
| FHC2 installation | ISOLATED DIRECTORIES AND WORKER IDENTITY VERIFIED; CODE NOT DEPLOYED |
| FHC2 technical preflight (01) | PASS - operator-reported, 2026-12-30 |
| Repository/source qualification (02) | PASS FOR PILOT DESIGN - 11/11 GitHub refs, 9/9 public FHC2 accesses, four-file allowlist approved; manual pinned acquisition and static screening passed |
| Runtime activation | DISABLED |
| Live inference qualification | NOT RUN |
| Single-audit application guard | NOT IMPLEMENTED |
| Manual GOGIT-LITE development receipts | VERIFIED - KUZ-AUDIT-GOGIT-02 |
| Audit report publication automation | NOT IMPLEMENTED |
| Mini-Kuzai training | NOT AUTHORIZED BY THIS PROJECT |
| BLIND access | PROHIBITED |

This repository contains the design and first restricted pilot source module, not an installed application runtime. The FHC2 skeleton, worker identity, four-file acquisition and static screening have operator-reported receipts; no live inference, content certification or service deployment is claimed.


</details>

---

<details>
<summary><strong><code>ARCHITECTURE</code></strong></summary>

<br>

```text
FHC2 / Apache + PHP operator interface
    |
    +-- repository inventory / CLONE / SYNC GITHUB / AUDIT CODE / downloads
    |
    v
Local job queue (SQLite)
    |
    v
Restricted Python audit worker
    |-- isolated read-only Git source clones
    |-- commit-pinned eligible source manifest
    |-- static analysis / dependency inventory
    |-- single-audit guard and operator-authorized execution
    +-- local Extensa / Qwen4 inference
    |
    v
Evidence validation and report generation
    |-- detailed private reports (local only)
    +-- public-safe report projection
            |
            v
Restricted GOGIT publisher -> KUZ-AUDIT GitHub only
            |
            v
ChatGPT / GOGIT counter-review and operator decisions
```


</details>

---

<details>
<summary><strong><code>OPERATOR WORKFLOW</code></strong></summary>

<br>

1. Select an allowlisted repository in the local web application.
2. CLONE (first acquisition) or SYNC GITHUB (manual fast-forward update) writes only the dedicated local source area `/var/lib/kuz-audit/repositories/`. Verify remote identity, scope, branch and clean state. A restricted approved source snapshot replaces a full clone when acquisition policy requires it.
3. Select AUDIT CODE independently, confirm the existing Extensa service and resources are available. Audit the selected local revision without GitHub requests, fetch, pull or automatic synchronization. Reject missing or unqualified local sources; do not silently acquire them.
4. Pin the locally available commit, construct the eligible file manifest, and run bounded static checks. Multiple audits may reuse the same local revision.
5. Reject concurrent KUZ-AUDIT jobs and verify the configured local Extensa API and expected model identity before inference.
6. Run structured local inference, validate findings and produce the report.
7. Make reports downloadable locally; publish only the validated public-safe projection in this repository when publication is authorized.
8. Verify the GitHub receipt. ChatGPT can use the operator command `GOGIT AUDIT <repository>` to read the published result.

An unavailable or wrong model, conflicting KUZ-AUDIT job, inference error, failed mandatory check or unsafe public report stops the corresponding transition. The authenticated administrator is responsible for coordinating other GPU workloads; KUZ-AUDIT has no runtime dependency on KUZAI-TRAIN, training telemetry or a cross-project GPU reservation. No automated source correction, deployment or training is permitted.


</details>

---

<details>
<summary><strong><code>AUDIT SCOPE</code></strong></summary>

<br>

The initial inventory is derived from THE KUZ NETWORK project navigation. Scope is an explicit allowlist, not all repositories belonging to the account.

| Repository | Main review domain |
| --- | --- |
| [Mini-Kuzai](https://github.com/Kusanagi8200/Mini-Kuzai) | Scientific Python, protocols and tests |
| [KUZAI-AGENTS](https://github.com/Kusanagi8200/KUZAI-AGENTS) | Agent orchestration and security |
| [KUZAI-TRAIN](https://github.com/Kusanagi8200/KUZAI-TRAIN) | Training runtime integrity |
| [KUZ-TENSA](https://github.com/Kusanagi8200/KUZ-TENSA) | Local inference and performance |
| [KUZAI-CHAT](https://github.com/Kusanagi8200/KUZAI-CHAT) | PHP, API integration and security |
| [KUZAI-MONITOR](https://github.com/Kusanagi8200/KUZAI-MONITOR) | Runtime telemetry and observability |
| [KUZAI.ORG-VS2](https://github.com/Kusanagi8200/KUZAI.ORG-VS2) | Web application |
| [KUZ-DIN](https://github.com/Kusanagi8200/KUZ-DIN) | Controlled publication automation |
| [Mini-Kuzai_YOUTUBE](https://github.com/Kusanagi8200/Mini-Kuzai_YOUTUBE) | Media workflow |
| [KUZ-TERMUX-RESULTS](https://github.com/Kusanagi8200/KUZ-TERMUX-RESULTS) | Integration and reporting |
| [KUZCOIN](https://github.com/Kusanagi8200/KUZCOIN) | Application logic |

See [repository scope](docs/REPOSITORY-SCOPE.md) and the [disabled example inventory](config/repositories.example.json).


</details>

---

<details>
<summary><strong><code>TECHNICAL DOCUMENTATION</code></strong></summary>

<br>

| Document | Purpose |
| --- | --- |
| [Architecture](docs/ARCHITECTURE.md) | Components, interface, data flow, state and storage |
| [Security policy](docs/SECURITY-POLICY.md) | Isolation, permissions, source and public-output boundaries |
| [Inference and operator control](docs/INFERENCE-COEXISTENCE.md) | Manual availability decision, local API/model checks and single-audit guard |
| [Audit methodology](docs/AUDIT-METHODOLOGY.md) | Static checks, model context, evidence, benchmark |
| [GOGIT workflow](docs/GOGIT-WORKFLOW.md) | Central publication, Git transaction and counter-review |
| [Report contract](docs/REPORT-CONTRACT.md) | Report format, provenance, coverage and comparison |
| [Repository scope](docs/REPOSITORY-SCOPE.md) | Allowlist, source acquisition and exclusions |
| [Implementation roadmap](docs/IMPLEMENTATION-ROADMAP.md) | Ordered gates and acceptance criteria |
| [Report archive](reports/README.md) | Central audit history and latest pointers |


</details>

---

<details>
<summary><strong><code>OPERATING CONSTRAINTS</code></strong></summary>

<br>

- Manual on-demand inference only; no scheduled audit, at most one KUZ-AUDIT job at a time.
- The administrator confirms resource availability. KUZ-AUDIT does not inspect training metrics, allocate GPU memory or manage other projects. KUZAI-TRAIN is only an optional source-code audit target, not a runtime dependency.
- No changes to audited source repositories or production checkouts. CLONE and SYNC GITHUB are manual, separate acquisition jobs; AUDIT CODE uses only qualified local source, with no source network access.
- Detailed audit reports are private; only independently validated public projections can be published here.
- No arbitrary command execution by Qwen, no credentials in prompts, no raw protected data.
- No V87 launch, training, optimizer operation, checkpoint mutation or BLIND access.
- No engine or service restart, production deployment or automatic backend fallback.
- No installation on FHC2 until separately authorized and preflight-verified.


</details>


---

#### **`KUZNETWORK KUSANAGI 2026`**
