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
    spec = importlib.util.spec_from_file_location(
        "_seam2_validate_legal_spoke", script_path
    )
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
        "- Mục 4\n" + unicodedata.normalize("NFD", "Điều 17. Kết thúc\n")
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
        json.dumps(
            {"id": "1", "title": "Hình 1", "image": "figures/images/hinh_1.png"}
        ),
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


def test_gate_12_null_figures_and_inner_hinh_substring_card_slug(
    tmp_path: Path,
) -> None:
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


def test_gate_3_and_9_scope_target_bundle_relative_to_legal_docs(
    tmp_path: Path,
) -> None:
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
    assert any(
        "Legacy list-schema 'tables_catalog.json' prohibited" in e for e in v.errors
    )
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

    v3 = mod.LegalSpokeValidator(
        tmp_path, target_bundle="doc_empty_reg_sha", no_cache=True
    )
    v3.validate_okf_bundles()
    v3.validate_pdf_metadata_and_ast_enrichment()
    split_errs = [e for e in v3.errors if "PDF SHA-256 Split-Brain Error" in e]
    assert len(split_errs) >= 2
    assert any(
        "legal_registry.yaml" in e
        and "<missing_pdf_anchor>" in e
        and "<missing_sha_line>" in e
        for e in split_errs
    )


