# KUZ-AUDIT - CENTRAL REPORT ARCHIVE

---

#### **`STATUS`**

No audit reports have been generated or published. This directory is reserved for public-safe, versioned report projections. Full private reports stay on FHC2.

---

#### **`ORGANIZATION`**

One directory per approved source repository, created only when the first authorized report is published:

```text
reports/<repository-id>/latest.json
reports/<repository-id>/latest.txt
reports/<repository-id>/history/<audit-id>/report.json
reports/<repository-id>/history/<audit-id>/report.txt
reports/<repository-id>/history/<audit-id>/report.md
reports/<repository-id>/history/<audit-id>/manifest.json
```

History is immutable. Source commit and publication commit are distinct. Latest pointers refer to verified eligible published reports. See [report contract](../docs/REPORT-CONTRACT.md) and [GOGIT workflow](../docs/GOGIT-WORKFLOW.md).

Only approved public-safe artifacts belong in this public repository. No raw model output, protected data, private code, secret material or full private reports.

---

KUZNETWORK KUSANAGI 2026
