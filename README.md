# Daily Financial Report Reconciliation & 16-Rule Suppression Engine

**Pillar 3 — Financial Reporting Validation** | Cell-level comparison engine with a declarative **16-rule suppression framework** that separates approved differences (formatting, scheduled purges, CDC timing delays, rounding) from genuine defects across `70+` daily financial reports.

> **Confidentiality Notice:** All report names, rule thresholds, schemas, and sample cell diffs are **100% synthetic mock data**. Zero proprietary employer or vendor data is included.

## Architecture Flow

```mermaid
flowchart LR
    A["70+ Daily Reports<br/>(Source vs Data Lake)"] --> B["Cell-Level<br/>Diff Generator"]
    B --> C["16-Rule Declarative<br/>Suppression Engine"]
    C --> D["Approved Noise<br/>(Auto-Suppressed)"]
    C --> E["Genuine Defects<br/>(Escalated)"]
    E --> F["Flip-Flop Tracker &amp;<br/>Email HTML Summary"]
```

## Quickstart

```bash
pip install -r requirements.txt
pytest -v
```

---
*Built by **Ojas Mahalle** — Senior Data QA & ETL Automation Engineer*
