# KUZ-AUDIT

![STATUS](https://img.shields.io/badge/STATUS-DESIGN%20ONLY-white?style=flat-square&labelColor=000000&color=ffffff) ![LINUX](https://img.shields.io/badge/LINUX-FHC2-white?style=flat-square&labelColor=000000&color=ffffff) ![PHP](https://img.shields.io/badge/FRONTEND-PHP-white?style=flat-square&labelColor=000000&color=ffffff) ![PYTHON](https://img.shields.io/badge/ENGINE-PYTHON-white?style=flat-square&labelColor=000000&color=ffffff) ![LOCAL_AI](https://img.shields.io/badge/LOCAL%20AI-QWEN4-white?style=flat-square&labelColor=000000&color=ffffff)

**LOCAL AI CODE AUDIT AND VERSIONED TECHNICAL REVIEW PLATFORM**

THE KUZ NETWORK | BUILD LOCAL. KEEP CONTROL. OWN THE STACK.

---

#### **`PROJECT OVERVIEW`**

KUZ-AUDIT is a proposed self-hosted application for on-demand repository audits across THE KUZ NETWORK. It combines deterministic source analysis and local Qwen4 inference through KUZ-TENSA / Extensa, with an Apache / PHP interface, a bounded Python worker, local SQLite state and versioned public-safe reports.

It is a separate project. Audited repositories are never modified or used as publication destinations. **KUZ-AUDIT is the only audit-report publication repository.**

No third-party inference service or additional AI subscription is required by the design.

---

#### **`PROJECT STATUS`**

| Item | State |
| --- | --- |
| Design baseline | DOCUMENTED |
| GitHub repository | INITIALIZED |
| Software implementation | NOT STARTED |
| FHC2 installation | NOT STARTED |
| Runtime activation | DISABLED |
| Live inference qualification | NOT RUN |
| GPU coexistence qualification | NOT RUN |
| Report publication automation | NOT IMPLEMENTED |
| Mini-Kuzai training | NOT AUTHORIZED BY THIS PROJECT |
| BLIND access | PROHIBITED |

This repository contains the design, not an installed or validated runtime. Paths, services and interfaces described here are proposed unless explicitly identified as existing documented references.

---

#### **`ARCHITECTURE`**

```text
FHC2 / Apache + PHP operator interface
    |
    +-- repository inventory / SYNC ALL / AUDIT CODE / downloads
    |
    v
Local job queue (SQLite)
    |
    v
Restricted Python audit worker
    |-- isolated read-only Git source clones
    |-- commit-pinned eligible source manifest
    |-- static analysis / dependency inventory
    |-- shared GPU arbitration with KUZAI-TRAIN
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

---

#### **`OPERATOR WORKFLOW`**

1. Select an allowlisted repository in the local web application.
2. Select AUDIT CODE. A separate SYNC ALL action synchronizes sources without inference.
3. Check source identity, clean worktree, branch and remote synchronization; update dedicated clone using fast-forward only.
4. Pin the source commit, construct the eligible file manifest, and run bounded static checks.
5. Acquire the shared inference reservation and verify Extensa availability and that training is inactive.
6. Run structured local inference, validate findings and produce the report.
7. Make reports downloadable locally; publish only the validated public-safe projection in this repository when publication is authorized.
8. Verify the GitHub receipt. ChatGPT can use the operator command `GOGIT AUDIT <repository>` to read the published result.

An unavailable engine, training in progress, uncertain state, failed mandatory check or unsafe public report must stop the corresponding transition. No automated source correction, deployment or training is permitted.

---

#### **`AUDIT SCOPE`**

The initial inventory is derived from the THE KUZ NETWORK project navigation. Scope is an explicit allowlist, not all repositories belonging to the account.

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

---

#### **`TECHNICAL DOCUMENTATION`**

| Document | Purpose |
| --- | --- |
| [Architecture](docs/ARCHITECTURE.md) | Components, interface, data flow, state and storage |
| [Security policy](docs/SECURITY-POLICY.md) | Isolation, permissions, source and public-output boundaries |
| [Inference and GPU arbitration](docs/INFERENCE-COEXISTENCE.md) | Shared reservation and fail-closed coexistence |
| [Audit methodology](docs/AUDIT-METHODOLOGY.md) | Static checks, model context, evidence, benchmark |
| [GOGIT workflow](docs/GOGIT-WORKFLOW.md) | Central publication, Git transaction and counter-review |
| [Report contract](docs/REPORT-CONTRACT.md) | Report format, provenance, coverage and comparison |
| [Repository scope](docs/REPOSITORY-SCOPE.md) | Allowlist, source acquisition and exclusions |
| [Implementation roadmap](docs/IMPLEMENTATION-ROADMAP.md) | Ordered gates and acceptance criteria |
| [Report archive](reports/README.md) | Central audit history and latest pointers |

---

#### **`OPERATING CONSTRAINTS`**

- Manual on-demand inference only; no scheduled audit.
- No changes to audited source repositories or production checkouts.
- Detailed audit reports are private; only independently validated public projections can be published here.
- No arbitrary command execution by Qwen, no credentials in prompts, no raw protected data.
- No V87 launch, training, optimizer operation, checkpoint mutation or BLIND access.
- No engine or service restart, production deployment or automatic backend fallback.
- No installation on FHC2 until separately authorized and preflight-verified.

---

#### **`THE KUZ NETWORK`**

https://kuzai.org

https://github.com/Kusanagi8200

---

KUZNETWORK KUSANAGI 2026
