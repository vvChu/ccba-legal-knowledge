"""Adversarial edge-case unit tests for Seam 4: verify_cross_links.py & hydrate_sources_from_vault.py."""

from __future__ import annotations

import hashlib
import importlib.util
import os
import sys
import unicodedata
from pathlib import Path
from typing import Any

import pytest

WORKTREE_ROOT = Path(__file__).resolve().parents[2]


def _load_script(script_name: str) -> Any:
    script_path = WORKTREE_ROOT / "scripts" / script_name
    spec = importlib.util.spec_from_file_location(f"_seam4_{script_path.stem}", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------
# verify_cross_links.py tests
# ---------------------------------------------------------------------------


def test_cross_links_rejects_misplaced_sources_link_from_nested_dir(tmp_path: Path) -> None:
    """Bug 4.1: ./sources/doc.pdf from annexes/phu_luc.md resolves to annexes/sources/doc.pdf and MUST fail."""
    mod = _load_script("verify_cross_links.py")
    bundle_dir = tmp_path / "doc_a"
    (bundle_dir / "annexes").mkdir(parents=True)
    (bundle_dir / "sources").mkdir()
    (bundle_dir / "metadata.yaml").write_text(
        "pdf_path: legal_docs/01_vbpl/doc_a/sources/doc_a.pdf\n", encoding="utf-8"
    )
    # Wrong relative link from annexes/ (should be ../sources/doc_a.pdf)
    (bundle_dir / "annexes" / "phu_luc.md").write_text(
        "[PDF](./sources/doc_a.pdf)\n", encoding="utf-8"
    )

    assert mod.verify_okf_bundle_links(bundle_dir) is False


def test_cross_links_detects_broken_anchor_when_bundle_dir_is_relative_or_symlink(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bug 4.2: Unresolved relative/symlinked bundle_dir must NOT silently bypass cross-file #anchor validation."""
    mod = _load_script("verify_cross_links.py")
    real_bundle = tmp_path / "real_bundle"
    real_bundle.mkdir()
    (real_bundle / "index.md").write_text(
        "[Broken Anchor](body.md#does-not-exist)\n", encoding="utf-8"
    )
    (real_bundle / "body.md").write_text(
        '<a id="dieu-1"></a>\n### Điều 1.\n', encoding="utf-8"
    )

    # Test with relative bundle_dir
    monkeypatch.chdir(tmp_path)
    assert mod.verify_okf_bundle_links(Path("real_bundle")) is False

    # Test with symlinked bundle_dir
    link_bundle = tmp_path / "sym_bundle"
    try:
        link_bundle.symlink_to(real_bundle, target_is_directory=True)
    except OSError as exc:
        if getattr(exc, "winerror", None) == 1314:
            pytest.skip("Windows symlink privilege (WinError 1314) unavailable")
        raise
    assert mod.verify_okf_bundle_links(link_bundle) is False


def test_cross_links_handles_nfd_anchors_code_fences_and_link_titles(tmp_path: Path) -> None:
    """Bug 4.3: NFC/NFD anchors, single-quoted anchors, code fences, and optional link titles."""
    mod = _load_script("verify_cross_links.py")
    bundle_dir = tmp_path / "doc_nfd"
    bundle_dir.mkdir()
    nfd_anchor = unicodedata.normalize("NFD", "điều-16a")
    nfc_anchor = unicodedata.normalize("NFC", "điều-16a")

    (bundle_dir / "body.md").write_text(
        f'<a id="{nfc_anchor}"></a>\n'
        "<a id='dieu-16đ'></a>\n"
        f"[Xem Điều 16a](#{nfd_anchor})\n"
        "[Xem Điều 16đ](#dieu-16đ)\n"
        '[Có tiêu đề](other.md#sec-1 "Tiêu đề")\n'
        "```markdown\n"
        "[Ví dụ hỏng trong code fence](nonexistent.md)\n"
        "```\n"
        "Inline `[cũng bỏ qua](missing_inline.md)`.\n",
        encoding="utf-8",
    )
    (bundle_dir / "other.md").write_text('<a id="sec-1"></a>\nOK\n', encoding="utf-8")

    assert mod.verify_okf_bundle_links(bundle_dir) is True


def test_cross_links_main_returns_nonzero_when_explicit_bundle_not_found(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bug 4.4: --bundle <missing> must return exit code 1, not silent 0."""
    mod = _load_script("verify_cross_links.py")
    (tmp_path / "01_vbpl").mkdir()
    monkeypatch.setattr(mod, "LEGAL_DOCS_DIR", tmp_path)
    monkeypatch.setattr(sys, "argv", ["verify_cross_links.py", "--bundle", "no_such_bundle"])
    assert mod.main() == 1


# ---------------------------------------------------------------------------
# hydrate_sources_from_vault.py tests
# ---------------------------------------------------------------------------


def test_vault_target_exact_basename_match_and_no_absolute_escape(tmp_path: Path) -> None:
    """Bug 4.5: vault_path ending with 'big_doc.pdf' must NOT match 'doc.pdf'; leading '/' must not escape."""
    mod = _load_script("hydrate_sources_from_vault.py")
    mount_dir = tmp_path / "gdrive_mount"
    (mount_dir / "CCBA_Legal_Vault").mkdir(parents=True)

    engine = mod.VaultHydrationEngine(root_dir=tmp_path)
    engine.local_vault_root = mount_dir / "CCBA_Legal_Vault"

    metadata = {
        "source_assets": {
            "pdf": {"vault_path": "CCBA_Legal_Vault/01_vbpl/slug_a/big_doc.pdf"},
            "docx": {"vault_path": "/CCBA_Legal_Vault/01_vbpl/slug_a/escape.docx"},
        }
    }

    # doc.pdf must NOT collide with big_doc.pdf!
    remote_target = engine.get_remote_target("01_vbpl", "slug_a", "doc.pdf", metadata)
    assert remote_target == "gdrive:CCBA_Legal_Vault/01_vbpl/slug_a/doc.pdf"
    local_target = engine.get_local_vault_file_path("01_vbpl", "slug_a", "doc.pdf", metadata)
    assert local_target == mount_dir / "CCBA_Legal_Vault" / "01_vbpl" / "slug_a" / "doc.pdf"

    # Leading '/' in vault_path must stay inside local_vault_root!
    escaped_check = engine.get_local_vault_file_path("01_vbpl", "slug_a", "escape.docx", metadata)
    assert escaped_check is not None
    assert escaped_check.is_relative_to(engine.local_vault_root)


def test_vault_push_detects_same_size_different_sha_and_reuploads(tmp_path: Path) -> None:
    """Bug 4.6: push_sources must compare SHA-256 (not just byte size) when local mount file exists."""
    mod = _load_script("hydrate_sources_from_vault.py")
    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "doc_push"
    (bundle_dir / "sources").mkdir(parents=True)
    src_pdf = bundle_dir / "sources" / "doc_push.pdf"
    src_pdf.write_bytes(b"AAAA-NEW-CONTENT")

    vault_root = tmp_path / "vault" / "CCBA_Legal_Vault"
    vault_file = vault_root / "01_vbpl" / "doc_push" / "doc_push.pdf"
    vault_file.parent.mkdir(parents=True)
    vault_file.write_bytes(b"BBBB-OLD-CONTENT")  # Same 16-byte size, different SHA!

    engine = mod.VaultHydrationEngine(root_dir=tmp_path)
    engine.rclone_bin = None
    engine.local_vault_root = vault_root

    assert engine.push_sources() is True
    assert vault_file.read_bytes() == b"AAAA-NEW-CONTENT"


def test_vault_hydrate_falls_back_to_rclone_on_corrupt_local_mount_and_respects_dry_run(
    tmp_path: Path,
) -> None:
    """Bug 4.7 & 4.9: Corrupt local mount file must not skip rclone fallback; dry_run must not write."""
    mod = _load_script("hydrate_sources_from_vault.py")
    good_bytes = b"%PDF-1.7 verified content"
    good_sha = hashlib.sha256(good_bytes).hexdigest()

    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "doc_hyd"
    bundle_dir.mkdir(parents=True)
    (bundle_dir / "metadata.yaml").write_text(
        f"source_assets:\n  pdf:\n    vault_path: CCBA_Legal_Vault/01_vbpl/doc_hyd/doc_hyd.pdf\n    sha256: {good_sha}\n",
        encoding="utf-8",
    )

    vault_root = tmp_path / "vault" / "CCBA_Legal_Vault"
    corrupt_vault = vault_root / "01_vbpl" / "doc_hyd" / "doc_hyd.pdf"
    corrupt_vault.parent.mkdir(parents=True)
    corrupt_vault.write_bytes(b"%PDF-1.7 CORRUPT")

    # 1. Dry-run must not create sources/ or write any file
    dry_engine = mod.VaultHydrationEngine(root_dir=tmp_path, dry_run=True)
    dry_engine.local_vault_root = vault_root
    dry_engine.rclone_bin = "fake_rclone"
    assert dry_engine.hydrate_all() is True
    assert not (bundle_dir / "sources").exists()

    # 2. Real hydrate: local mount is corrupt -> must fall back to rclone and succeed atomically!
    engine = mod.VaultHydrationEngine(root_dir=tmp_path, dry_run=False)
    engine.local_vault_root = vault_root
    engine.rclone_bin = "fake_rclone"

    def _fake_rclone(_src: str, dst: str) -> bool:
        Path(dst).write_bytes(good_bytes)
        return True

    engine.execute_rclone_copy = _fake_rclone  # type: ignore[method-assign]
    assert engine.hydrate_all() is True
    assert (bundle_dir / "sources" / "doc_hyd.pdf").read_bytes() == good_bytes


def test_vault_verify_and_hydrate_handle_null_yaml_and_nfd_vault_filenames(
    tmp_path: Path,
) -> None:
    """Bug 4.8 & 4.10: sha256: null / vault_path: null must not crash; NFD vault filename matches NFC metadata."""
    mod = _load_script("hydrate_sources_from_vault.py")
    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "doc_null"
    (bundle_dir / "sources").mkdir(parents=True)

    nfc_name = unicodedata.normalize("NFC", "tài_liệu.pdf")
    nfd_name = unicodedata.normalize("NFD", "tài_liệu.pdf")
    (bundle_dir / "sources" / nfc_name).write_bytes(b"pdf-data")

    (bundle_dir / "metadata.yaml").write_text(
        f"source_assets:\n"
        f"  draft:\n"
        f"    status: pending_acquisition\n"
        f"    sha256: null\n"
        f"    vault_path: null\n"
        f"  pdf:\n"
        f"    sha256: null\n"
        f"    vault_path: CCBA_Legal_Vault/01_vbpl/doc_null/{nfc_name}\n",
        encoding="utf-8",
    )

    # Create a real NFD file in a simulated local vault and verify get_remote_vault_files normalizes it to NFC
    nfd_vault_root = tmp_path / "vault_nfd" / "CCBA_Legal_Vault"
    nfd_vault_file = nfd_vault_root / "01_vbpl" / "doc_null" / nfd_name
    nfd_vault_file.parent.mkdir(parents=True)
    nfd_vault_file.write_bytes(b"pdf-data")

    engine = mod.VaultHydrationEngine(root_dir=tmp_path)
    engine.local_vault_root = nfd_vault_root
    # Populate cache via real get_remote_vault_files(), then test remote-cache lookup branch with local_vault_root=None
    cached = engine.get_remote_vault_files()
    assert f"ccba_legal_vault/01_vbpl/doc_null/{nfc_name}".lower() in cached
    engine.local_vault_root = None

    assert engine.verify_sources() is True
    assert engine.hydrate_all() is True
    assert not (bundle_dir / "sources" / "None").exists()


def test_cross_links_handles_parens_percent_encoding_uppercase_scheme_and_double_backticks(
    tmp_path: Path,
) -> None:
    """Seam 4 adversarial: Nested parens in href, percent-encoded Vietnamese path/anchor, HTTPS://, and double-backtick inline code."""
    mod = _load_script("verify_cross_links.py")
    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "doc_links"
    bundle_dir.mkdir(parents=True)

    (bundle_dir / "mau_01_(sua_doi).md").write_text("# Mẫu 01\n", encoding="utf-8")
    (bundle_dir / "phụ_lục.md").write_text('<a id="điều-16đ"></a>\n# Phụ lục\n', encoding="utf-8")
    (bundle_dir / "doc_links.md").write_text(
        "[Mẫu](mau_01_(sua_doi).md)\n"
        "[Phụ lục](ph%E1%BB%A5_l%E1%BB%A5c.md#%C4%91i%E1%BB%81u-16%C4%91)\n"
        "[External](HTTPS://example.com/path)\n"
        "Inline double backtick: `` `code` [fake](missing.md) ``\n",
        encoding="utf-8",
    )

    assert mod.verify_okf_bundle_links(bundle_dir) is True


def test_cross_links_rejects_empty_target_and_ignores_anchors_inside_code_fences(
    tmp_path: Path,
) -> None:
    """Seam 4 adversarial: Empty link [x]() must fail; <a id> inside fenced code block must not count as real anchor."""
    mod = _load_script("verify_cross_links.py")

    b_empty = tmp_path / "legal_docs" / "01_vbpl" / "doc_empty_href"
    b_empty.mkdir(parents=True)
    (b_empty / "doc_empty_href.md").write_text("[Broken](   )\n", encoding="utf-8")
    assert mod.verify_okf_bundle_links(b_empty) is False

    b_fence_anc = tmp_path / "legal_docs" / "01_vbpl" / "doc_fence_anc"
    b_fence_anc.mkdir(parents=True)
    (b_fence_anc / "doc_fence_anc.md").write_text(
        "```html\n<a id=\"only-in-code\"></a>\n```\n"
        "[Jump](#only-in-code)\n",
        encoding="utf-8",
    )
    assert mod.verify_okf_bundle_links(b_fence_anc) is False


def test_vault_hydrate_rejects_zero_byte_download_and_dotdot_vault_path_traversal(
    tmp_path: Path,
) -> None:
    """Seam 4 adversarial: 0-byte staged download (when expected_sha empty) must fail; '..' vault_path must be rejected."""
    mod = _load_script("hydrate_sources_from_vault.py")
    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "doc_zero"
    bundle_dir.mkdir(parents=True)
    (bundle_dir / "metadata.yaml").write_text(
        "source_assets:\n"
        "  pdf:\n"
        "    vault_path: CCBA_Legal_Vault/01_vbpl/doc_zero/doc_zero.pdf\n"
        "    sha256: ''\n"
        "  evil:\n"
        "    vault_path: CCBA_Legal_Vault/01_vbpl/doc_zero/..\n"
        "    sha256: ''\n",
        encoding="utf-8",
    )

    engine = mod.VaultHydrationEngine(root_dir=tmp_path)
    engine.local_vault_root = None
    engine.rclone_bin = "fake_rclone"
    # Fake rclone succeeds without writing any bytes to the pre-created 0-byte temp file
    engine.execute_rclone_copy = lambda _src, _dst: True  # type: ignore[method-assign]

    assert engine.hydrate_all() is False
    assert not (bundle_dir / "sources" / "doc_zero.pdf").exists()

    # get_remote_target must reject '..' traversal in metadata vault_path and fall back safely
    safe_target = engine.get_remote_target(
        "01_vbpl",
        "doc_zero",
        "evil.pdf",
        {"source_assets": {"pdf": {"vault_path": "../../outside/evil.pdf"}}},
    )
    assert ".." not in safe_target
    assert safe_target.endswith("CCBA_Legal_Vault/01_vbpl/doc_zero/evil.pdf")


def test_vault_push_and_verify_detect_stale_nfd_and_corrupt_local_mount_files(
    tmp_path: Path,
) -> None:
    """Seam 4 adversarial: push_sources must not skip upload via NFD cache match when local mount is stale; verify_sources must check local vault SHA."""
    mod = _load_script("hydrate_sources_from_vault.py")
    nfc_name = unicodedata.normalize("NFC", "văn_bản.pdf")
    nfd_name = unicodedata.normalize("NFD", "văn_bản.pdf")

    bundle_dir = tmp_path / "legal_docs" / "01_vbpl" / "doc_nfd_push"
    (bundle_dir / "sources").mkdir(parents=True)
    new_bytes = b"%PDF-1.7 NEW-GOOD-CONTENT"
    new_sha = hashlib.sha256(new_bytes).hexdigest()
    (bundle_dir / "sources" / nfc_name).write_bytes(new_bytes)
    (bundle_dir / "metadata.yaml").write_text(
        f"source_assets:\n  pdf:\n    vault_path: CCBA_Legal_Vault/01_vbpl/doc_nfd_push/{nfc_name}\n    sha256: {new_sha}\n",
        encoding="utf-8",
    )

    # Vault mount has an NFD file with STALE/CORRUPT content
    vault_root = tmp_path / "vault" / "CCBA_Legal_Vault"
    nfd_vault_file = vault_root / "01_vbpl" / "doc_nfd_push" / nfd_name
    nfd_vault_file.parent.mkdir(parents=True)
    nfd_vault_file.write_bytes(b"%PDF-1.7 STALE-CORRUPT-DATA")

    # 1. push_sources must NOT silently skip upload just because NFD file normalized into remote_vault_files!
    push_engine = mod.VaultHydrationEngine(root_dir=tmp_path)
    push_engine.rclone_bin = None
    push_engine.local_vault_root = vault_root
    assert push_engine.push_sources() is True
    nfc_vault_file = vault_root / "01_vbpl" / "doc_nfd_push" / nfc_name
    assert nfc_vault_file.exists()
    assert nfc_vault_file.read_bytes() == new_bytes

    # 2. Now corrupt the local vault file and verify that verify_sources() catches the Vault SHA mismatch!
    nfc_vault_file.write_bytes(b"%PDF-1.7 CORRUPTED-IN-VAULT")
    verify_engine = mod.VaultHydrationEngine(root_dir=tmp_path)
    verify_engine.rclone_bin = None
    verify_engine.local_vault_root = vault_root
    assert verify_engine.verify_sources() is False


def test_vault_verify_sources_rejects_traversal_dir_and_does_not_double_count_sha_mismatch(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Seam 4 adversarial: verify_sources must reject '..' vault_path without IsADirectoryError and not double-count SHA mismatch as Missing in Vault."""
    mod = _load_script("hydrate_sources_from_vault.py")
    vault_root = tmp_path / "vault" / "CCBA_Legal_Vault"

    # Case 1: Traversal vault_path ending in '..' must not crash with IsADirectoryError
    b1 = tmp_path / "legal_docs" / "01_vbpl" / "doc_trav"
    (b1 / "sources").mkdir(parents=True)
    (b1 / "metadata.yaml").write_text(
        "source_assets:\n  pdf:\n    vault_path: CCBA_Legal_Vault/01_vbpl/doc_trav/..\n    sha256: deadbeef\n",
        encoding="utf-8",
    )
    eng1 = mod.VaultHydrationEngine(root_dir=tmp_path, bundle="doc_trav")
    eng1.local_vault_root = vault_root
    eng1.rclone_bin = None
    assert eng1.verify_sources() is False

    # Case 2: Existing local vault file with corrupt SHA must count as mismatch ONLY, not Missing in Vault
    b2 = tmp_path / "legal_docs" / "01_vbpl" / "doc_corrupt"
    (b2 / "sources").mkdir(parents=True)
    good = b"%PDF-1.7 VALID"
    good_sha = hashlib.sha256(good).hexdigest()
    (b2 / "sources" / "doc_corrupt.pdf").write_bytes(good)
    (vault_root / "01_vbpl" / "doc_corrupt").mkdir(parents=True)
    (vault_root / "01_vbpl" / "doc_corrupt" / "doc_corrupt.pdf").write_bytes(b"%PDF-1.7 CORRUPT")
    (b2 / "metadata.yaml").write_text(
        f"source_assets:\n  pdf:\n    vault_path: CCBA_Legal_Vault/01_vbpl/doc_corrupt/doc_corrupt.pdf\n    sha256: {good_sha}\n",
        encoding="utf-8",
    )
    capsys.readouterr()
    eng2 = mod.VaultHydrationEngine(root_dir=tmp_path, bundle="doc_corrupt")
    eng2.local_vault_root = vault_root
    eng2.rclone_bin = None
    assert eng2.verify_sources() is False
    out = capsys.readouterr().out
    assert "Missing in Vault             : 0" in out
    assert "SHA-256 Mismatches           : 1" in out
    assert "❌ Missing in Vault" not in out


def test_verify_cross_links_rejects_empty_bundle_flag(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Seam 4 adversarial: Explicit empty --bundle '' must fail (exit 1), not match all bundles."""
    mod = _load_script("verify_cross_links.py")
    bdir = tmp_path / "legal_docs" / "01_vbpl" / "doc_a"
    bdir.mkdir(parents=True)
    (bdir / "doc_a.md").write_text("# Doc A\n", encoding="utf-8")

    assert mod.discover_bundles(tmp_path / "legal_docs", filter_name="") == []
    monkeypatch.setattr(mod, "LEGAL_DOCS_DIR", tmp_path / "legal_docs")
    monkeypatch.setattr(sys, "argv", ["verify_cross_links.py", "--bundle", ""])
    assert mod.main() == 1


