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


def test_gate_1_null_source_assets_does_not_crash(tmp_path: Path) -> None:
    """Seam 2 adversarial: source_assets: null with missing source_file must not raise AttributeError."""
    mod = _load_validator_module()
    (tmp_path / "legal_registry.yaml").write_text(
        """version: 0.3.0
spoke_name: ccba-legal-knowledge
registry_summary:
  total_documents: 1
laws:
  - id: doc_null_sa
    bundle_path: legal_docs/01_vbpl/doc_null_sa
    source_file: missing.docx
    source_assets: null
""",
        encoding="utf-8",
    )
    validator = mod.LegalSpokeValidator(tmp_path)
    validator.validate_registry()
    assert any("missing.docx" in w for w in validator.warnings)


def test_gate_4_null_relations_nfd_amending_and_colon_or_outside_dot_headings(
    tmp_path: Path,
) -> None:
    """Seam 2 adversarial: relations: null + NFD 'Sửa đổi' title and Điều 16a: / **Điều 16**. headings."""
    mod = _load_validator_module()
    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "thong_tu_amend"
    bundle_dir.mkdir(parents=True)

    nfd_title = unicodedata.normalize("NFD", "Thông tư sửa đổi, bổ sung một số điều")
    (bundle_dir / "metadata.yaml").write_text(
        f"title: '{nfd_title}'\nrelations: null\n", encoding="utf-8"
    )
    (bundle_dir / "thong_tu_amend.md").write_text(
        "### Điều 1. Phạm vi\n### Điều 16. Bổ sung\n",
        encoding="utf-8",
    )
    (bundle_dir / "clauses.json").write_text(
        json.dumps([{"id": f"c{i}"} for i in range(30)]), encoding="utf-8"
    )

    validator = mod.LegalSpokeValidator(tmp_path)
    validator._check_vbpl_fake_data(bundle_dir)
    # Amending law must NOT report gap warning between Điều 1 and Điều 16!
    assert validator.warnings == []

    # Also verify non-amending bundle recognizes **Điều 2**., Điều 3a:, and ***Điều 5.*** (no false gap 1->6)
    bundle2 = tmp_path / "legal_docs" / "01_vbpl" / "thong_tu_seq"
    bundle2.mkdir(parents=True)
    (bundle2 / "thong_tu_seq.md").write_text(
        "### Điều 1. A\n### **Điều 2**. B\n### Điều 3a: C\n### ***Điều 5.*** D\n### Điều 6. E\n",
        encoding="utf-8",
    )
    (bundle2 / "clauses.json").write_text(
        json.dumps([{"id": f"c{i}"} for i in range(30)]), encoding="utf-8"
    )
    v2 = mod.LegalSpokeValidator(tmp_path)
    v2._check_vbpl_fake_data(bundle2)
    assert v2.warnings == []


def test_gates_6_8_9_13_detect_nfd_vietnamese_violations(tmp_path: Path) -> None:
    """Seam 2 adversarial: NFD Vietnamese text must NOT bypass Gates 6, 8, 9, and 13."""
    mod = _load_validator_module()
    validator = mod.LegalSpokeValidator(tmp_path)

    # Gate 6: NFD annex leakage, header noise, footer noise
    validator._check_annex_leakage(
        unicodedata.normalize("NFD", "### Phụ lục A — Danh mục"), "qcvn_x", "qcvn_x.md"
    )
    validator._check_header_noise(
        [unicodedata.normalize("NFD", "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM")],
        "doc_x",
        "doc_x.md",
    )
    validator._check_footer_noise(
        [unicodedata.normalize("NFD", "Nơi nhận: Như Điều 5")],
        "doc_x",
        "doc_x.md",
    )
    assert any("Annex Leakage Error" in e for e in validator.errors)
    assert any("Unstripped administrative header" in e for e in validator.errors)
    assert any("Unstripped administrative footer" in e for e in validator.errors)

    # Gate 8: NFD form template mention
    doc_dir = tmp_path / "legal_docs" / "01_vbpl" / "form_nfd"
    doc_dir.mkdir(parents=True)
    v8 = mod.LegalSpokeValidator(tmp_path)
    v8._check_form_templates(
        doc_dir,
        unicodedata.normalize("NFD", "Mẫu số 01 ban hành kèm theo Nghị định này"),
        doc_dir / "templates",
    )
    assert any("Template Integrity Error" in e for e in v8.errors)

    # Gate 9: NFD squashed CHÚ THÍCH and missing CHÚ THÍCH 1 before CHÚ THÍCH 2
    g9_dir = tmp_path / "legal_docs" / "02_qcvn" / "qcvn_g9"
    g9_dir.mkdir(parents=True)
    (g9_dir / "qcvn_g9.md").write_text(
        unicodedata.normalize(
            "NFD",
            "Nội dung<br>CHÚ THÍCH: Ghi chú gộp.\n\n## Mục 1\nCHÚ THÍCH: A\nCHÚ THÍCH 2: B\n",
        ),
        encoding="utf-8",
    )
    v9 = mod.LegalSpokeValidator(tmp_path)
    v9.validate_visual_parity()
    assert any("Squashed note" in e for e in v9.errors)
    assert any("Missing 'CHÚ THÍCH 1'" in e for e in v9.errors)

    # Gate 13: NFD footnote leaked in CSV row
    csv_dir = tmp_path / "legal_docs" / "02_qcvn" / "qcvn_g13" / "tables" / "csv"
    csv_dir.mkdir(parents=True)
    (csv_dir / "t1.csv").write_text(
        unicodedata.normalize("NFD", "ColA,ColB\n1,2\nCHÚ THÍCH: bị rò rỉ,\n"),
        encoding="utf-8",
    )
    v13 = mod.LegalSpokeValidator(tmp_path)
    v13.validate_table_knowledge_and_matrix_regularity()
    assert any("Footnote Leaked Row Telemetry" in w for w in v13.warnings)


