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

## Complete 16-Rule Declarative Catalogue (`configs/suppression_rules.json`)

| Rule ID | Category | Rule Type | Description |
|---------|----------|-----------|-------------|
| `RULE-01` | `FORMATTING` | `whitespace_trim` | Ignore leading/trailing spaces |
| `RULE-02` | `FORMATTING` | `case_insensitive` | Ignore text casing diffs on code labels |
| `RULE-03` | `FORMATTING` | `null_empty_equiv` | Treat `NULL` and empty string as equivalent |
| `RULE-04` | `FORMATTING` | `numeric_trailing_zero` | Treat `100.00` and `100` as equal |
| `RULE-05` | `TOLERANCE` | `rounding_tolerance` | Sub-5-paisa rounding tolerance (`max_diff: 0.05`) |
| `RULE-06` | `FORMATTING` | `date_iso_format` | Normalize `YYYY/MM/DD` vs `YYYY-MM-DD` |
| `RULE-07` | `FORMATTING` | `leading_zero_id` | Normalize leading zeros on numeric IDs |
| `RULE-08` | `PURGE` | `approved_purge` | Exclude rows marked `PURGED_APPROVED` |
| `RULE-09` | `TIMING` | `cdc_timing_lag` | Exclude post-cutoff CDC timing deltas |
| `RULE-10` | `FORMATTING` | `header_order` | Compare columns by name, not position |
| `RULE-11` | `FORMATTING` | `currency_symbol_strip` | Normalize comma-separated monetary strings |
| `RULE-12` | `FORMATTING` | `boolean_normalization` | Normalize `Y/N` vs `True/False` flags |
| `RULE-13` | `FORMATTING` | `sentinel_na_equiv` | Treat `N/A` and blank as equivalent |
| `RULE-14` | `TIMING` | `timestamp_tz_offset` | Ignore sub-second precision on audit timestamps |
| `RULE-15` | `PURGE` | `closed_archive_skip` | Skip approved archived historical accounts |
| `RULE-16` | `FORMATTING` | `encoding_punct` | Normalize smart quotes & non-breaking spaces |

## Rule Precedence & Conflict Handling (`src/suppression_engine.py`)

Rules execute deterministically top-down and return the **first matched rule ID** for full auditability:
1. **Explicit Tag Rules First:** `RULE-08` (`PURGED_APPROVED`) → `RULE-09` (`CDC_LAG`) → `RULE-15` (`ARCHIVED`)
2. **Exact Text & Format Normalizers:** `RULE-01` → `RULE-02` → `RULE-03` → `RULE-13` → `RULE-06` → `RULE-12` → `RULE-07` → `RULE-16`
3. **Numeric Normalization & Tolerance Last:** `RULE-04` / `RULE-11` (exact `Decimal` equality) → `RULE-05` (`<= 0.05` rounding tolerance)
4. **Fail-Safe Default:** Any diff that is unmatched or ambiguous returns `None` and is **automatically routed to `genuine_defects`** (never silently dropped).

## Sample Suppressed vs Escalated Audit Trail

| Report | Row | Column | Source | Target | Tag | Verdict | Rule ID |
|--------|-----|--------|--------|--------|-----|---------|---------|
| `RPT_DISB` | `L1` | `branch` | `"BR01   "` | `"BR01"` | `NORMAL` | `SUPPRESSED` | `RULE-01` |
| `RPT_DISB` | `L2` | `amt` | `"1000.00"` | `"1,000"` | `NORMAL` | `SUPPRESSED` | `RULE-04` |
| `RPT_DISB` | `L3` | `amt` | `"500.00"` | `"500.02"` | `NORMAL` | `SUPPRESSED` | `RULE-05` |
| `RPT_CORP` | `L5` | `status` | `"ACTIVE"` | `"MISSING"` | `CDC_LAG` | `SUPPRESSED` | `RULE-09` |
| `RPT_CORP` | `L99` | `loan_id` | `"LN-999"` | `""` | `NORMAL` | **`ESCALATED`** | `None` |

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
