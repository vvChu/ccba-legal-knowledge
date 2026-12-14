"""Adversarial edge-case unit tests for Seam 1: PDF & DOCX verification scripts."""

from __future__ import annotations

import hashlib
import importlib.util
import sys
import unicodedata
from pathlib import Path
from typing import Any

import pytest


def _load_script(script_name: str, worktree_root: Path) -> Any:
    """Dynamically load a script from the current worktree."""
    script_path = worktree_root / "scripts" / script_name
    spec = importlib.util.spec_from_file_location(f"_seam1_{script_path.stem}", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


WORKTREE_ROOT = Path(__file__).resolve().parents[2]


def test_read_bundle_text_excludes_readme_case_insensitively(tmp_path: Path) -> None:
    """Bug 1.1: EXCLUDED_MD_FILES must exclude README.md during fallback bundle scan."""
    mod = _load_script("verify_all_docs_against_pdf.py", WORKTREE_ROOT)
    bundle_dir = tmp_path / "custom_bundle"
    bundle_dir.mkdir()
    (bundle_dir / "body.md").write_text("### Điều 1. Nội dung chuẩn\n", encoding="utf-8")
    (bundle_dir / "README.md").write_text(
        "# README\n### Điều 999. Ví dụ trong README\n", encoding="utf-8"
    )

    found, text = mod._read_bundle_text(bundle_dir)
    assert found is True
    assert "Điều 1." in text
    assert "Điều 999." not in text


def test_match_vbpl_articles_handles_letter_suffixes_and_uppercase_and_bold() -> None:
    """Bug 1.2a/c: Must recognize Điều 16a, Điều 16đ, ĐIỀU 16., and bold Markdown headings."""
    mod = _load_script("verify_all_docs_against_pdf.py", WORKTREE_ROOT)
    pdf_text = (
        "Điều 1. Phạm vi điều chỉnh\n"
        "ĐIỀU 16. Quy định chung\n"
        "Điều 16a. Bổ sung trường hợp đặc biệt\n"
        "Điều 16đ. Quy định chuyển tiếp\n"
    )
    md_text = (
        "### **Điều 1.** Phạm vi điều chỉnh\n"
        "### __ĐIỀU 16.__ Quy định chung\n"
        "### Điều 16a. Bổ sung trường hợp đặc biệt\n"
    )

    pdf_cnt, md_cnt, rate, missing = mod._match_vbpl_articles(pdf_text, md_text)
    assert pdf_cnt == 4
    assert md_cnt == 3
    assert rate == pytest.approx(75.0)
    assert missing == ["16đ"]


def test_match_vbpl_articles_normalizes_unicode_nfd_and_ignores_non_ascii_digits() -> None:
    """Bug 1.2b/d: NFD Vietnamese text must match NFC; non-ASCII digits must be ignored."""
    mod = _load_script("verify_all_docs_against_pdf.py", WORKTREE_ROOT)
    pdf_nfd = unicodedata.normalize(
        "NFD",
        "Điều 1. Phạm vi\nĐIỀU 16đ. Bổ sung\nĐiều ٢. Non-ASCII digit\n",
    )
    md_nfc = unicodedata.normalize(
        "NFC",
        "### Điều 1. Phạm vi\n### **Điều 16đ.** Bổ sung\n",
    )

    pdf_cnt, md_cnt, rate, missing = mod._match_vbpl_articles(pdf_nfd, md_nfc)
    assert pdf_cnt == 2
    assert md_cnt == 2
    assert rate == pytest.approx(100.0)
    assert missing == []


def test_match_qcvn_sections_ignores_non_ascii_digits() -> None:
    """Bug 1.3: QCVN section matcher must only match ASCII digits [0-9]."""
    mod = _load_script("verify_all_docs_against_pdf.py", WORKTREE_ROOT)
    pdf_text = "1.1. Phạm vi\n2.3.4 Yêu cầu\nv3.5 ignore\n٢.١ Non-ASCII\n"
    md_text = "1.1. Phạm vi\n2.3.4 Yêu cầu\n"

    pdf_cnt, md_cnt, rate = mod._match_qcvn_sections(pdf_text, md_text)
    assert pdf_cnt == 2
    assert md_cnt == 2
    assert rate == pytest.approx(100.0)


def test_audit_document_track_a_sha_mismatch_not_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bug 1.4: Native-text PDF with SHA-256 mismatch must not be reported as PASS."""
    mod = _load_script("verify_all_docs_against_pdf.py", WORKTREE_ROOT)
    pdf_file = tmp_path / "legal_docs" / "01_vbpl" / "doc_a" / "sources" / "doc_a.pdf"
    pdf_file.parent.mkdir(parents=True)
    pdf_file.write_bytes(b"%PDF-1.4 fake payload")
    md_file = tmp_path / "legal_docs" / "01_vbpl" / "doc_a" / "doc_a.md"
    md_file.write_text("### Điều 1. Nội dung\n", encoding="utf-8")

    monkeypatch.setattr(
        mod,
        "_extract_pdf_data",
        lambda _p: (1, "Điều 1. Nội dung " + ("x" * 200), False, ""),
    )

    entry = {
        "id": "doc_a",
        "document_number": "01/2026/NĐ-CP",
        "type": "Nghị định",
        "pdf_path": "legal_docs/01_vbpl/doc_a/sources/doc_a.pdf",
        "bundle_path": "legal_docs/01_vbpl/doc_a",
        "pdf_sha256": hashlib.sha256(b"different").hexdigest(),
    }
    res = mod.audit_document(entry, tmp_path)
    assert res["pdf_sha_match"] is False
    assert res["status"] == "WARN"


def test_verify_all_docs_main_handles_null_registry_sections(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bug 1.5: main() must not crash with TypeError when YAML sections are null."""
    mod = _load_script("verify_all_docs_against_pdf.py", WORKTREE_ROOT)
    scripts_dir = tmp_path / "scripts"
    scripts_dir.mkdir()
    fake_script = scripts_dir / "verify_all_docs_against_pdf.py"
    fake_script.write_text("", encoding="utf-8")
    (tmp_path / "legal_registry.yaml").write_text(
        "laws: null\ndecrees:\nstandards: []\n", encoding="utf-8"
    )
    monkeypatch.setattr(mod, "__file__", str(fake_script))

    assert mod.main() == 0


def test_verify_docx_against_pdf_returns_nonzero_on_missing_or_traversal_bundle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bug 1.6: Explicit --bundle that does not exist or attempts traversal must exit 1."""
    mod = _load_script("verify_docx_against_pdf.py", WORKTREE_ROOT)
    scripts_dir = tmp_path / "scripts"
    scripts_dir.mkdir()
    fake_script = scripts_dir / "verify_docx_against_pdf.py"
    fake_script.write_text("", encoding="utf-8")
    (tmp_path / "legal_docs" / "01_vbpl").mkdir(parents=True)
    monkeypatch.setattr(mod, "__file__", str(fake_script))

    monkeypatch.setattr(sys, "argv", ["verify_docx_against_pdf.py", "--bundle", "does_not_exist"])
    assert mod.main() == 1

    monkeypatch.setattr(sys, "argv", ["verify_docx_against_pdf.py", "--bundle", "../01_vbpl"])
    assert mod.main() == 1


def test_match_vbpl_articles_handles_bold_italic_headings() -> None:
    """Seam 1 adversarial: ***Điều 16.*** and ___ĐIỀU 16đ.___ must be matched."""
    mod = _load_script("verify_all_docs_against_pdf.py", WORKTREE_ROOT)
    pdf_text = "Điều 16. Quy định\nĐIỀU 16đ. Bổ sung\n"
    md_text = "### ***Điều 16.*** Quy định\n### ___ĐIỀU 16đ.___ Bổ sung\n"

    pdf_cnt, md_cnt, rate, missing = mod._match_vbpl_articles(pdf_text, md_text)
    assert pdf_cnt == 2
    assert md_cnt == 2
    assert rate == pytest.approx(100.0)
    assert missing == []


def test_match_vbpl_articles_handles_underscore_emphasis_closed_before_period() -> None:
    """Seam 1 adversarial: Underscore emphasis closed before period (e.g. __Điều 16a__.) must match without matching identifiers."""
    mod = _load_script("verify_all_docs_against_pdf.py", WORKTREE_ROOT)
    pdf_text = (
        "Điều 1. Phạm vi\n"
        "ĐIỀU 16. Quy định chung\n"
        "Điều 16a. Bổ sung 1\n"
        "Điều 16đ. Bổ sung 2\n"
        "Điều 17. Hiệu lực\n"
    )
    md_text = (
        "### _Điều 1_. Phạm vi\n"
        "### __ĐIỀU 16__. Quy định chung\n"
        "### __Điều 16a__. Bổ sung 1\n"
        "### ___Điều 16đ___. Bổ sung 2\n"
        "### __Điều 17__\n"
        "### Điều 99_extra\n"
        "### Điều 98ab.\n"
        "### Điều 97٢.\n"
    )

    pdf_cnt, md_cnt, rate, missing = mod._match_vbpl_articles(pdf_text, md_text)
    assert pdf_cnt == 5
    assert md_cnt == 5
    assert rate == pytest.approx(100.0)
    assert missing == []


def test_audit_document_nfd_doc_type_and_directory_pdf_and_non_string_sha(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Seam 1 adversarial: NFD doc_type, directory pdf_path, non-string pdf_sha256, and Track A parity notes."""
    mod = _load_script("verify_all_docs_against_pdf.py", WORKTREE_ROOT)

    # 1. NFD 'Phụ lục đối chiếu' must be classified as INTERNAL
    internal_res = mod.audit_document(
        {
            "id": "matrix_nfd",
            "type": unicodedata.normalize("NFD", "Phụ lục đối chiếu"),
        },
        tmp_path,
    )
    assert internal_res["status"] == "INTERNAL"

    # 2. Directory pdf_path must not crash with IsADirectoryError
    dir_pdf = tmp_path / "legal_docs" / "01_vbpl" / "dir_doc" / "sources"
    dir_pdf.mkdir(parents=True)
    dir_res = mod.audit_document(
        {
            "id": "dir_doc",
            "type": "Nghị định",
            "pdf_path": "legal_docs/01_vbpl/dir_doc/sources",
            "bundle_path": "legal_docs/01_vbpl/dir_doc",
        },
        tmp_path,
    )
    assert dir_res["status"] == "FAIL"

    # 3. NFD 'Quy chuẩn kỹ thuật quốc gia' + integer pdf_sha256 + Track A SHA mismatch with low parity
    pdf_file = tmp_path / "custom_std" / "sources" / "std.pdf"
    pdf_file.parent.mkdir(parents=True)
    pdf_file.write_bytes(b"%PDF-1.4 payload")
    (tmp_path / "custom_std" / "custom_std.md").write_text("1.1 Phạm vi\n", encoding="utf-8")

    monkeypatch.setattr(
        mod,
        "_extract_pdf_data",
        lambda _p: (1, "1.1 Phạm vi\n1.2 Đối tượng\n1.3 Thuật ngữ\n1.4 Chung " + ("x" * 120), False, ""),
    )

    std_res = mod.audit_document(
        {
            "id": "std_nfd",
            "type": unicodedata.normalize("NFD", "Quy chuẩn kỹ thuật quốc gia"),
            "pdf_path": "custom_std/sources/std.pdf",
            "bundle_path": "custom_std",
            "pdf_sha256": 123456,  # Non-string YAML int
        },
        tmp_path,
    )
    assert std_res["unit_name"] == "Mục"
    assert std_res["status"] == "WARN"
    assert any("SHA-256 mismatch" in n for n in std_res["notes"])
    assert any("Low parity" in n for n in std_res["notes"])


def test_verify_docx_against_pdf_blocks_symlink_escape(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Seam 1 adversarial: Symlink inside legal_docs/01_vbpl pointing outside must be rejected."""
    mod = _load_script("verify_docx_against_pdf.py", WORKTREE_ROOT)
    scripts_dir = tmp_path / "scripts"
    scripts_dir.mkdir()
    fake_script = scripts_dir / "verify_docx_against_pdf.py"
    fake_script.write_text("", encoding="utf-8")

    vbpl_dir = tmp_path / "legal_docs" / "01_vbpl"
    vbpl_dir.mkdir(parents=True)
    outside_dir = tmp_path / "outside_secret"
    outside_dir.mkdir()
    try:
        (vbpl_dir / "escaped_bundle").symlink_to(outside_dir, target_is_directory=True)
    except OSError as exc:
        if getattr(exc, "winerror", None) == 1314:
            pytest.skip("Windows symlink privilege (WinError 1314) unavailable")
        raise

    called: list[Path] = []
    monkeypatch.setattr(
        mod,
        "verify_bundle_docx_vs_pdf",
        lambda _root, b: (called.append(b) or {"overall_pass": True, "pdf_pages": 1, "docx_paras": 1, "text_parity_rate": 100.0, "missing_in_docx": []}),
    )
    monkeypatch.setattr(mod, "__file__", str(fake_script))
    monkeypatch.setattr(sys, "argv", ["verify_docx_against_pdf.py", "--bundle", "escaped_bundle"])
    assert mod.main() == 1
    assert called == []


def test_verify_docx_against_pdf_rejects_empty_bundle_flag(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Seam 1 adversarial: Explicit empty --bundle '' must fail (exit 1), not fall back to --all."""
    mod = _load_script("verify_docx_against_pdf.py", WORKTREE_ROOT)
    scripts_dir = tmp_path / "scripts"
    scripts_dir.mkdir()
    fake_script = scripts_dir / "verify_docx_against_pdf.py"
    fake_script.write_text("", encoding="utf-8")

    bdir = tmp_path / "legal_docs" / "01_vbpl" / "doc_a"
    bdir.mkdir(parents=True)

    called: list[Path] = []
    monkeypatch.setattr(mod, "find_bundle_assets", lambda _root, b: (b / "a.pdf", b / "a.docx"))
    monkeypatch.setattr(
        mod,
        "verify_bundle_docx_vs_pdf",
        lambda _root, b: (called.append(b) or {"overall_pass": True, "pdf_pages": 1, "docx_paras": 1, "text_parity_rate": 100.0, "missing_in_docx": []}),
    )
    monkeypatch.setattr(mod, "__file__", str(fake_script))
    monkeypatch.setattr(sys, "argv", ["verify_docx_against_pdf.py", "--bundle", ""])
    assert mod.main() == 1
    assert called == []


