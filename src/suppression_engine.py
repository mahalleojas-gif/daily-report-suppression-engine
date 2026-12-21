"""16-Rule Declarative Suppression & Daily Financial Report Reconciliation Engine."""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any


@dataclass
class CellDiff:
    report_name: str
    row_key: str
    column: str
    src_val: Any
    tgt_val: Any
    change_tag: str = "NORMAL"  # NORMAL | PURGED_APPROVED | CDC_LAG | ARCHIVED


@dataclass
class TriageResult:
    suppressed: list[tuple[CellDiff, str]] = field(default_factory=list)
    genuine_defects: list[CellDiff] = field(default_factory=list)


def _norm_num(val: Any) -> Decimal | None:
    try:
        s = str(val).replace(",", "").strip()
        return Decimal(s)
    except Exception:
        return None


def match_suppression_rule(diff: CellDiff, active_rule_ids: set[str], rounding_tol: Decimal = Decimal("0.05")) -> str | None:
    s = "" if diff.src_val is None else str(diff.src_val)
    t = "" if diff.tgt_val is None else str(diff.tgt_val)

    if "RULE-08" in active_rule_ids and diff.change_tag == "PURGED_APPROVED":
        return "RULE-08"
    if "RULE-09" in active_rule_ids and diff.change_tag == "CDC_LAG":
        return "RULE-09"
    if "RULE-15" in active_rule_ids and diff.change_tag == "ARCHIVED":
        return "RULE-15"
    if "RULE-01" in active_rule_ids and s.strip() == t.strip():
        return "RULE-01"
    if "RULE-02" in active_rule_ids and s.strip().lower() == t.strip().lower():
        return "RULE-02"
    if "RULE-03" in active_rule_ids and {s.strip(), t.strip()} <= {"", "NULL", "None"}:
        return "RULE-03"
    if "RULE-13" in active_rule_ids and {s.strip().upper(), t.strip().upper()} <= {"", "N/A", "NA"}:
        return "RULE-13"
    if "RULE-06" in active_rule_ids and s.replace("/", "-").strip() == t.replace("/", "-").strip():
        return "RULE-06"
    if "RULE-12" in active_rule_ids and {s.strip().upper(), t.strip().upper()} in ({"Y", "TRUE"}, {"N", "FALSE"}):
        return "RULE-12"
    if "RULE-07" in active_rule_ids and s.strip().isdigit() and t.strip().isdigit() and s.strip().lstrip("0") == t.strip().lstrip("0"):
        return "RULE-07"
    if "RULE-16" in active_rule_ids and s.replace("\u00a0", " ").strip() == t.replace("\u00a0", " ").strip():
        return "RULE-16"

    sn, tn = _norm_num(s), _norm_num(t)
    if sn is not None and tn is not None:
        if ("RULE-04" in active_rule_ids or "RULE-11" in active_rule_ids) and sn == tn:
            return "RULE-04"
        if "RULE-05" in active_rule_ids and abs(sn - tn) <= rounding_tol:
            return "RULE-05"

    return None


def triage_diffs(diffs: list[CellDiff], rules_config: dict[str, Any]) -> TriageResult:
    active_ids = {r["id"] for r in rules_config["rules"]}
    tol = Decimal("0.05")
    for r in rules_config["rules"]:
        if r["id"] == "RULE-05":
            tol = Decimal(str(r["max_diff"]))

    out = TriageResult()
    for d in diffs:
        matched = match_suppression_rule(d, active_ids, rounding_tol=tol)
        if matched:
            out.suppressed.append((d, matched))
        else:
            out.genuine_defects.append(d)
    return out


def detect_flip_flopping_reports(history: dict[str, list[str]]) -> list[str]:
    """Identify reports alternating between PASS and FAIL >= 2 times across recent days."""
    flaky: list[str] = []
    for report, statuses in history.items():
        transitions = sum(1 for i in range(1, len(statuses)) if statuses[i] != statuses[i - 1])
        if transitions >= 2:
            flaky.append(report)
    return sorted(flaky)
