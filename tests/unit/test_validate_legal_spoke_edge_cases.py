"""Adversarial edge-case unit tests for Seam 2: scripts/validate_legal_spoke.py."""

from __future__ import annotations

import importlib.util
import json
import sys
import unicodedata
from pathlib import Path
from typing import Any

import pytest

WORKTREE_ROOT = Path(__file__).resolve().parents[2]


def _load_validator_module() -> Any:
    script_path = WORKTREE_ROOT / "scripts" / "validate_legal_spoke.py"
    spec = importlib.util.spec_from_file_location("_seam2_validate_legal_spoke", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_gate_4_handles_nfd_uppercase_and_suffixed_articles_without_false_warning(
    tmp_path: Path,
) -> None:
    """Bug 2.1: Gate 4 must recognize NFD, uppercase ĐIỀU, and Điều 16a/16đ without int() error."""
    mod = _load_validator_module()
    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "thong_tu_test"
    bundle_dir.mkdir(parents=True)

    md_content = unicodedata.normalize(
        "NFD",
        "### Điều 1. Phạm vi\n"
        "### Điều 2a. Bổ sung\n"
        "### Điều 2đ. Chuyển tiếp\n"
        "#### ĐIỀU 3. Hiệu lực\n",
    )
    (bundle_dir / "thong_tu_test.md").write_text(md_content, encoding="utf-8")
    # 10 clauses (< 25) is valid for a small 3-article circular when dieu_nums is recognized (< 10)
    clauses = [{"id": f"c{i}"} for i in range(10)]
    (bundle_dir / "clauses.json").write_text(json.dumps(clauses), encoding="utf-8")

    validator = mod.LegalSpokeValidator(tmp_path)
    validator._check_vbpl_fake_data(bundle_dir)
    assert validator.errors == []
    assert validator.warnings == []


def test_subgate_5_3_unicode_nfd_status_and_canonical_keys(tmp_path: Path) -> None:
    """Bug 2.2a/b: NFD 'hết hiệu lực' must map to 'expired' and detect Split-Brain; NFD canonical keys match NFC."""
    mod = _load_validator_module()
    nfd_expired = unicodedata.normalize("NFD", "hết hiệu lực")
    nfd_pending = unicodedata.normalize("NFD", "chưa hiệu lực")
    assert mod.LegalSpokeValidator._normalize_lifecycle_bucket(nfd_expired) == "expired"
    assert (
        mod.LegalSpokeValidator._normalize_lifecycle_bucket(nfd_pending)
        == "pending_effective"
    )

    nfc_title = unicodedata.normalize("NFC", "Sửa đổi 1:2023 QCVN 06:2022/BXD")
    nfd_title = unicodedata.normalize("NFD", "Sửa đổi 1:2023 QCVN 06:2022/BXD")
    assert mod.LegalSpokeValidator._canonical_keys(
        nfc_title
    ) == mod.LegalSpokeValidator._canonical_keys(nfd_title)

    # Split-brain check with NFD 'hết hiệu lực' in bundle metadata.yaml
    (tmp_path / "legal_registry.yaml").write_text(
        """version: 0.3.0
laws:
  - id: nfd_split_doc
    title: NFD Split Doc
    document_number: 55/2026/NĐ-CP
    bundle_path: legal_docs/01_vbpl/nfd_split_doc
    status: active
""",
        encoding="utf-8",
    )
    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "nfd_split_doc"
    bundle_dir.mkdir(parents=True)
    (bundle_dir / "metadata.yaml").write_text(
        f"status: {nfd_expired}\n", encoding="utf-8"
    )
    validator = mod.LegalSpokeValidator(tmp_path)
    validator._validate_legal_validity_and_in_force()
    assert any("Split-Brain Status Error" in e for e in validator.errors)


def test_subgate_5_3_ignores_non_ascii_digits_and_non_iso_expiration_placeholder(
    tmp_path: Path,
) -> None:
    """Bug 2.2c/d: Non-ASCII digits in effective_date and non-ISO '---' expiration_date must not false-fail."""
    mod = _load_validator_module()
    (tmp_path / "legal_registry.yaml").write_text(
        """version: 0.3.0
laws:
  - id: date_edge_doc
    title: Date Edge Doc
    document_number: 56/2026/NĐ-CP
    bundle_path: legal_docs/01_vbpl/date_edge_doc
    status: active
    effective_date: "٢٠٢٠-٠١-٠١"
    expiration_date: "---"
""",
        encoding="utf-8",
    )
    validator = mod.LegalSpokeValidator(tmp_path)
    validator._validate_legal_validity_and_in_force()
    assert validator.errors == []


def test_gate_8_uncollapsed_list_detects_uppercase_suffixed_and_nfd_articles(
    tmp_path: Path,
) -> None:
    """Bug 2.3: Gate 8 must detect ĐIỀU 16., Điều 16a., Điều 16đ., and NFD Điều after list items."""
    mod = _load_validator_module()
    md_file = tmp_path / "doc.md"
    content = (
        "- Mục 1\n"
        "ĐIỀU 16. Quy định chung\n\n"
        "- Mục 2\n"
        "Điều 16a. Bổ sung\n\n"
        "- Mục 3\n"
        "Điều 16đ. Chuyển tiếp\n\n"
        "- Mục 4\n"
        + unicodedata.normalize("NFD", "Điều 17. Kết thúc\n")
    )
    md_file.write_text(content, encoding="utf-8")

    validator = mod.LegalSpokeValidator(tmp_path)
    validator._check_uncollapsed_list_items(md_file)
    assert len(validator.errors) == 4


def test_gate_10_lint_session_learnings_preserves_code_fence_headings(
    tmp_path: Path,
) -> None:
    """Bug 2.4: _lint_session_learnings must not renumber headings inside fenced code blocks."""
    mod = _load_validator_module()
    session_file = tmp_path / "session_learnings.md"
    original = (
        "# Session Learnings\n\n"
        "## 1. First Lesson\n\n"
        "```markdown\n"
        "## 99. Example Heading Inside Fence\n"
        "```\n\n"
        "## 2. Second Lesson\n"
    )
    session_file.write_text(original, encoding="utf-8")

    validator = mod.LegalSpokeValidator(tmp_path)
    validator._lint_session_learnings(session_file)
    updated = session_file.read_text(encoding="utf-8")
    assert "## 99. Example Heading Inside Fence" in updated
    assert "## 2. Second Lesson" in updated


def test_gate_11_standalone_fallback_normalizes_nfd_docx_preamble(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bug 2.5: Gate 11 standalone fallback must normalize NFD DOCX paragraphs before preamble/TOC checks."""
    docx_mod = pytest.importorskip("docx")
    mod = _load_validator_module()

    # Force standalone fallback path by blocking ccba_legal.provenance import
    monkeypatch.setitem(sys.modules, "ccba_legal", None)
    monkeypatch.setitem(sys.modules, "ccba_legal.provenance", None)

    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "nfd_doc"
    sources_dir = bundle_dir / "sources"
    sources_dir.mkdir(parents=True)

    doc = docx_mod.Document()
    doc.add_paragraph(
        unicodedata.normalize(
            "NFD", "Căn cứ Luật Xây dựng số 50/2014/QH13 ngày 18 tháng 6 năm 2014;"
        )
    )
    doc.add_paragraph(
        unicodedata.normalize(
            "NFD", "Điều 1. Phạm vi điều chỉnh và đối tượng áp dụng quy định này."
        )
    )
    doc.save(str(sources_dir / "nfd_doc.docx"))

    (bundle_dir / "nfd_doc.md").write_text(
        "### Điều 1. Phạm vi điều chỉnh và đối tượng áp dụng quy định này.\n",
        encoding="utf-8",
    )

    validator = mod.LegalSpokeValidator(tmp_path)
    validator.validate_docx_to_markdown_verbatim_parity()
    assert validator.errors == []


def test_gate_12_accepts_json_figure_card_without_missing_md_file_error(
    tmp_path: Path,
) -> None:
    """Bug 2.6: Gate 12 must not fail trying to read hinh_{slug}.md when fig_{slug}_*.json exists."""
    mod = _load_validator_module()
    bundle_dir = tmp_path / "legal_docs" / "02_qcvn" / "qcvn_json_card"
    images_dir = bundle_dir / "figures" / "images"
    cards_dir = bundle_dir / "figures" / "cards"
    images_dir.mkdir(parents=True)
    cards_dir.mkdir(parents=True)

    (images_dir / "hinh_1.png").write_bytes(b"\x89PNG\r\n\x1a\nfake")
    (cards_dir / "fig_1_chart.json").write_text(
        json.dumps({"id": "1", "title": "Hình 1", "image": "figures/images/hinh_1.png"}),
        encoding="utf-8",
    )
    (bundle_dir / "figures" / "figures_catalog.yaml").write_text(
        "figures:\n  - id: hinh_1\n    tag: '1'\n    image_relpath: figures/images/hinh_1.png\n",
        encoding="utf-8",
    )

    validator = mod.LegalSpokeValidator(tmp_path)
    validator.validate_multimodal_assets_and_cards_gate()
    assert validator.errors == []
    assert validator.warnings == []


def test_gate_14_nested_bundle_error_and_valid_left_brace_or_vert_katex(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bug 2.7: Gate 14 must detect modified nested bundle files AND accept \\left\\{ ... \\right. / \\left\\vert."""
    mod = _load_validator_module()
    bundle_dir = tmp_path / "legal_docs" / "02_qcvn" / "qcvn_katex"
    annex_dir = bundle_dir / "annexes"
    annex_dir.mkdir(parents=True)

    # Valid piecewise brace + \left\vert ... \right\vert in root file -> 0 errors/warnings
    (bundle_dir / "qcvn_katex.md").write_text(
        "$$\n\\left\\{\\begin{aligned} x &= 1 \\\\ y &= 2 \\end{aligned}\\right.\n$$\n"
        "$$\n\\left\\vert a - b \\right\\vert = c\n$$\n",
        encoding="utf-8",
    )
    # Invalid \tag inside aligned in nested annexes/ file -> MUST be an Error when bundle is modified
    (annex_dir / "phu_luc_a.md").write_text(
        "$$\n\\begin{aligned} a &= b \\tag{1} \\end{aligned}\n$$\n",
        encoding="utf-8",
    )

    validator = mod.LegalSpokeValidator(tmp_path)
    monkeypatch.setattr(validator, "_get_modified_bundle_names", lambda: {"qcvn_katex"})
    validator.validate_katex_syntax_integrity()

    # Must NOT have any false positive on qcvn_katex.md
    assert not any("qcvn_katex.md" in e for e in validator.errors + validator.warnings)
    # Must escalate nested annexes/phu_luc_a.md to hard Error (not Warning)
    assert any("phu_luc_a.md" in e and "\\tag" in e for e in validator.errors)
