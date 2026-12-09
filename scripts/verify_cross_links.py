"""CCBA Legal Knowledge Spoke Exhaustive Cross-Links & Anchor Verifier.

Validates:
1. All internal anchor links (#muc-xxx, #phu-luc-xxx) in Core & Modular Annex documents.
2. All inter-document cross links between Core and Annexes / Tables.
3. All source archive cross references.
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple
from urllib.parse import unquote
import yaml

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
LEGAL_DOCS_DIR = ROOT_DIR / "legal_docs"


def _strip_code_spans(text: str) -> str:
    """Remove fenced code blocks and inline code spans before scanning Markdown links/anchors."""
    stripped = re.sub(r"```[\s\S]*?```", "", text)
    stripped = re.sub(r"~~~[\s\S]*?~~~", "", stripped)
    return re.sub(r"(`+)[^\n]*?\1", "", stripped)


def _extract_target_href(raw_target: str) -> str:
    """Extract href from a Markdown link target, stripping optional title and angle brackets."""
    target = raw_target.strip()
    if target.startswith("<") and ">" in target:
        return target[1 : target.index(">")].strip()
    m = re.match(r'^(\S+)\s+(?:"[^"]*"|\'[^\']*\')\s*$', target)
    if m:
        return m.group(1)
    return target


def _check_local_anchor(
    anchor: str,
    rel_key: str,
    file_anchors: Dict[str, Set[str]],
) -> bool:
    """Checks if anchor exists in current file or any file in bundle."""
    norm_anchor = unicodedata.normalize("NFC", anchor)
    if norm_anchor in file_anchors.get(rel_key, set()):
        return True
    return any(norm_anchor in anc_set for anc_set in file_anchors.values())


def _is_valid_gitignored_source_link(
    target_rel_path: str,
    target_file_path: Path,
    bundle_dir: Path,
) -> bool:
    """Validate gitignored binary or sources/ link against bundle metadata.yaml (RULE-5.7)."""
    meta_file = bundle_dir / "metadata.yaml"
    if not meta_file.exists():
        return False
    try:
        loaded = yaml.safe_load(meta_file.read_text(encoding="utf-8")) or {}
        b_meta: Dict[str, Any] = loaded if isinstance(loaded, dict) else {}
    except (OSError, yaml.YAMLError):
        b_meta = {}

    sources_resolved = (bundle_dir / "sources").resolve()
    if target_file_path == sources_resolved:
        return True

    if target_file_path.parent != sources_resolved:
        return False

    target_name = unicodedata.normalize("NFC", target_file_path.name)
    lower_name = target_name.lower()
    if lower_name.endswith(".pdf"):
        pdf_names = {
            unicodedata.normalize("NFC", Path(str(b_meta.get(k))).name)
            for k in ("pdf_path", "raw_scan_pdf")
            if b_meta.get(k)
        } or {unicodedata.normalize("NFC", f"{bundle_dir.name}.pdf")}
        return target_name in pdf_names

    if lower_name.endswith((".docx", ".doc")):
        docx_names = (
            {unicodedata.normalize("NFC", Path(str(b_meta.get("source_file"))).name)}
            if b_meta.get("source_file")
            else {unicodedata.normalize("NFC", f"{bundle_dir.name}.docx")}
        )
        docx_names.add(unicodedata.normalize("NFC", f"{bundle_dir.name}.docx"))
        return target_name in docx_names

    return False


def _check_relative_link(
    target_clean: str,
    rel_key: str,
    bundle_dir: Path,
    file_anchors: Dict[str, Set[str]],
) -> tuple[bool, str]:
    """Validates relative file link and optional anchor target."""
    parts = target_clean.split("#", 1)
    raw_rel_path = parts[0].strip()
    if not raw_rel_path:
        return False, "Liên kết đích rỗng"
    target_rel_path = unquote(raw_rel_path)
    target_anchor = (
        unicodedata.normalize("NFC", unquote(parts[1]))
        if len(parts) > 1 and parts[1]
        else None
    )

    resolved_bundle_dir = bundle_dir.resolve()
    current_dir = (resolved_bundle_dir / rel_key).parent
    target_file_path = (current_dir / target_rel_path).resolve()
    if not target_file_path.exists() and raw_rel_path != target_rel_path:
        raw_candidate = (current_dir / raw_rel_path).resolve()
        if raw_candidate.exists():
            target_file_path = raw_candidate

    if not target_file_path.exists():
        # Fallback check in bundle's sources/ directory for binary assets (ADR 0036)
        sources_candidate = (resolved_bundle_dir / "sources" / Path(target_rel_path).name).resolve()
        if (
            target_file_path.parent == (resolved_bundle_dir / "sources").resolve()
            and sources_candidate.exists()
        ):
            target_file_path = sources_candidate
        elif _is_valid_gitignored_source_link(
            target_rel_path, target_file_path, resolved_bundle_dir
        ):
            return True, ""
        else:
            return False, f"Tệp tin đích '{target_rel_path}' không tồn tại"

    if target_anchor:
        target_rel_key = (
            str(target_file_path.relative_to(resolved_bundle_dir)).replace("\\", "/")
            if target_file_path.is_relative_to(resolved_bundle_dir)
            else None
        )
        if target_rel_key and target_rel_key in file_anchors:
            if target_anchor not in file_anchors[target_rel_key]:
                return False, f"Thẻ neo '#{target_anchor}' không tồn tại trong {target_rel_key}"

    return True, ""


def verify_okf_bundle_links(bundle_dir: Path) -> bool:
    """Verify all anchors and markdown links across all files in an OKF bundle."""
    if not bundle_dir.exists():
        print(f"⚠️ Bundle {bundle_dir.name} not found, skipping.")
        return True

    print("\n=================================================================")
    print(f"       KIỂM TRA LIÊN KẾT GÓI: {bundle_dir.name}                  ")
    print("=================================================================")

    md_files = sorted(bundle_dir.rglob("*.md"))
    file_anchors: Dict[str, Set[str]] = {}
    file_contents: Dict[str, str] = {}

    total_anchors = 0
    for md_f in md_files:
        rel_key = str(md_f.relative_to(bundle_dir)).replace("\\", "/")
        try:
            text = md_f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        clean_for_anchors = _strip_code_spans(text)
        anchors = {
            unicodedata.normalize("NFC", m.group(2))
            for m in re.finditer(
                r'<a\s+[^>]*?(?:id|name)=(["\'])([^"\']+)\1',
                clean_for_anchors,
                re.IGNORECASE,
            )
        }
        file_anchors[rel_key] = anchors
        file_contents[rel_key] = text
        total_anchors += len(anchors)

    print(f"Tổng số tệp Markdown kiểm tra   : {len(md_files)}")
    print(f"Tổng số thẻ neo ghi nhận        : {total_anchors}")

    total_links, valid_links = 0, 0
    broken_links: List[Tuple[str, str, str, str]] = []

    for rel_key, text in file_contents.items():
        scan_text = _strip_code_spans(text)
        for link_text, target in re.findall(
            r"\[([^\]]+)\]\(([^()\n]*(?:\([^()\n]*\)[^()\n]*)*)\)", scan_text
        ):
            total_links += 1
            target_clean = _extract_target_href(target)
            if not target_clean:
                broken_links.append((rel_key, link_text, target, "Liên kết đích rỗng"))
                continue
            if target_clean.lower().startswith(("http://", "https://", "mailto:")):
                valid_links += 1
                continue

            if target_clean.startswith("#"):
                anchor = unicodedata.normalize("NFC", unquote(target_clean[1:]))
                if _check_local_anchor(anchor, rel_key, file_anchors):
                    valid_links += 1
                else:
                    broken_links.append((rel_key, link_text, target, f"Thẻ neo '#{anchor}' không tồn tại trong tệp"))
            else:
                ok, reason = _check_relative_link(target_clean, rel_key, bundle_dir, file_anchors)
                if ok:
                    valid_links += 1
                else:
                    broken_links.append((rel_key, link_text, target, reason))

    print(f"✅ Liên kết HỢP LỆ                      : {valid_links} / {total_links}")
    if broken_links:
        print(f"❌ Liên kết BỊ HỎNG                     : {len(broken_links)}")
        for f, t, tg, r in broken_links:
            print(f"   ❌ [{f}] -> [{t}]({tg}): {r}")

    return len(broken_links) == 0


def discover_bundles(root_legal_docs: Path, filter_name: str | None = None) -> list[Path]:
    """Find all OKF bundle directories across 01_vbpl, 02_qcvn, and 03_tcvn."""
    clean_filter: str | None = None
    if filter_name is not None:
        clean_filter = filter_name.strip()
        if not clean_filter:
            return []

    bundles: list[Path] = []
    for cat in ["01_vbpl", "02_qcvn", "03_tcvn"]:
        cat_dir = root_legal_docs / cat
        if not cat_dir.exists():
            continue
        for child in sorted(cat_dir.iterdir()):
            if child.is_dir() and not child.name.startswith("."):
                if clean_filter is not None and clean_filter not in child.name:
                    continue
                bundles.append(child)
    return bundles


def main() -> int:
    """CLI dispatcher to verify links across bundles."""
    parser = argparse.ArgumentParser(description="CCBA Exhaustive Cross-Links & Anchor Verifier")
    parser.add_argument("-b", "--bundle", type=str, default=None, help="Filter by specific bundle name")
    args = parser.parse_args()

    print("=================================================================")
    print("   CCBA EXHAUSTIVE CROSS-LINKS & ANCHOR VERIFICATION GATE        ")
    print("=================================================================")

    bundles = discover_bundles(LEGAL_DOCS_DIR, filter_name=args.bundle)
    if not bundles:
        print("⚠️ Không tìm thấy gói văn bản nào để kiểm tra.")
        return 1 if args.bundle is not None else 0

    print(f"Đã phát hiện {len(bundles)} gói văn bản tri thức.")
    all_passed = True
    for bundle in bundles:
        passed = verify_okf_bundle_links(bundle)
        if not passed:
            all_passed = False

    print("\n-----------------------------------------------------------------")
    if all_passed:
        print("🎉 TẤT CẢ LIÊN KẾT TRÊN TOÀN BỘ KHO TRI THỨC ĐỀU CHÍNH XÁC NƠI ĐÍCH 100%!")
        print("=================================================================")
        return 0
    else:
        print("❌ PHÁT HIỆN LIÊN KẾT BỊ HỎNG TRONG SPOKE!")
        print("=================================================================")
        return 1


if __name__ == "__main__":
    sys.exit(main())