def test_v25_visual_fidelity_subgates_detect_all_5_classes_and_ignore_code_fences(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """OKF v2.5 Sub-Gates 2.4, 8.5, 13.6, 14.4, 14.5 must run deterministically offline and respect code fences/exemptions."""
    monkeypatch.setenv("AI_SKIP_VISION", "1")
    mod = _load_validator_module()
    assert mod.ENFORCE_V25_VISUAL_GATES_DEFAULT is True

    # 1. Dirty TCVN bundle triggering Sub-Gates 2.4, 8.5, 13.6, 14.4, 14.5 while ignoring fenced/inline code
    b_dirty = tmp_path / "legal_docs" / "03_tcvn" / "tcvn_dirty"
    (b_dirty / "tables" / "csv").mkdir(parents=True)
    (b_dirty / "figures").mkdir(parents=True)
    (b_dirty / "figures" / "figures_catalog.yaml").write_text(
        "schema_version: '2.5'\nfigures:\n  - figure_id: FIG_1\n    source_rids: ['rId659']\n",
        encoding="utf-8",
    )
    (b_dirty / "tables" / "tables_catalog.json").write_text(
        json.dumps(
            {
                "schema_version": "2.5",
                "tables": [
                    {"file_stem": "bang_soft", "keep_soft_br_rows": [0]},
                    {"file_stem": "bang_stacked"},
                ],
            }
        ),
        encoding="utf-8",
    )
    stacked_csv = (
        "fu,fc,fcd\n360<br>365<br>370,343/327<br>348/332<br>352/336,9/9<br>9/9<br>9/9\n"
    )
    (b_dirty / "tables" / "csv" / "bang_soft.csv").write_text(
        stacked_csv, encoding="utf-8-sig"
    )
    (b_dirty / "tables" / "csv" / "bang_stacked.csv").write_text(
        stacked_csv, encoding="utf-8-sig"
    )

    (b_dirty / "tcvn_dirty.md").write_text(
        "# TCVN Test\n\n"
        "- [PDF gốc](./sources/tcvn_dirty.pdf)\n"
        "- [Link hỏng](./tables/missing.csv)\n"
        "![Ảnh hỏng](./figures/images/missing.png)\n"
        "![Base64](data:image/png;base64,iVBORw0KGgo=)\n\n"
        "```markdown\n$$`not_real_math_inside_fence`$$\n`$\\ddot{\\sigma}$ là ứng suất pháp tương đối`\n```\n\n"
        "Inline code `` `$\\ddot{\\sigma}$ là ứng suất pháp tương đối` `` is ignored.\n\n"
        "<!-- DIAGRAM: word/media/image9.png -->\n\n"
        "$$`real_backtick_in_math`$$\n\n"
        "$$\\dots \\qquad (1)$$\n\n"
        '$$\\bar{\\sigma}$$\n<!-- formula_id: "F_TCVN_DIRTY_RID659" -->\n\n'
        "$\\ddot{\\sigma} = c_f f_r$ là ứng suất pháp tương đối\n\n"
        "$$x = 1 + y\n",
        encoding="utf-8",
    )

    v_dirty = mod.LegalSpokeValidator(
        tmp_path, target_bundle="tcvn_dirty", no_cache=True
    )
    v_dirty.validate_v25_visual_fidelity_subgates()
    errs = "\n".join(v_dirty.errors)
    assert "Sub-Gate 2.4 Broken Link" in errs and "sources/tcvn_dirty.pdf" not in errs
    assert "Sub-Gate 2.4 Broken Image" in errs
    assert "Sub-Gate 8.5 Inline Base64" in errs
    assert "Sub-Gate 14.4 Raw Diagram Comment" in errs
    assert (
        "Sub-Gate 14.4 Backtick in Math" in errs
        and "not_real_math_inside_fence" not in errs
    )
    assert "Sub-Gate 14.4 Unclosed Display Math" in errs
    assert "Sub-Gate 14.4 Orphan Dots Equation" in errs
    assert "Sub-Gate 14.5 Figure-Formula Collision" in errs
    assert errs.count("Sub-Gate 14.5 Suspect Inline OCR") == 1
    assert "Sub-Gate 13.6 Unexpanded Stacked CSV" in errs
    assert "bang_stacked.csv" in errs and "bang_soft.csv" not in errs

    # Verify --no-strict-visual-gates (enforce_v25_visual_gates=False) routes to visual_telemetry instead of errors
    v_warn = mod.LegalSpokeValidator(
        tmp_path,
        target_bundle="tcvn_dirty",
        no_cache=True,
        enforce_v25_visual_gates=False,
    )
    v_warn.validate_v25_visual_fidelity_subgates()
    assert not v_warn.errors and len(v_warn.visual_telemetry) >= 8


def test_wave2_subgates_dual_backtick_cot_decoded_json_2up_1tok_and_dual_pdf(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Wave 2: catch dual-backtick `$` CoT across table cells, decoded JSON CoT, 2-up/1-to-K CSVs, and DOCX-only docx_vector_rendered."""
    monkeypatch.setenv("AI_SKIP_VISION", "1")
    mod = _load_validator_module()

    b_w2 = tmp_path / "legal_docs" / "03_tcvn" / "tcvn_w2"
    (b_w2 / "sources").mkdir(parents=True)
    (b_w2 / "tables" / "csv").mkdir(parents=True)
    (b_w2 / "tables" / "json").mkdir(parents=True)
    (b_w2 / "sources" / "tcvn_w2.pdf").write_bytes(b"%PDF-1.4\n")
    (b_w2 / "sources" / "tcvn_w2.docx").write_bytes(b"PK\x03\x04")
    (b_w2 / "metadata.yaml").write_text(
        "document_number: TCVN W2\npdf_origin: docx_vector_rendered\n",
        encoding="utf-8",
    )

    # Sub-Gate 5.2 must emit ZERO warnings when raw_scan_pdf is undeclared and DOCX source exists,
    # and MUST emit Dual-PDF Warning when BOTH raw_scan_pdf and DOCX source are missing
    v_pdf = mod.LegalSpokeValidator(tmp_path, target_bundle="tcvn_w2", no_cache=True)
    v_pdf._validate_dual_pdf_archive_invariant()
    assert v_pdf.errors == [] and v_pdf.warnings == []

    (b_w2 / "sources" / "tcvn_w2.docx").unlink()
    v_pdf_missing = mod.LegalSpokeValidator(
        tmp_path, target_bundle="tcvn_w2", no_cache=True
    )
    v_pdf_missing._validate_dual_pdf_archive_invariant()
    assert any(
        "missing both raw scan and DOCX source" in w for w in v_pdf_missing.warnings
    )
    (b_w2 / "sources" / "tcvn_w2.docx").write_bytes(b"PK\x03\x04")

    # Dual backticks across two GFM cells + pure multiline inline `$` + banned diagram placeholder
    (b_w2 / "tcvn_w2.md").write_text(
        "| $` delimiters as requested.$ | $0,75 + 0,02 ` as requested.$ |\n\n"
        "Multiline: $x + y\n= z$ end.\n\n"
        "*(Hình vẽ kỹ thuật — xem PDF gốc)*\n",
        encoding="utf-8",
    )
    # Decoded JSON CoT + 2-up parallel CSV + 1-to-K CSV with row 0 exempted via keep_soft_br_rows
    (b_w2 / "tables" / "tables_catalog.json").write_text(
        json.dumps(
            {
                "schema_version": "2.5",
                "tables": [
                    {
                        "file_stem": "bang_1tok",
                        "headers": ["Độ mảnh $` final string is `$"],
                        "keep_soft_br_rows": [0],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (b_w2 / "tables" / "json" / "bang_1tok.json").write_text(
        json.dumps({"rows": [{"_row_id": 1, "col": "$as requested.$"}]}),
        encoding="utf-8",
    )
    (b_w2 / "tables" / "csv" / "bang_2up.csv").write_text(
        'λ,a,λ,a\n"0,4<br>0,6<br>0,8","1,0<br>0,9<br>0,8","4,6<br>4,8","0,3<br>0,2"\n'
        '"0,4<br>0,6<br>0,8","1,0<br>0,9<br>0,8","5,8<br>6,0","0,1<br>0,05"\n',
        encoding="utf-8-sig",
    )
    (b_w2 / "tables" / "csv" / "bang_1tok.csv").write_text(
        "δ,m,η1,η2\n"
        '"soft","a<br>b<br>c<br>d","prose one<br>prose two<br>prose three<br>prose four","1<br>2<br>3<br>4"\n'
        '"δ=-1","1<br>2<br>3<br>4","0,10<br>0,15<br>0,20<br>0,25","0,30<br>0,35<br>0,40<br>0,45"\n',
        encoding="utf-8-sig",
    )

    v_w2 = mod.LegalSpokeValidator(tmp_path, target_bundle="tcvn_w2", no_cache=True)
    v_w2.validate_v25_visual_fidelity_subgates()
    errs = "\n".join(v_w2.errors)
    assert (
        errs.count("Sub-Gate 14.4 Backtick in Math") == 3
    )  # 2 in MD + 1 in catalog JSON
    assert "tables_catalog.json" in errs
    assert "Sub-Gate 14.4 Multiline Inline Math" in errs
    assert "bang_1tok.json" in errs and "Sub-Gate 14.4 LLM Chatter in Math" in errs
    assert "Sub-Gate 14.4 Diagram Placeholder" in errs
    assert "Sub-Gate 13.6 Unfolded 2-Up Parallel CSV" in errs
    assert "bang_1tok.csv" in errs and "Sub-Gate 13.6 Unexpanded Stacked CSV" in errs

    # Wave 2.1: ellipsis placeholder math, sprinkler few-shot leak, raw [Sơ đồ: ...] in MD, and recursive HTML math AST
    (b_w2 / "annexes").mkdir(exist_ok=True)
    (b_w2 / "annexes" / "phu_luc_d.md").write_text(
        "$$...$$\n\n"
        "$$q_1 = 10 \\cdot K \\cdot \\sqrt{P} \\tag{1}$$\n\n"
        "| 1 | [Sơ đồ: ../figures/images/tbl_f_1_abc.png] |\n| :--- | :--- |\n\n"
        "| \u0430) Nút chữ K | b) Nút chữ Y |\n| :--- | :--- |\n\n"
        '<a id="hinh-i_2"></a>\n<p align="center"><strong>Hình I.2 — Nút</strong></p>\n',
        encoding="utf-8",
    )
    v_w2b = mod.LegalSpokeValidator(tmp_path, target_bundle="tcvn_w2", no_cache=True)
    v_w2b.validate_v25_visual_fidelity_subgates()
    errs_b = "\n".join(v_w2b.errors)
    assert errs_b.count("Sub-Gate 14.4 Placeholder or Few-Shot Leak") >= 2
    assert "Sub-Gate 14.4 Raw CSV Diagram Marker" in errs_b
    assert "Sub-Gate 8.5 Ghost Figure Layout Table" in errs_b

    # Decoded JSON/CSV leaf checks: valid canonical [Sơ đồ: figures/images/<existing>] passes, malformed/missing or \arcsin(\dots) fails
    (b_w2 / "figures" / "images").mkdir(parents=True, exist_ok=True)
    (b_w2 / "figures" / "images" / "tbl_ok_01.png").write_bytes(b"\x89PNG\r\n")
    (b_w2 / "tables" / "json" / "bang_leaf.json").write_text(
        json.dumps(
            {
                "headers": ["A", "B"],
                "rows": [
                    {
                        "_row_id": 1,
                        "A": "[Sơ đồ: figures/images/tbl_ok_01.png]",
                        "B": "[Sơ đồ: ../figures/images/tbl_missing.png]",
                    },
                    {"_row_id": 2, "A": "$\\arcsin(\\dots)$", "B": "1"},
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    v_w2c = mod.LegalSpokeValidator(tmp_path, target_bundle="tcvn_w2", no_cache=True)
    v_w2c.validate_v25_visual_fidelity_subgates()
    errs_c = "\n".join(v_w2c.errors)
    assert "tbl_ok_01.png" not in errs_c
    assert (
        "bang_leaf.json" in errs_c
        and "Sub-Gate 14.4 Invalid CSV/JSON Diagram Marker" in errs_c
    )
    assert (
        "bang_leaf.json:L1" in errs_c
        and "Sub-Gate 14.4 Placeholder or Few-Shot Leak" in errs_c
    )

    # Verify offline recursive balanced-brace HTML math renderer handles nested \frac with {1}/{2} and {,}
    spec = importlib.util.spec_from_file_location(
        "render_bundle_visual_diff",
        Path(__file__).resolve().parents[2]
        / ".md"
        / "tools"
        / "render_bundle_visual_diff.py",
    )
    assert spec and spec.loader
    vdiff_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vdiff_mod)

    html_d1 = vdiff_mod._format_offline_math_html(
        r"c_{\max} = \frac{2}{1 + \delta B + \sqrt{(1 - \delta B)^2 + \frac{16}{\mu}\left(\alpha - \frac{e_x}{h}\right)^2}}"
    )
    assert "\\frac" not in html_d1 and html_d1.count('class="m-frac"') == 3
    html_d6 = vdiff_mod._format_offline_math_html(
        r"\frac{\eta_{1}\left(3\eta_{1}+2\right)}{\left(6\eta_{1}+\eta_{1}\right)^{2}}"
    )
    assert "\\frac" not in html_d6 and 'class="m-frac"' in html_d6
    html_comma = vdiff_mod._format_offline_math_html(
        r"\delta = -1{,}0; \quad \mu = 0{,}156"
    )
    assert "{,}" not in html_comma and "-1,0" in html_comma and "0,156" in html_comma
    # Bounded recursion ceiling (40 nested \frac levels must degrade gracefully without RecursionError)
    deep_ltx = "x"
    for _ in range(40):
        deep_ltx = f"\\frac{{1}}{{{deep_ltx}}}"
    html_deep = vdiff_mod._format_offline_math_html(deep_ltx)
    assert 'class="m-frac"' in html_deep and 'class="m-txt"' in html_deep

    # Wave 2.3/2.4: Sub-Gate 14.5b detects >520-char plain-text CHÚ DẪN, bullet-then-fake-heading,
    # and synthetic ### Bảng Phụ lục under **CHÚ DẪN:** above <a id="hinh-...">.
    long_legend = "\n\n".join(
        f"- {idx} Chú dẫn chi tiết thành phần kết cấu thép số {idx} có chiều dài vượt ngưỡng 520 ký tự"
        for idx in range(1, 10)
    )
    assert len(long_legend) > 560
    (b_w2 / "annexes" / "phu_luc_i.md").write_text(
        '<a id="hinh-i_9_ok"></a>\n\n<p align="center">\n\n![Hình I.9](../figures/images/tbl_ok_01.png)\n\n</p>\n\n'
        "**CHÚ DẪN:**\n\nA Mũi\n\nB Điểm bên\n\n"
        '<p align="center"><strong>Hình I.9 — Sơ đồ chuẩn</strong></p>\n\n'
        '<a id="hinh-i_10_ok"></a>\n\n<p align="center">\n\n![Hình I.10](../figures/images/tbl_ok_01.png)\n\n</p>\n\n'
        '<p align="center"><strong>Hình I.10 — Đồ thị tiếp theo</strong></p>\n\n'
        f"**CHÚ DẪN:**\n\n{long_legend}\n\n"
        '<a id="hinh-i_9_bad"></a>\n\n<p align="center">\n\n![Hình I.9](../figures/images/tbl_ok_01.png)\n\n</p>\n\n'
        '<p align="center"><strong>Hình I.9 — Sơ đồ lỗi</strong></p>\n\n'
        '**CHÚ DẪN:**\n\n- 1 Dòng chú dẫn đầu tiên\n\n<a id="phu-luc-i-muc-2"></a>\n## 2 THANH BỤNG\n\n'
        '<a id="hinh-i_14_bad"></a>\n\n<p align="center">\n\n![Hình I.14](../figures/images/tbl_ok_01.png)\n\n</p>\n\n'
        '<p align="center"><strong>Hình I.14 — Nút giao lỗi</strong></p>\n\n'
        '**CHÚ DẪN:**\n\n<a id="bang-bang-phu-luc-a-2"></a>\n### Bảng Phụ lục A (Phần 2)\n\n'
        "| A | Mặt đường chữa cháy |\n| :--- | :--- |\n\n"
        '<a id="hinh-a_2_bad"></a>\n\n<p align="center">\n\n![Hình A.2](../figures/images/tbl_ok_01.png)\n\n</p>\n\n'
        '<p align="center"><strong>Hình A.2 — Lỗi bảng phụ lục</strong></p>\n',
        encoding="utf-8",
    )
    v_w23 = mod.LegalSpokeValidator(tmp_path, target_bundle="tcvn_w2", no_cache=True)
    v_w23.validate_v25_visual_fidelity_subgates()
    inv_errs = [e for e in v_w23.errors if "Sub-Gate 14.5b" in e]
    assert (
        len(inv_errs) == 3
        and any("hinh-i_9_bad" in e for e in inv_errs)
        and any("hinh-i_14_bad" in e for e in inv_errs)
        and any("hinh-a_2_bad" in e for e in inv_errs)
        and not any("hinh-i_10_ok" in e for e in inv_errs)
    )

    from docx import Document as _DocxDoc

    # Sub-Gate 11.3 MUST run when has_amendments=true is pending_effective (not vbhn_consolidation),
    # MUST catch Eurocode (5) & trailing equation numbers (6.15), and MUST exempt type: Văn bản hợp nhất.
    b_g11 = tmp_path / "legal_docs" / "03_tcvn" / "tcvn_g113"
    (b_g11 / "sources").mkdir(parents=True)
    (b_g11 / "metadata.yaml").write_text(
        "status: current\nhas_amendments: true\namendments:\n  - id: SD1\n    status: pending_effective\n",
        encoding="utf-8",
    )
    d113 = _DocxDoc()
    kept_lines = [
        f"I.1.{k} Quy định kỹ thuật bắt buộc đối với thanh giàn thép chịu nén số {k}."
        for k in range(1, 95)
    ]
    for kl in kept_lines:
        d113.add_paragraph(kl)
    d113.add_paragraph(
        "I.1.2.4.2 Tỷ số chiều cao trên chiều dày thành của thanh cánh không lớn hơn 45."
    )
    d113.add_paragraph(
        "(5) Nếu tỷ số lực dọc vượt quá 0,15 thì phải thỏa mãn cả hai điều kiện tại hai đầu đoạn nối."
    )
    d113.add_paragraph("V_Ed <= V_p,link (6.15)")
    d113.save(b_g11 / "sources" / "tcvn_g113.docx")
    (b_g11 / "tcvn_g113.md").write_text(
        "\n\n".join(kept_lines) + "\n", encoding="utf-8"
    )
    v_g113 = mod.LegalSpokeValidator(tmp_path, target_bundle="tcvn_g113", no_cache=True)
    v_g113.validate_docx_to_markdown_verbatim_parity()
    assert any("3 numbered clause(s) missing" in e for e in v_g113.errors)

    (b_g11 / "metadata.yaml").write_text("type: Văn bản hợp nhất\n", encoding="utf-8")
    v_vbhn = mod.LegalSpokeValidator(tmp_path, target_bundle="tcvn_g113", no_cache=True)
    v_vbhn.validate_docx_to_markdown_verbatim_parity()
    assert not any("Sub-Gate 11.3" in e for e in v_vbhn.errors)


def test_okf_v25_unified_subgates_2_5_5_6_8_6_12_4_and_13_7(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify collision-free Sub-Gates 2.5, 5.6, 8.6, 12.4, and 13.7 positive & negative contracts."""
    import hashlib

    monkeypatch.setenv("AI_SKIP_VISION", "1")
    mod = _load_validator_module()

    b_dir = tmp_path / "legal_docs" / "02_qcvn" / "qcvn_v25_gates"
    (b_dir / "sources").mkdir(parents=True)
    (b_dir / "annexes").mkdir(parents=True)
    (b_dir / "templates").mkdir(parents=True)
    (b_dir / "figures" / "images").mkdir(parents=True)
    (b_dir / "figures" / "cards").mkdir(parents=True)
    (b_dir / "tables" / "json").mkdir(parents=True)
    (b_dir / "metadata.yaml").write_text(
        "id: qcvn_v25_gates\nokf_spec: 'v2.5 Universal'\npdf_origin: 'born_digital_vector_pdf'\n",
        encoding="utf-8",
    )

    # 1. Negative contract: trigger all 5 new Sub-Gates simultaneously
    (b_dir / "qcvn_v25_gates.md").write_text(
        "---\nokf_version: '2.5'\n---\n\n"
        '<a id="muc-1"></a>\n## 1 QUY ĐỊNH\n\n'
        '<a id="muc-1"></a>\n## 1 TRÙNG ANCHOR\n\n'
        '<a id="muc-2"></a>\n## 2 LIÊN KẾT HỎNG\n'
        "Xem [Phụ lục A](annexes/phu_luc_a.md#missing-frag).\n\n"
        '<a id="formula-1"></a>\n$$x = 1$$\n',
        encoding="utf-8",
    )
    (b_dir / "annexes" / "phu_luc_a.md").write_text(
        '<a id="phu-luc-a"></a>\n# PHỤ LỤC A\n', encoding="utf-8"
    )
    (b_dir / "clauses.json").write_text(
        json.dumps(
            [
                {
                    "clause_id": "muc-1",
                    "anchor": "muc-1",
                    "title": "1 QUY ĐỊNH",
                    "jurisdiction": "CQXD",
                    "cong_bao_number": "Đang cập nhật",
                    "adjacency": {"formulas": [], "figures": [], "tables": []},
                },
                {
                    "clause_id": "formula-1",
                    "anchor": "formula-1",
                    "title": "Formula leak",
                    "jurisdiction": "CQXD",
                    "cong_bao_number": "Đang cập nhật",
                    "adjacency": {},
                },
            ]
        ),
        encoding="utf-8",
    )
    (b_dir / "templates" / "mau_01.md").write_text(
        "# Mẫu không frontmatter\n", encoding="utf-8"
    )
    (b_dir / "figures" / "images" / "sketch_cell.png").write_bytes(b"\x89PNG\r\n")
    (b_dir / "figures" / "images" / "orphan_unreg.png").write_bytes(b"\x89PNG\r\n")
    (b_dir / "figures" / "figures_catalog.yaml").write_text(
        "schema_version: '2.4'\nfigures:\n"
        "  - figure_id: FIG_CELL\n    tag: cell_1\n    slug: cell_1\n"
        "    role: table_cell_sketch\n    image_relpath: figures/images/sketch_cell.png\n",
        encoding="utf-8",
    )
    (b_dir / "tables" / "json" / "bang_01.json").write_text(
        json.dumps([{"A": "legacy_list"}]), encoding="utf-8"
    )

    v_neg = mod.LegalSpokeValidator(
        tmp_path, target_bundle="qcvn_v25_gates", no_cache=True
    )
    v_neg._validate_ast_anchor_conservation()
    v_neg._validate_compartment_frontmatter_and_annexes_catalog()
    v_neg.validate_multimodal_assets_and_cards_gate()
    v_neg.validate_v25_visual_fidelity_subgates()
    errs_neg = "\n".join(v_neg.errors)
    assert "Sub-Gate 2.5 Duplicate Anchor" in errs_neg
    assert "Sub-Gate 2.5 Broken Fragment" in errs_neg
    assert "Sub-Gate 5.6 Asset Anchor Leak" in errs_neg
    assert "Sub-Gate 5.6 Dropped AST Anchors" in errs_neg
    assert "Sub-Gate 8.6 Template Frontmatter Error" in errs_neg
    assert "Sub-Gate 8.6 Annexes Catalog Error" in errs_neg
    assert "Sub-Gate 12.4 Figures Catalog Schema Error" in errs_neg
    assert "Sub-Gate 12.4 Unregistered Figure Image" in errs_neg
    # table_cell_sketch must NOT trigger Missing Figure Card!
    assert "Missing Figure Card" not in errs_neg
    assert "Sub-Gate 13.7 Table JSON Schema" in errs_neg

    # 2. Positive contract: fix all 5 compartments and confirm 0 errors across all 5 Sub-Gates
    (b_dir / "qcvn_v25_gates.md").write_text(
        "---\nokf_version: '2.5'\n---\n\n"
        '<a id="muc-1"></a>\n## 1 QUY ĐỊNH\n'
        "Xem [Phụ lục A](annexes/phu_luc_a.md#phu-luc-a).\n\n"
        '<a id="formula-1"></a>\n$$x = 1$$\n',
        encoding="utf-8",
    )
    anx_bytes = (b_dir / "annexes" / "phu_luc_a.md").read_bytes()
    (b_dir / "annexes" / "annexes_catalog.json").write_text(
        json.dumps(
            {
                "schema_version": "2.5",
                "okf_spec": "v2.5 Universal",
                "doc_id": "qcvn_v25_gates",
                "total_annexes": 1,
                "annexes": [
                    {
                        "annex_id": "phu_luc_a",
                        "code": "Phụ lục A",
                        "title": "PHỤ LỤC A",
                        "normative_status": "quy_dinh",
                        "rel_path": "annexes/phu_luc_a.md",
                        "sha256": hashlib.sha256(anx_bytes).hexdigest(),
                        "clauses_count": 1,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (b_dir / "clauses.json").write_text(
        json.dumps(
            [
                {
                    "clause_id": "muc-1",
                    "anchor": "muc-1",
                    "title": "1 QUY ĐỊNH",
                    "jurisdiction": "CQXD",
                    "cong_bao_number": "Đang cập nhật",
                    "adjacency": {
                        "formulas": ["formula-1"],
                        "figures": [],
                        "tables": [],
                    },
                },
                {
                    "clause_id": "phu-luc-a",
                    "anchor": "phu-luc-a",
                    "title": "PHỤ LỤC A",
                    "jurisdiction": "CQXD",
                    "cong_bao_number": "Đang cập nhật",
                    "adjacency": {"formulas": [], "figures": [], "tables": []},
                },
            ]
        ),
        encoding="utf-8",
    )
    (b_dir / "templates" / "mau_01.md").write_text(
        "---\ntemplate_id: mau_01\ntitle: Mẫu 01\ndoc_id: qcvn_v25_gates\n---\n\n# Mẫu 01\n",
        encoding="utf-8",
    )
    (b_dir / "figures" / "images" / "orphan_unreg.png").unlink()
    (b_dir / "figures" / "figures_catalog.yaml").write_text(
        "schema_version: '2.5'\nfigures:\n"
        "  - figure_id: FIG_CELL\n    tag: cell_1\n    slug: cell_1\n"
        "    role: table_cell_sketch\n    image_relpath: figures/images/sketch_cell.png\n",
        encoding="utf-8",
    )
    (b_dir / "tables" / "json" / "bang_01.json").write_text(
        json.dumps(
            {
                "schema_version": "2.5",
                "table_id": "bang_01",
                "title": "Bảng 1 — Định mức",
                "headers": ["A"],
                "rows_count": 1,
                "columns_count": 1,
                "rows": [{"_row_id": 1, "A": "10"}],
                "footnotes": [],
            }
        ),
        encoding="utf-8",
    )

    v_pos = mod.LegalSpokeValidator(
        tmp_path, target_bundle="qcvn_v25_gates", no_cache=True
    )
    v_pos._validate_ast_anchor_conservation()
    v_pos._validate_compartment_frontmatter_and_annexes_catalog()
    v_pos.validate_multimodal_assets_and_cards_gate()
    v_pos.validate_v25_visual_fidelity_subgates()
    assert v_pos.errors == []

    # 3. Standalone GitHub Actions CI fallback (ccba_legal absent):
    #    - Clean bundle passes with 0 errors across all stubbed gates (13.6, 14.4 math, 14.5)
    #    - Pure-stdlib Sub-Gates (2.5, 8.5, 13.7) STILL actively catch violations while
    #      ccba_legal-backed math/stacked-CSV checks skip gracefully without crashing.
    monkeypatch.setitem(sys.modules, "ccba_legal", None)
    (b_dir / "tables" / "csv").mkdir(parents=True, exist_ok=True)
    (b_dir / "tables" / "csv" / "bang_01.csv").write_text(
        "A,B\n1<br>2<br>3,4<br>5<br>6\n", encoding="utf-8-sig"
    )
    v_ci = mod.LegalSpokeValidator(
        tmp_path, target_bundle="qcvn_v25_gates", no_cache=True
    )
    v_ci.validate_v25_visual_fidelity_subgates()
    assert v_ci.errors == []

    (b_dir / "qcvn_v25_gates.md").write_text(
        '<a id="muc-1"></a>\n<a id="muc-1"></a>\n'
        "Xem [hỏng](#missing-target)\n"
        "![b64](data:image/png;base64,AAAA)\n"
        "$$unclosed_math_skipped_when_no_ccba_legal\n",
        encoding="utf-8",
    )
    (b_dir / "tables" / "json" / "bang_01.json").write_text("[]", encoding="utf-8")
    v_ci_neg = mod.LegalSpokeValidator(
        tmp_path, target_bundle="qcvn_v25_gates", no_cache=True
    )
    v_ci_neg.validate_v25_visual_fidelity_subgates()
    errs_ci = "\n".join(v_ci_neg.errors)
    assert "Sub-Gate 2.5 Duplicate Anchor" in errs_ci
    assert "Sub-Gate 2.5 Broken Fragment" in errs_ci
    assert "Sub-Gate 8.5 Inline Base64" in errs_ci
    assert "Sub-Gate 13.7 Table JSON Schema" in errs_ci
    assert "Sub-Gate 13.6" not in errs_ci
    assert "Unclosed Display Math" not in errs_ci


def test_pure_stdlib_subgates_13_8_and_14_6_standalone_without_ccba_legal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """cond-04: Pure-stdlib Sub-Gates 13.8 & 14.6 must run standalone across VBPL/QCVN/TCVN without ccba_legal."""
    mod = _load_validator_module()
    monkeypatch.setitem(sys.modules, "ccba_legal", None)

    # 1. Negative checks on QCVN/TCVN when ccba_legal is absent:
    b_neg = tmp_path / "legal_docs" / "03_tcvn" / "tcvn_bad_2025"
    (b_neg / "tables" / "csv").mkdir(parents=True)
    (b_neg / "tables" / "json").mkdir(parents=True)
    (b_neg / "metadata.yaml").write_text(
        "okf_spec: 'v2.5 Universal'\n", encoding="utf-8"
    )
    (b_neg / "tcvn_bad_2025.md").write_text(
        '<a id="bang-bang-10"></a>\n'
        "### Bảng 10 - Độ mảnh $\\frac{q_{sw,1} Z_1}{R_s A_{s,1}}$\n\n"
        "| Tiết diện | Giá trị khi 0,8 ≤≤ 4 | Giá trị khi 0,8 ≤≤ 4 |\n"
        "| :--- | :--- | :--- |\n"
        "| Sơ đồ 1 | 0,85 | (36) |\n\n"
        "Các ký hiệu trong Bảng 10:\n\n"
        "> **CHÚ THÍCH:** Ghi chú bị bỏ sót trong catalog.\n",
        encoding="utf-8",
    )
    (b_neg / "tables" / "csv" / "bang_10.csv").write_text(
        "Tiết diện,Giá trị,Giá trị\nSơ đồ 1,0.85,(36)\n", encoding="utf-8-sig"
    )
    (b_neg / "tables" / "csv" / "bang_dup.csv").write_text(
        "Hạng mục,Định mức,Định mức\nA,10,10\nB,20,20\n", encoding="utf-8-sig"
    )
    (b_neg / "tables" / "tables_catalog.json").write_text(
        json.dumps(
            {
                "schema_version": "2.5",
                "tables": [
                    {
                        "table_id": "bang_10",
                        "file_stem": "bang_10",
                        "footnotes": ["Các ký hiệu trong Bảng 10: a là hệ số"],
                    },
                    {
                        "table_id": "bang_01",
                        "file_stem": "bang_01",
                        "footnotes": [
                            "CHÚ THÍCH 2: Mục hai.",
                            "**CHÚ THÍCH:** Mục một bị đảo.",
                        ],
                    },
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    v_neg = mod.LegalSpokeValidator(
        tmp_path, target_bundle="tcvn_bad_2025", no_cache=True
    )
    v_neg.validate_v25_visual_fidelity_subgates()
    errs = "\n".join(v_neg.errors)
    assert "Sub-Gate 14.6 Cross-Bundle Symbol Leak" in errs
    assert "Sub-Gate 14.6 Dropped-Variable Double Operator" in errs
    assert "Sub-Gate 13.8 Footnote Numbering Order" in errs
    assert "Sub-Gate 13.8 Missing Post-Table Footnote Sync" in errs
    assert "Sub-Gate 13.8 Unmerged Equation-Tag Subcolumn" in errs
    assert "Sub-Gate 13.8 Uncoalesced Duplicate Column" in errs

    # 2. Positive checks across Law/Decree (`01_vbpl`), QCVN (`02_qcvn`), and `tcvn_5574_2018` (`03_tcvn`):
    #    - `tcvn_5574_2018` legitimately owns `q_{sw,1}` and `\le \left(` must NOT trigger double-operator
    #    - `nghi_dinh_217` 2-col parent-child taxonomy (`Loại công trình | Loại công trình`) must NOT trigger 13.8
    b_5574 = tmp_path / "legal_docs" / "03_tcvn" / "tcvn_5574_2018"
    b_5574.mkdir(parents=True)
    (b_5574 / "tcvn_5574_2018.md").write_text(
        "$$\\frac{q_{sw,1} Z_1}{R_s A_{s,1}} \\le \\left( \\frac{s_{w,\\max}}{h_0} \\right)$$\n",
        encoding="utf-8",
    )
    b_nd = tmp_path / "legal_docs" / "01_vbpl" / "nghi_dinh_tax"
    (b_nd / "tables" / "csv").mkdir(parents=True)
    (b_nd / "nghi_dinh_tax.md").write_text("### Điều 1. Phân cấp\n", encoding="utf-8")
    (b_nd / "tables" / "csv" / "bang_01.csv").write_text(
        "TT,Loại công trình,Loại công trình,Cấp I\n1,Nhà ở,Chung cư,≥ 20 tầng\n",
        encoding="utf-8-sig",
    )
    for b_clean in ("tcvn_5574_2018", "nghi_dinh_tax"):
        v_ok = mod.LegalSpokeValidator(tmp_path, target_bundle=b_clean, no_cache=True)
        v_ok.validate_v25_visual_fidelity_subgates()
        assert v_ok.errors == []


def test_subgate_57_pdf_page_mapping_monotonicity_and_bounds(tmp_path: Path) -> None:
    """Sub-Gate 5.7: catch inverted spans, non-monotonic clauses, and >=5 template directory collapses."""
    mod = _load_validator_module()
    b_bad = tmp_path / "legal_docs" / "01_vbpl" / "tt_bad_pages"
    (b_bad / "templates").mkdir(parents=True)
    (b_bad / "metadata.yaml").write_text(
        "pdf_origin: born_digital_vector_pdf\n", encoding="utf-8"
    )
    (b_bad / "clauses.json").write_text(
        json.dumps(
            [
                {
                    "clause_id": "dieu-1",
                    "source_file": "tt_bad_pages.md",
                    "pdf_page_start": 5,
                    "pdf_page_end": 5,
                },
                {
                    "clause_id": "dieu-2",
                    "source_file": "tt_bad_pages.md",
                    "pdf_page_start": 2,
                    "pdf_page_end": 4,
                },
                {
                    "clause_id": "dieu-3",
                    "source_file": "tt_bad_pages.md",
                    "pdf_page_start": 8,
                    "pdf_page_end": 6,
                },
            ]
        ),
        encoding="utf-8",
    )
    (b_bad / "templates" / "templates_catalog.json").write_text(
        json.dumps(
            {
                "templates": [
                    {
                        "template_id": f"m_{i}",
                        "pdf_page_start": 35,
                        "pdf_page_end": 35,
                    }
                    for i in range(5)
                ]
            }
        ),
        encoding="utf-8",
    )

    v = mod.LegalSpokeValidator(tmp_path, target_bundle="tt_bad_pages", no_cache=True)
    v._validate_pdf_page_mapping_integrity()
    errs = "\n".join(v.errors)
    assert "Sub-Gate 5.7 Non-Monotonic Clause Page" in errs
    assert "Sub-Gate 5.7 Invalid PDF Page Span" in errs
    assert "Sub-Gate 5.7 Template TOC Collapse" in errs


def test_subgates_58_85_139_visual_remediation_regression_locks(tmp_path: Path) -> None:
    """Verify pure-stdlib regression Sub-Gates 5.8, 8.5, and 13.9."""
    mod = _load_validator_module()
    b_dir = tmp_path / "legal_docs" / "01_vbpl" / "doc_reg_test"
    (b_dir / "annexes").mkdir(parents=True)
    (b_dir / "templates").mkdir(parents=True)
    (b_dir / "tables" / "json").mkdir(parents=True)
    (b_dir / "metadata.yaml").write_text(
        "okf_spec: v2.5 Universal\npdf_origin: born_digital_vector_pdf\n",
        encoding="utf-8",
    )
    (b_dir / "doc_reg_test.md").write_text("# Test\n", encoding="utf-8")

    # 1. Sub-Gate 5.8: bleed overlap (18 > 14) fails, transition page (14 == 14) passes
    (b_dir / "annexes" / "annexes_catalog.json").write_text(
        json.dumps(
            {
                "schema_version": "2.5",
                "annexes": [
                    {
                        "annex_id": "phu_luc_a",
                        "pdf_page_start": 10,
                        "pdf_page_end": 18,
                    },
                    {
                        "annex_id": "phu_luc_b",
                        "pdf_page_start": 14,
                        "pdf_page_end": 20,
                    },
                    {
                        "annex_id": "phu_luc_c",
                        "pdf_page_start": 20,
                        "pdf_page_end": 25,
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    v58 = mod.LegalSpokeValidator(tmp_path, target_bundle="doc_reg_test", no_cache=True)
    v58._validate_pdf_page_mapping_integrity()
    assert any("Sub-Gate 5.8 Annex Page Bleed Overlap" in e for e in v58.errors)
    assert not any("phu_luc_b" in e and "phu_luc_c" in e for e in v58.errors)

    # 2. Sub-Gate 8.5: unsplit secondary Mẫu số 02 fails; prose mention & quy_dinh_chung exempt
    (b_dir / "templates" / "mau_01.md").write_text(
        "---\ntitle: Mau 01\ntemplate_id: mau_01\n---\n\n"
        "# Mẫu số 01\n" + "\n".join(f"Dòng {i}" for i in range(1, 10)) + "\n"
        "**Mẫu số 02: THÔNG BÁO KẾT QUẢ THẨM ĐỊNH**\n",
        encoding="utf-8",
    )
    (b_dir / "templates" / "mau_03.md").write_text(
        "---\ntitle: Mau 03\ntemplate_id: mau_03\n---\n\n"
        "# Mẫu số 03\n" + "\n".join(f"Dòng {i}" for i in range(1, 10)) + "\n"
        "Mẫu số 01(i)/DT-QLDA lập riêng cho dự án CNTT.\n",
        encoding="utf-8",
    )
    v85 = mod.LegalSpokeValidator(tmp_path, target_bundle="doc_reg_test", no_cache=True)
    v85._validate_compartment_frontmatter_and_annexes_catalog()
    assert any(
        "Sub-Gate 8.5 Unsplit Secondary Template" in e and "mau_01.md" in e
        for e in v85.errors
    )
    assert not any("mau_03.md" in e for e in v85.errors)

    # 3. Sub-Gate 13.9: 0-row JSON table fails
    (b_dir / "tables" / "json" / "bang_01.json").write_text(
        json.dumps(
            {
                "schema_version": "2.5",
                "title": "Bảng 01",
                "headers": ["A", "B"],
                "rows": [],
                "rows_count": 0,
                "footnotes": [],
            }
        ),
        encoding="utf-8",
    )
    v139 = mod.LegalSpokeValidator(
        tmp_path, target_bundle="doc_reg_test", no_cache=True
    )
    v139.validate_v25_visual_fidelity_subgates()
    assert any("Sub-Gate 13.9 Zero-Row Table" in e for e in v139.errors)

    # 4. Sub-Gate 13.9b: bare-label-only footnote fails; complete footnotes pass
    (b_dir / "tables" / "json" / "bang_02.json").write_text(
        json.dumps(
            {
                "schema_version": "2.5",
                "title": "Bảng 02",
                "headers": ["A", "B"],
                "rows": [{"A": "1", "B": "2"}],
                "rows_count": 1,
                "footnotes": ["Ghi chú:"],
            }
        ),
        encoding="utf-8",
    )
    (b_dir / "tables" / "json" / "bang_03.json").write_text(
        json.dumps(
            {
                "schema_version": "2.5",
                "title": "Bảng 03",
                "headers": ["A", "B"],
                "rows": [{"A": "1", "B": "2"}],
                "rows_count": 1,
                "footnotes": ["Ghi chú:", "(1) Áp dụng cho gói thầu xây lắp."],
            }
        ),
        encoding="utf-8",
    )
    v139b = mod.LegalSpokeValidator(
        tmp_path, target_bundle="doc_reg_test", no_cache=True
    )
    v139b.validate_v25_visual_fidelity_subgates()
    assert any(
        "Sub-Gate 13.9b Bare-Label Footnote" in e and "bang_02.json" in e
        for e in v139b.errors
    )
    assert not any("bang_03.json" in e for e in v139b.errors)
