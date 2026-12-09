"""Adversarial edge-case unit tests for Seam 3: sync_adr_matrix.py & sync_expansion_roadmap.py."""

from __future__ import annotations

import importlib.util
import os
import unicodedata
from pathlib import Path
from typing import Any

import pytest

WORKTREE_ROOT = Path(__file__).resolve().parents[2]


def _load_script(script_name: str) -> Any:
    script_path = WORKTREE_ROOT / "scripts" / script_name
    spec = importlib.util.spec_from_file_location(f"_seam3_{script_path.stem}", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_parse_adr_file_non_ascii_isdigit_pillar_does_not_crash(tmp_path: Path) -> None:
    """Bug 3.1: pillar: '²' has .isdigit()==True without .isascii(); must not raise ValueError."""
    mod = _load_script("sync_adr_matrix.py")
    adr = tmp_path / "0099-unicode-pillar.md"
    adr.write_text(
        "---\npillar: ²\n---\n# ADR 0099: Unicode Pillar Edge Case\n",
        encoding="utf-8",
    )
    parsed = mod.parse_adr_file(adr)
    assert parsed["num"] == 99
    assert parsed["pillar"] == "²"


def test_parse_adr_file_nfd_status_heading_extracts_deprecated(tmp_path: Path) -> None:
    """Bug 3.2: NFD 'Trạng Thái' heading beyond char 400 must still extract DEPRECATED."""
    mod = _load_script("sync_adr_matrix.py")
    adr = tmp_path / "0098-nfd-status.md"
    padding = "Intro text. " * 45  # > 400 chars so [:400] fallback does not mask the bug
    heading = unicodedata.normalize("NFD", "## 1. Trạng Thái (Status)\n- **DEPRECATED**\n")
    adr.write_text(
        f"# ADR 0098: NFD Status\n\n{padding}\n\n{heading}",
        encoding="utf-8",
    )
    parsed = mod.parse_adr_file(adr)
    assert parsed["status"] == "DEPRECATED"


def test_compile_adr_readme_empty_list_does_not_crash(tmp_path: Path) -> None:
    """Bug 3.3: compile_adr_readme([]) must not raise IndexError."""
    mod = _load_script("sync_adr_matrix.py")
    readme = tmp_path / "README.md"
    content = mod.compile_adr_readme([], readme)
    assert readme.exists()
    assert "Danh Mục Quyết Định Kiến Trúc" in content


def test_compile_adr_readme_preserves_duplicate_adr_numbers(tmp_path: Path) -> None:
    """Bug 3.4: Duplicate ADR numbers must not be silently dropped from README."""
    mod = _load_script("sync_adr_matrix.py")
    adr_list = [
        {
            "num": 1,
            "num_str": "0001",
            "title": "First ADR One",
            "filename": "0001-a.md",
            "status": "ACCEPTED",
            "date": "2026-01-01",
            "pillar": None,
        },
        {
            "num": 1,
            "num_str": "0001",
            "title": "Duplicate ADR One",
            "filename": "0001-b.md",
            "status": "ACCEPTED",
            "date": "2026-01-02",
            "pillar": None,
        },
    ]
    readme = tmp_path / "README.md"
    content = mod.compile_adr_readme(adr_list, readme)
    assert "0001-a.md" in content
    assert "0001-b.md" in content


def test_sync_adr_matrix_idempotent_write_skips_unchanged_rewrite(tmp_path: Path) -> None:
    """Bug 3.5: Re-running compile_adr_readme & compile_traceability_matrix with identical output must not rewrite file."""
    mod = _load_script("sync_adr_matrix.py")
    adr_list = [
        {
            "num": 1,
            "num_str": "0001",
            "title": "Sample ADR",
            "filename": "0001-sample.md",
            "status": "ACCEPTED",
            "date": "2026-01-01",
            "pillar": None,
        }
    ]
    readme = tmp_path / "README.md"
    matrix_file = tmp_path / "TRACEABILITY_MATRIX.md"

    mod.compile_adr_readme(adr_list, readme)
    mod.compile_traceability_matrix(adr_list, {"0001": [{"file": "AGENTS.md"}]}, matrix_file)

    # Set distinct old mtime and verify a second idempotent run leaves mtime untouched
    old_mtime = 1_700_000_000.0
    os.utime(readme, (old_mtime, old_mtime))
    os.utime(matrix_file, (old_mtime, old_mtime))

    mod.compile_adr_readme(adr_list, readme)
    mod.compile_traceability_matrix(adr_list, {"0001": [{"file": "AGENTS.md"}]}, matrix_file)

    assert readme.stat().st_mtime == old_mtime
    assert matrix_file.stat().st_mtime == old_mtime


def test_roadmap_scan_citations_normalizes_nfd_and_ascii_digit_guard(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bug 3.6: scan_citations_across_corpus must handle NFD text and check isascii() with isdigit()."""
    mod = _load_script("sync_expansion_roadmap.py")
    docs_dir = tmp_path / "legal_docs" / "01_vbpl" / "doc_a"
    docs_dir.mkdir(parents=True)
    nfd_text = unicodedata.normalize(
        "NFD", "Theo Nghị định 10/2024/NĐ-CP và Sửa đổi 1:2023 và mã 10/² trong bảng.\n"
    )
    (docs_dir / "doc_a.md").write_text(nfd_text, encoding="utf-8")
    monkeypatch.setattr(mod, "LEGAL_DOCS_DIR", tmp_path / "legal_docs")

    counts = mod.scan_citations_across_corpus(
        ["Sửa đổi 1:2023", "10/²/XYZ"]
    )
    assert counts["Sửa đổi 1:2023"] == 1
    # Because '²' is not an ASCII year, parts[1] must NOT trigger the optional-3rd-part year branch
    assert counts["10/²/XYZ"] == 0


def test_roadmap_empty_zero_division_and_null_yaml_fields(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bug 3.7/3.9: Empty registry+candidates must not ZeroDivisionError; null relations/summary must not crash."""
    mod = _load_script("sync_expansion_roadmap.py")
    reg_file = tmp_path / "legal_registry.yaml"
    cand_file = tmp_path / "expansion_candidates.yaml"
    out_file = tmp_path / "expansion_roadmap.md"
    docs_dir = tmp_path / "legal_docs"
    docs_dir.mkdir()

    reg_file.write_text(
        "registry_summary: null\nlaws:\n  - id: x\n    relations: null\n",
        encoding="utf-8",
    )
    cand_file.write_text("candidates: []\n", encoding="utf-8")

    monkeypatch.setattr(mod, "REGISTRY_FILE", reg_file)
    monkeypatch.setattr(mod, "CANDIDATES_FILE", cand_file)
    monkeypatch.setattr(mod, "ROADMAP_OUTPUT_FILE", out_file)
    monkeypatch.setattr(mod, "LEGAL_DOCS_DIR", docs_dir)

    res = mod.sync_roadmap()
    assert res["total_projected"] == 0
    assert out_file.exists()


def test_roadmap_ingested_matching_nfd_d_bar_and_tier_override_and_crlf_idempotency(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bug 3.7a/3.8/3.10: NFD & Đ/D matching, bad tier_override safety, and CRLF idempotency."""
    mod = _load_script("sync_expansion_roadmap.py")
    reg_file = tmp_path / "legal_registry.yaml"
    cand_file = tmp_path / "expansion_candidates.yaml"
    out_file = tmp_path / "expansion_roadmap.md"
    docs_dir = tmp_path / "legal_docs"
    docs_dir.mkdir()

    nfd_reg_num = unicodedata.normalize("NFD", "10/2021/NĐ-CP")
    reg_file.write_text(
        f"registry_summary:\n  total_documents: 1\ndecrees:\n  - id: nd_10\n    document_number: '{nfd_reg_num}'\n    relations:\n      consolidates: null\n",
        encoding="utf-8",
    )
    cand_file.write_text(
        """candidates:
  - id: cand_ingested_ascii_d
    document_number: 10/2021/ND-CP
    title: Nghị định 10
    category: 01_vbpl
    discipline: Chi phí
    tvpl_url: https://example.com/10
    tier_override: 1
  - id: cand_bad_tier
    document_number: 99/2026/TT-BXD
    title: Thông tư 99
    category: 01_vbpl
    discipline: Khác
    tvpl_url: https://example.com/99
    tier_override: "99"
""",
        encoding="utf-8",
    )

    monkeypatch.setattr(mod, "REGISTRY_FILE", reg_file)
    monkeypatch.setattr(mod, "CANDIDATES_FILE", cand_file)
    monkeypatch.setattr(mod, "ROADMAP_OUTPUT_FILE", out_file)
    monkeypatch.setattr(mod, "LEGAL_DOCS_DIR", docs_dir)

    res1 = mod.sync_roadmap()
    assert res1["pending_count"] == 1  # 10/2021/ND-CP matched 10/2021/NĐ-CP (NFD) as INGESTED
    assert "INGESTED" in out_file.read_text(encoding="utf-8")

    # Simulate CRLF file on Windows checkout -> second sync must still be up_to_date!
    crlf_bytes = out_file.read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8")
    out_file.write_bytes(crlf_bytes)
    res2 = mod.sync_roadmap()
    assert res2["status"] == "up_to_date"


def test_adr_readme_and_matrix_order_independent_idempotency_and_bool_pillar(
    tmp_path: Path,
) -> None:
    """Seam 3 adversarial: Unsorted adr_list must still produce ascending range_label and deterministic matrix; bool pillar must not map to Pillar 1."""
    mod = _load_script("sync_adr_matrix.py")
    unsorted_adrs = [
        {
            "num": 10,
            "num_str": "0010",
            "title": "ADR Ten",
            "filename": "0010-ten.md",
            "status": "ACCEPTED",
            "date": "2026-01-10",
            "pillar": None,
        },
        {
            "num": 99,
            "num_str": "0099",
            "title": "Bool Pillar",
            "filename": "0099-bool.md",
            "status": "ACCEPTED",
            "date": "2026-01-11",
            "pillar": True,
        },
        {
            "num": 2,
            "num_str": "0002",
            "title": "ADR Two",
            "filename": "0002-two.md",
            "status": "ACCEPTED",
            "date": "2026-01-02",
            "pillar": None,
        },
    ]
    readme = tmp_path / "README.md"
    matrix_file = tmp_path / "TRACEABILITY_MATRIX.md"

    readme_txt = mod.compile_adr_readme(unsorted_adrs, readme)
    assert "(0002 — 0099)" in readme_txt
    # pillar: True must NOT be placed into Trụ Cột 1; it must fall into Unassigned
    unassigned_section = readme_txt.split("Unassigned")[-1]
    assert "0099-bool.md" in unassigned_section

    matrix_txt = mod.compile_traceability_matrix(unsorted_adrs, {}, matrix_file)
    assert matrix_txt.index("0002-two.md") < matrix_txt.index("0010-ten.md") < matrix_txt.index("0099-bool.md")


def test_roadmap_scan_citations_under_sources_parent_dir_and_d_bar_equivalence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Seam 3 adversarial: Parent dir named 'sources' must not suppress citation scan; Đ/D must match."""
    mod = _load_script("sync_expansion_roadmap.py")
    legal_docs = tmp_path / "sources" / "workspace" / "legal_docs"
    doc_dir = legal_docs / "01_vbpl" / "luat_a"
    doc_dir.mkdir(parents=True)
    (doc_dir / "luat_a.md").write_text(
        "Áp dụng Luật Dấu thầu và công văn 10/ND-CP.\n", encoding="utf-8"
    )
    # Real bundle sources/ must still be excluded
    (doc_dir / "sources").mkdir()
    (doc_dir / "sources" / "draft.md").write_text(
        "Áp dụng Luật Đấu thầu và công văn 10/NĐ-CP.\n", encoding="utf-8"
    )

    monkeypatch.setattr(mod, "LEGAL_DOCS_DIR", legal_docs)
    counts = mod.scan_citations_across_corpus(["Luật Đấu thầu", "10/NĐ-CP"])
    assert counts["Luật Đấu thầu"] == 1
    assert counts["10/NĐ-CP"] == 1


def test_roadmap_handles_null_candidates_and_null_base_impact_score(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Seam 3 adversarial: candidates: null and base_impact_score: null must not crash sync_roadmap()."""
    mod = _load_script("sync_expansion_roadmap.py")
    reg_file = tmp_path / "legal_registry.yaml"
    cand_file = tmp_path / "expansion_candidates.yaml"
    out_file = tmp_path / "expansion_roadmap.md"
    docs_dir = tmp_path / "legal_docs"
    docs_dir.mkdir()

    reg_file.write_text("laws: []\n", encoding="utf-8")
    cand_file.write_text("candidates: null\n", encoding="utf-8")
    monkeypatch.setattr(mod, "REGISTRY_FILE", reg_file)
    monkeypatch.setattr(mod, "CANDIDATES_FILE", cand_file)
    monkeypatch.setattr(mod, "ROADMAP_OUTPUT_FILE", out_file)
    monkeypatch.setattr(mod, "LEGAL_DOCS_DIR", docs_dir)

    res_null = mod.sync_roadmap()
    assert res_null["pending_count"] == 0

    cand_file.write_text(
        """candidates:
  - id: cand_null_score
    document_number: 77/2026/TT-BXD
    title: Thông tư 77
    category: 01_vbpl
    discipline: Chi phí
    tvpl_url: https://example.com/77
    base_impact_score: null
""",
        encoding="utf-8",
    )
    res_score = mod.sync_roadmap()
    assert res_score["pending_count"] == 1

