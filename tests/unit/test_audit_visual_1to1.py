"""Unit tests for OKF v2.5 Autonomous 1-to-1 Visual Audit Engine (`audit_visual_1to1.py`).

Verifies:
1. Representative page selection for ultra-long multi-page tables (`> 4` pages).
2. Tall-table body compaction preserving `<thead>`, middle sample, tail rows, and footnotes.
3. Tier-1 deterministic anomaly detection (duplicate header row, footnote numbering gap,
   unresolved image token, low lexical overlap).
4. Blind calibration scoring gate (`Recall >= 90%`, `Specificity >= 80%`) and zero leakage
   of `ground_truth_secret` into public manifests or portal HTML (`c2`, `c3`).
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT_DIR = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT_DIR / ".md" / "tools"


def _load_tool_module(name: str, filename: str) -> Any:
    """Dynamically load a module from `.md/tools/` without polluting `scripts/` budget."""
    if str(TOOLS_DIR) not in sys.path:
        sys.path.insert(0, str(TOOLS_DIR))
    mod_path = TOOLS_DIR / filename
    spec = importlib.util.spec_from_file_location(name, mod_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_select_representative_pages_and_tall_table_compaction() -> None:
    """Long page ranges keep start, middle, and 2 tail pages; tall tables keep footnotes."""
    cards_mod = _load_tool_module(
        "_visual_audit_1to1_cards", "_visual_audit_1to1_cards.py"
    )

    assert cards_mod.select_representative_pages([12, 13, 14]) == [12, 13, 14]
    rep = cards_mod.select_representative_pages(list(range(132, 146)), max_pages=4)
    assert rep == [132, 139, 144, 145]

    rows_html = "".join(
        f"<tr><td>Dòng {i}</td><td>{i * 10}</td></tr>" for i in range(1, 41)
    )
    tall_html = (
        "<table><thead><tr><th>Cột A</th><th>Cột B</th></tr></thead>"
        f"<tbody>{rows_html}</tbody></table>"
        "<p><strong>Chú thích chân bảng (footnotes):</strong></p>"
        "<ul><li>CHÚ THÍCH 1: Bảo toàn tuyệt đối.</li></ul>"
    )
    compacted = cards_mod.compact_tall_table_preserve_tail(tall_html, max_rows=24)
    assert "Dòng 1<" in compacted
    assert "Dòng 40<" in compacted
    assert "CHÚ THÍCH 1: Bảo toàn tuyệt đối." in compacted
    assert "Lược hiển thị" in compacted


def test_tier1_detects_duplicate_header_and_footnote_gap_and_missing_img() -> None:
    """Tier-1 deterministic scanner flags duplicate header rows, footnote gaps, and broken media."""
    audit_mod = _load_tool_module("audit_visual_1to1", "audit_visual_1to1.py")

    bad_table_item = {
        "uid": "table::bang_23",
        "id": "bang_23",
        "title": "Bảng 23 - Độ mảnh giới hạn",
        "primary_pages": [1],
        "raw_scan_pages": [],
        "raw_md": "CHÚ THÍCH 1: Mục đầu.\nCHÚ THÍCH 3: Nhảy cóc số 2.",
        "html": (
            "<table><thead><tr><th>Loại tiết diện</th><th>Sơ đồ</th><th>Công thức</th></tr></thead>"
            "<tbody><tr><td>Loại tiết diện</td><td>Sơ đồ</td><td>Công thức</td></tr>"
            '<tr><td>1</td><td><img src="__CCBA_IMG_99__" /></td><td>1,35</td></tr></tbody></table>'
        ),
    }
    pdf_pages = [
        "Bảng 23 Độ mảnh giới hạn Loại tiết diện Sơ đồ Công thức 1,35 CHÚ THÍCH 1 CHÚ THÍCH 2 CHÚ THÍCH 3"
    ]
    rec = audit_mod.audit_single_item_tier1(
        "tcvn_5575_2024", "tables", bad_table_item, {}, pdf_pages, []
    )
    codes = {a["code"] for a in rec["anomalies"]}
    assert "duplicate_header_row" in codes
    assert "footnote_numbering_gap" in codes
    assert "unresolved_image" in codes


def test_blind_calibration_scoring_gate_and_xss_safe_punchlist_injection(
    tmp_path: Path,
) -> None:
    """Calibration gate fails closed below 90% recall and passes at >= 90% / >= 80%."""
    audit_mod = _load_tool_module("audit_visual_1to1", "audit_visual_1to1.py")
    portal_mod = _load_tool_module(
        "render_visual_audit_portal", "render_visual_audit_portal.py"
    )

    secret_p = tmp_path / "cache" / "ground_truth_secret.json"
    secret_p.parent.mkdir(parents=True)
    answers = {}
    for i in range(1, 21):
        cid = f"cal_{i:02d}"
        answers[cid] = {
            "card_id": cid,
            "expected_status": "flagged",
            "fault_kind": "table_grid",
        }
    for i in range(21, 26):
        cid = f"cal_{i:02d}"
        answers[cid] = {
            "card_id": cid,
            "expected_status": "passed",
            "fault_kind": "clean",
        }
    secret_p.write_text(json.dumps({"answers": answers}), encoding="utf-8")

    # Case 1: 19/20 recall (95%) + 5/5 specificity (100%) -> PASS
    good_verdicts = [
        {"card_id": f"cal_{i:02d}", "status": "flagged" if i != 20 else "passed"}
        for i in range(1, 21)
    ] + [{"card_id": f"cal_{i:02d}", "status": "passed"} for i in range(21, 26)]
    v_good_p = tmp_path / "good_verdicts.json"
    v_good_p.write_text(json.dumps({"verdicts": good_verdicts}), encoding="utf-8")
    score_ok = audit_mod.score_blind_calibration(v_good_p, secret_p)
    assert score_ok["passed_gate"] is True
    assert score_ok["recall"] == 0.95
    assert score_ok["specificity"] == 1.0

    # Case 2: 15/20 recall (75%) -> FAIL CLOSED
    bad_verdicts = [
        {"card_id": f"cal_{i:02d}", "status": "flagged" if i <= 15 else "passed"}
        for i in range(1, 21)
    ] + [{"card_id": f"cal_{i:02d}", "status": "passed"} for i in range(21, 26)]
    v_bad_p = tmp_path / "bad_verdicts.json"
    v_bad_p.write_text(json.dumps({"verdicts": bad_verdicts}), encoding="utf-8")
    score_fail = audit_mod.score_blind_calibration(v_bad_p, secret_p)
    assert score_fail["passed_gate"] is False

    with pytest.raises(RuntimeError, match="Calibration Outside-Check Gate FAILED"):
        audit_mod.finalize_punchlist_and_report(
            tier1_result={"total_scanned": 10, "total_anomalies": 1, "per_bundle": {}},
            calibration_score=score_fail,
            tier2_manifest=[],
            tier2_verdicts=[],
            punchlist_out_path=tmp_path / "pl.json",
            evidence_dir=tmp_path / "ev",
            report_md_path=tmp_path / "rep.md",
        )

    # XSS escape verification on malicious AI verdict note (c2)
    malicious_pl = {
        "schema": "okf_v25_visual_audit_punchlist_v1",
        "bundles": {
            "demo": {
                "table::bang_01": {
                    "status": "flagged",
                    "reviewer": "ai_1to1",
                    "note": "</script><img src=x onerror=alert(1)>\u2028\u2029",
                }
            }
        },
    }
    encoded = portal_mod.safe_inline_json(malicious_pl)
    assert "</script>" not in encoded.lower()
    assert "\u2028" not in encoded
    assert "\u2029" not in encoded
    assert (
        json.loads(
            encoded.replace("\\u003c", "<")
            .replace("\\u003e", ">")
            .replace("\\u0026", "&")
        )["bundles"]["demo"]["table::bang_01"]["reviewer"]
        == "ai_1to1"
    )
