"""Tests for 16-Rule Daily Report Suppression Engine."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.suppression_engine import CellDiff, detect_flip_flopping_reports, triage_diffs

RULES = json.loads((ROOT / "configs" / "suppression_rules.json").read_text(encoding="utf-8"))


def test_separates_approved_noise_from_genuine_defect():
    assert len(RULES["rules"]) == 16
    diffs = [
        CellDiff("RPT_DISB", "L1", "branch", "BR01   ", "BR01"),
        CellDiff("RPT_DISB", "L2", "amt", "1000.00", "1,000"),
        CellDiff("RPT_DISB", "L3", "amt", "500.00", "500.02"),
        CellDiff("RPT_COLL", "L4", "dt", "2026/12/01", "2026-12-01"),
        CellDiff("RPT_CORP", "L5", "status", "ACTIVE", "MISSING", change_tag="CDC_LAG"),
        CellDiff("RPT_CORP", "L6", "status", "CLOSED", "", change_tag="PURGED_APPROVED"),
        # Genuine defect: terminated loan missing with normal tag
        CellDiff("RPT_CORP", "L99", "loan_id", "LN-999", "", change_tag="NORMAL"),
    ]
    res = triage_diffs(diffs, RULES)
    assert len(res.suppressed) == 6
    assert len(res.genuine_defects) == 1
    assert res.genuine_defects[0].row_key == "L99"


def test_detects_flip_flopping_reports():
    history = {
        "RPT_STABLE": ["PASS", "PASS", "PASS", "PASS"],
        "RPT_FLAKY": ["PASS", "FAIL", "PASS", "FAIL"],
    }
    assert detect_flip_flopping_reports(history) == ["RPT_FLAKY"]
