# Daily Financial Report Reconciliation & 16-Rule Suppression Engine

[![CI - Daily Report Suppression Engine](https://github.com/mahalleojas-gif/daily-report-suppression-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/mahalleojas-gif/daily-report-suppression-engine/actions/workflows/ci.yml)
![Synthetic Data](https://img.shields.io/badge/data-100%25%20synthetic-0d9488)
![Python](https://img.shields.io/badge/python-3.11%2B-3b6cf0)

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

## Test Scenario Matrix (`tests/test_suppression.py`)

| # | Test Scenario | Validation Coverage | Expected Outcome |
|---|---------------|---------------------|------------------|
| **1** | `test_separates_approved_noise_from_genuine_defect` | Runs all **16 declarative rules** across trailing whitespace, comma/decimal formatting, rounding tolerance, date format normalization, `CDC_LAG`, `PURGED_APPROVED`, and a `NORMAL`-tagged missing loan row | `6` approved diffs auto-suppressed; `1` genuine missing loan (`L99`) escalated |
| **2** | `test_detects_flip_flopping_reports` | Evaluates multi-day run histories (`PASS/PASS/PASS/PASS` vs `PASS/FAIL/PASS/FAIL`) | Flags only oscillating `RPT_FLAKY` report for root-cause review |

## Quickstart

```bash
pip install -r requirements.txt
pytest -v
```

---
*Built by **Ojas Mahalle** — Data QA & ETL Automation Engineer*