def test_gate_10_non_ascii_hub_adr_filename_and_nested_fence_session_learnings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Seam 2 adversarial: Non-ASCII digit Hub ADR filename must not crash int(); mixed fences must not break."""
    mod = _load_validator_module()
    adr_dir = tmp_path / "docs" / "adr"
    adr_dir.mkdir(parents=True)
    hub_adr = tmp_path / "fake_hub" / "docs" / "adr"
    hub_adr.mkdir(parents=True)
    (hub_adr / "²-superscript.md").write_text("# Non-ASCII prefix\n", encoding="utf-8")
    monkeypatch.setenv("CCBA_HUB_PATH", str(tmp_path / "fake_hub"))

    # 1. validate_adr_parity_and_sync must not crash with ValueError on '²-superscript.md'
    v10 = mod.LegalSpokeValidator(tmp_path)
    monkeypatch.setattr(v10, "_sync_adr_artifacts", lambda *_a, **_kw: None)
    monkeypatch.setattr(v10, "_sync_expansion_roadmap", lambda: None)
    v10.validate_adr_parity_and_sync()

    # 2. _lint_session_learnings: ~~~ inside ``` fence must NOT close the ``` fence; $$ in ~~~ fence must not fail
    session_file = tmp_path / "session_learnings.md"
    session_file.write_text(
        "# Session Learnings\n\n"
        "## 1. First\n\n"
        "```markdown\n"
        "~~~\n"
        "## 99. Must Not Be Renumbered\n"
        "```\n\n"
        "~~~latex\n"
        "$$\n"
        "~~~\n\n"
        "## 2. Second\n",
        encoding="utf-8",
    )
    v10b = mod.LegalSpokeValidator(tmp_path)
    v10b._lint_session_learnings(session_file)
    updated = session_file.read_text(encoding="utf-8")
    assert "## 99. Must Not Be Renumbered" in updated
    assert "## 2. Second" in updated
    assert v10b.errors == []


def test_gate_12_null_figures_and_inner_hinh_substring_card_slug(tmp_path: Path) -> None:
    """Seam 2 adversarial: figures: null must not error; hinh_mo_hinh_1.md must use removeprefix, not replace."""
    mod = _load_validator_module()
    bundle_null = tmp_path / "legal_docs" / "02_qcvn" / "qcvn_null_figs"
    (bundle_null / "figures").mkdir(parents=True)
    (bundle_null / "figures" / "figures_catalog.yaml").write_text(
        "figures: null\n", encoding="utf-8"
    )

    bundle_slug = tmp_path / "legal_docs" / "02_qcvn" / "qcvn_mo_hinh"
    (bundle_slug / "figures" / "images").mkdir(parents=True)
    (bundle_slug / "figures" / "cards").mkdir(parents=True)
    (bundle_slug / "figures" / "images" / "mo_hinh_1.png").write_bytes(b"\x89PNG\r\n")
    (bundle_slug / "figures" / "cards" / "hinh_mo_hinh_1.md").write_text(
        "# Hình mo_hinh_1\n", encoding="utf-8"
    )
    (bundle_slug / "figures" / "figures_catalog.yaml").write_text(
        "figures:\n  - id: hinh_mo_hinh_1\n    tag: mo_hinh_1\n    image_relpath: figures/images/mo_hinh_1.png\n",
        encoding="utf-8",
    )

    validator = mod.LegalSpokeValidator(tmp_path)
    validator.validate_multimodal_assets_and_cards_gate()
    assert validator.errors == []
    assert validator.warnings == []


def test_gate_14_and_15_katex_intervals_linebreak_braces_quoted_git_and_non_ascii_extracted_at(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Seam 2 adversarial: \\left[0,1\\right[, \\\\{b}, ~~~ fence, quoted git status, and non-ASCII extracted_at."""
    mod = _load_validator_module()
    # Put repo under a parent directory named 'sources' to verify relative_to(legal_docs_dir) check!
    repo_root = tmp_path / "sources" / "repo"
    bundle_dir = repo_root / "legal_docs" / "02_qcvn" / "qcvn_math"
    bundle_dir.mkdir(parents=True)

    (bundle_dir / "qcvn_math.md").write_text(
        "$$\n"
        "x \\in \\left[ 0, 1 \\right[\n"
        "$$\n"
        "$$\n"
        "\\begin{aligned}\n"
        "a &= 1 \\\\{b} &= 2\n"
        "\\end{aligned}\n"
        "$$\n"
        "~~~\n"
        "$$\n"
        "~~~\n",
        encoding="utf-8",
    )
    (bundle_dir / "metadata.yaml").write_text(
        "okf_spec: 'v2.4 Universal'\nconverter_version: '0.4.0'\nextracted_at: '٢٠٢٦-٠١-٠١'\n",
        encoding="utf-8",
    )

    validator = mod.LegalSpokeValidator(repo_root)
    # Verify quoted git status path parsing
    class _FakeProc:
        stdout = ' M "legal_docs/02_qcvn/qcvn_math/file with spaces.md"\n'

    monkeypatch.setattr(mod.subprocess, "run", lambda *_a, **_kw: _FakeProc())
    assert "qcvn_math" in validator._get_modified_bundle_names()

    validator.validate_katex_syntax_integrity()
    assert validator.errors == []
    assert validator.warnings == []

    # Also verify a real unbalanced $$ under a parent 'sources/' dir is STILL caught (not skipped!)
    (bundle_dir / "broken.md").write_text("$$\nx = 1\n", encoding="utf-8")
    v_broken = mod.LegalSpokeValidator(repo_root)
    monkeypatch.setattr(v_broken, "_get_modified_bundle_names", lambda: {"qcvn_math"})
    v_broken.validate_katex_syntax_integrity()
    assert any("Unbalanced display math" in e for e in v_broken.errors)

    # Gate 15 must reject non-ASCII digits in extracted_at
    v15 = mod.LegalSpokeValidator(repo_root)
    v15.validate_provenance_and_version_attestation()
    assert any("extracted_at" in e for e in v15.errors)


def test_gate_4_and_6_handle_mixed_bold_italic_emphasis(tmp_path: Path) -> None:
    """Seam 2 adversarial: Real corpus mixed emphasis (## __*Điều 4.*__, ## __*PHỤ LỤC A*__) must match."""
    mod = _load_validator_module()
    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "doc_mixed"
    bundle_dir.mkdir(parents=True)
    md = "\n".join(
        [
            "### Điều 1. Phạm vi",
            "## __*Điều 2. Đối tượng*__",
            "## __*Điều 3. Nguyên tắc*__",
            "## __*Điều 4. Điều khoản thi hành*__",
            "### **_Điều 5._** Quy định chung",
            "### __*Điều 6a*__. Bổ sung",
            "### **_Điều 7đ._** Chuyển tiếp",
            "### Điều 8. Hiệu lực",
            "## __*PHỤ LỤC A*__",
        ]
    )
    (bundle_dir / "doc_mixed.md").write_text(md, encoding="utf-8")

    v4 = mod.LegalSpokeValidator(tmp_path)
    v4._check_vbpl_fake_data(bundle_dir)
    assert v4.warnings == []

    v6 = mod.LegalSpokeValidator(tmp_path)
    v6._check_annex_leakage(md, "doc_mixed", "doc_mixed.md")
    assert any("Annex Leakage Error" in e for e in v6.errors)


def test_gate_3_and_9_scope_target_bundle_relative_to_legal_docs(tmp_path: Path) -> None:
    """Seam 2 adversarial: Ancestor dir matching target_bundle must not widen Gate 3 or Gate 9 scope."""
    mod = _load_validator_module()
    repo_root = tmp_path / "my_target" / "repo"
    other_bundle = repo_root / "legal_docs" / "01_vbpl" / "other_bundle"
    other_bundle.mkdir(parents=True)
    (other_bundle / "other_bundle.md").write_text(
        "Xem [bảng](tables/csv/missing.csv)\nText <br> CHÚ THÍCH: lỗi\n",
        encoding="utf-8",
    )

    validator = mod.LegalSpokeValidator(repo_root, target_bundle="my_target")
    validator.validate_table_attachments()
    validator.validate_visual_parity()
    assert validator.warnings == []
    assert validator.errors == []


def test_okf_v25_subgates_13_5_8_4_and_5_5(tmp_path: Path) -> None:
    """ADR 0046: Verify Sub-Gate 13.5 triplication, Sub-Gate 8.4 ASCII templates, and Sub-Gate 5.5 pdf_origin/SHA-256."""
    mod = _load_validator_module()

    # 1. Sub-Gate 13.5: catches CT_Tc.itertext() triplication, ignores valid Vietnamese words & Roman numerals
    assert mod.LegalSpokeValidator._detect_cell_triplication("STTSTTSTT") == "STTSTTSTT"
    assert (
        mod.LegalSpokeValidator._detect_cell_triplication("An GiangAn GiangAn Giang")
        == "An GiangAn GiangAn Giang"
    )
    assert (
        mod.LegalSpokeValidator._detect_cell_triplication(
            "Khoản mục chi phíKhoảnKhoản mụcmục chi phíchi phí"
        )
        is not None
    )
    assert mod.LegalSpokeValidator._detect_cell_triplication("III") is None
    assert (
        mod.LegalSpokeValidator._detect_cell_triplication(
            "Nhà máy sản xuất cấu kiện bê tông thông thường"
        )
        is None
    )
    assert (
        mod.LegalSpokeValidator._detect_cell_triplication(
            "áp dụng hướng song song so với cạnh dầm"
        )
        is None
    )

    # 2. Sub-Gate 8.4 + Sub-Gate 5.5 + Sub-Gate 13.5 on an OKF v2.5 bundle
    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "doc_v25"
    (bundle_dir / "sources").mkdir(parents=True)
    (bundle_dir / "templates").mkdir(parents=True)
    (bundle_dir / "tables" / "csv").mkdir(parents=True)

    sha_a = "a" * 64
    sha_b = "b" * 64
    (bundle_dir / "metadata.yaml").write_text(
        f"id: doc_v25\nokf_spec: 'v2.5 Universal'\npdf_origin: 'invalid_tier'\npdf_sha256: '{sha_a}'\n",
        encoding="utf-8",
    )
    (bundle_dir / "doc_v25.md").write_text(
        f"---\nokf_version: '2.5'\npdf_anchor:\n  sha256: '{sha_b}'\n---\n\n### Điều 1. Quy định\n",
        encoding="utf-8",
    )
    (bundle_dir / "templates" / "mau_01_nhà_thầu.md").write_text(
        "# Mẫu 01\n", encoding="utf-8"
    )
    (bundle_dir / "tables" / "tables_catalog.json").write_text(
        json.dumps([{"id": "bang_01", "csv_file": "tables/csv/bang_01.csv"}]),
        encoding="utf-8",
    )
    (bundle_dir / "tables" / "csv" / "bang_01.csv").write_text(
        "STTSTTSTT,Tên\n1,Hạng mục A\n", encoding="utf-8"
    )

    v = mod.LegalSpokeValidator(tmp_path, no_cache=True)
    v._check_single_bundle_structure(bundle_dir, "01_vbpl")
    v._check_bundle_templates_and_tables(bundle_dir)
    v.validate_table_knowledge_and_matrix_regularity()

    assert any("PDF Origin Error" in e for e in v.errors)
    assert any("PDF SHA-256 Split-Brain Error" in e for e in v.errors)
    assert any("Template Filename Error" in e for e in v.errors)
    assert any("Template Catalog Error" in e for e in v.errors)
    assert any("Legacy list-schema 'tables_catalog.json' prohibited" in e for e in v.errors)
    assert any("Table Cell Triplication Error" in e for e in v.errors)

    # 3. Registry vs Frontmatter Split-Brain (even when metadata.yaml lacks pdf_sha256),
    #    gazette_scan_pdf non-null text_parity_rate, index.md > 120 lines, and duplicate template rel_path
    bundle2 = tmp_path / "legal_docs" / "01_vbpl" / "doc_split"
    (bundle2 / "sources").mkdir(parents=True)
    (bundle2 / "templates").mkdir(parents=True)
    (tmp_path / "legal_registry.yaml").write_text(
        f"version: 0.3.0\nspoke_name: ccba-legal-knowledge\nregistry_summary:\n  total_documents: 1\n"
        f"laws:\n  - id: doc_split\n    bundle_path: legal_docs/01_vbpl/doc_split/\n    pdf_sha256: '{sha_a}'\n",
        encoding="utf-8",
    )
    (bundle2 / "metadata.yaml").write_text(
        "id: doc_split\nokf_spec: 'v2.5 Universal'\npdf_origin: 'gazette_scan_pdf'\ntext_parity_rate: 100.0\n",
        encoding="utf-8",
    )
    (bundle2 / "doc_split.md").write_text(
        f"---\nokf_version: '2.5'\npdf_anchor:\n  sha256: '{sha_b}'\n---\n\n### Điều 1. A\n",
        encoding="utf-8",
    )
    (bundle2 / "index.md").write_text(
        "\n".join(["# Index"] + [f"- Dòng {i}" for i in range(125)]),
        encoding="utf-8",
    )
    (bundle2 / "templates" / "mau_01.md").write_text("# Mẫu 01\n", encoding="utf-8")
    (bundle2 / "templates" / "mau_02.md").write_text("# Mẫu 02\n", encoding="utf-8")
    (bundle2 / "templates" / "templates_catalog.json").write_text(
        json.dumps(
            {
                "schema_version": "2.5",
                "templates": [
                    {"template_id": "m1", "rel_path": "templates/mau_01.md"},
                    {"template_id": "m1_dup", "rel_path": "templates/mau_01.md"},
                ],
            }
        ),
        encoding="utf-8",
    )

    v2 = mod.LegalSpokeValidator(tmp_path, target_bundle="doc_split", no_cache=True)
    v2.validate_okf_bundles()
    v2.validate_template_and_table_integrity()
    assert any("PDF Origin Parity Error" in e for e in v2.errors)
    assert any("OKF Index Ceiling Error" in e for e in v2.errors)
    assert any("PDF SHA-256 Split-Brain Error" in e for e in v2.errors)
    assert any("Duplicate rel_path entries" in e for e in v2.errors)
    assert any("Uncataloged template .md files" in e for e in v2.errors)

    # 4. Empty registry pdf_sha256 alongside a single 64-hex bundle surface (and missing index SHA line / pdf_anchor)
    bundle3 = tmp_path / "legal_docs" / "01_vbpl" / "doc_empty_reg_sha"
    (bundle3 / "sources").mkdir(parents=True)
    (tmp_path / "legal_registry.yaml").write_text(
        "version: 0.3.0\nspoke_name: ccba-legal-knowledge\nregistry_summary:\n  total_documents: 1\n"
        "laws:\n  - id: doc_empty_reg_sha\n    bundle_path: legal_docs/01_vbpl/doc_empty_reg_sha/\n    pdf_sha256: ''\n    pdf_status: verified\n",
        encoding="utf-8",
    )
    (bundle3 / "metadata.yaml").write_text(
        f"id: doc_empty_reg_sha\nokf_spec: 'v2.5 Universal'\npdf_origin: 'born_digital_vector_pdf'\npdf_sha256: '{sha_a}'\n",
        encoding="utf-8",
    )
    (bundle3 / "doc_empty_reg_sha.md").write_text(
        "---\nokf_version: '2.5'\n---\n\n### Điều 1. A\n",
        encoding="utf-8",
    )
    (bundle3 / "index.md").write_text("# Bản đồ không có dòng SHA\n", encoding="utf-8")

    v3 = mod.LegalSpokeValidator(tmp_path, target_bundle="doc_empty_reg_sha", no_cache=True)
    v3.validate_okf_bundles()
    v3.validate_pdf_metadata_and_ast_enrichment()
    split_errs = [e for e in v3.errors if "PDF SHA-256 Split-Brain Error" in e]
    assert len(split_errs) >= 2
    assert any("legal_registry.yaml" in e and "<missing_pdf_anchor>" in e and "<missing_sha_line>" in e for e in split_errs)





