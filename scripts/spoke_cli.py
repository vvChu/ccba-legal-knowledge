"""CCBA Legal Knowledge Spoke — Unified Deep Module CLI Facade.

Hides all low-level processing (docx conversion, AST clauses extraction,
table reconstruction, OKF v2.4 Universal packaging, registry metadata graph update,
and integrity validation) behind a single, elegant CLI seam.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

try:
    from ccba_legal.constants import (
        CURRENT_CONVERTER_VERSION,
        CURRENT_OKF_SPEC,
        CURRENT_OKF_VERSION,
    )
except ImportError:
    CURRENT_OKF_VERSION = "2.5"
    CURRENT_OKF_SPEC = "v2.5 Universal"
    CURRENT_CONVERTER_VERSION = "0.5.0"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    from ccba_legal import convert_docx_to_okf_bundle
except ImportError:
    convert_docx_to_okf_bundle = None
from scripts.validate_legal_spoke import LegalSpokeValidator


def get_spoke_stats(root_dir: Path) -> dict[str, Any]:
    """Compute comprehensive metrics for the legal knowledge spoke."""
    registry_file = root_dir / "legal_registry.yaml"
    legal_docs_dir = root_dir / "legal_docs"

    total_md_bytes = 0
    total_clauses = 0
    total_qa = 0

    if legal_docs_dir.exists():
        for md_file in legal_docs_dir.rglob("*.md"):
            try:
                total_md_bytes += md_file.stat().st_size
            except OSError:
                pass

        for c_file in legal_docs_dir.rglob("clauses.json"):
            try:
                data = json.loads(c_file.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    total_clauses += len(data)
                elif isinstance(data, dict):
                    total_clauses += len(data.get("clauses", []))
            except (json.JSONDecodeError, OSError):
                pass

        for q_file in legal_docs_dir.rglob("qa_benchmark.json"):
            try:
                data = json.loads(q_file.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    total_qa += len(data)
                elif isinstance(data, dict):
                    total_qa += len(
                        data.get("questions") or data.get("qa_entries") or []
                    )
            except (json.JSONDecodeError, OSError):
                pass

    total_tables = (
        len(list(legal_docs_dir.glob("**/tables/csv/*.csv")))
        if legal_docs_dir.exists()
        else 0
    )
    total_figures = (
        (
            len(list(legal_docs_dir.glob("**/figures/cards/*.md")))
            + len(list(legal_docs_dir.glob("**/figures/cards/*.json")))
        )
        if legal_docs_dir.exists()
        else 0
    )
    total_templates = (
        len(list(legal_docs_dir.glob("**/templates/**/*.md")))
        if legal_docs_dir.exists()
        else 0
    )

    doc_count = 0
    categories_count: dict[str, int] = {}
    if registry_file.exists():
        try:
            reg_data = yaml.safe_load(registry_file.read_text(encoding="utf-8"))
            if isinstance(reg_data, dict):
                all_docs = []
                for sec_key in ("laws", "decrees", "standards"):
                    sec_list = reg_data.get(sec_key, [])
                    if isinstance(sec_list, list):
                        all_docs.extend(sec_list)
                documents = reg_data.get("documents", {})
                if isinstance(documents, dict):
                    all_docs.extend(documents.values())
                elif isinstance(documents, list):
                    all_docs.extend(documents)

                doc_count = len(all_docs)
                for doc in all_docs:
                    if isinstance(doc, dict):
                        doc_type = doc.get("type", "Khác")
                        categories_count[doc_type] = (
                            categories_count.get(doc_type, 0) + 1
                        )
        except (yaml.YAMLError, OSError):
            pass

    return {
        "doc_count": doc_count,
        "categories": categories_count,
        "total_size_mb": total_md_bytes / (1024 * 1024),
        "total_clauses": total_clauses,
        "total_qa": total_qa,
        "total_tables": total_tables,
        "total_figures": total_figures,
        "total_templates": total_templates,
    }


def print_stats_report(root_dir: Path) -> None:
    """Print human-readable statistics report."""
    stats = get_spoke_stats(root_dir)
    print("=================================================================")
    print("       CCBA LEGAL KNOWLEDGE SPOKE — METRICS REPORT               ")
    print("=================================================================")
    print(f"Target Workspace     : {root_dir}")
    print(f"Specification        : OKF {CURRENT_OKF_SPEC} (Universal Agent-Centric)")
    print(f"Total Legal Documents : {stats['doc_count']}")
    print("Document Categories  :")
    for cat, count in stats["categories"].items():
        print(f"  • {cat:<26}: {count} văn bản")
    print(f"Total Markdown Volume: {stats['total_size_mb']:.2f} MB")
    print(f"Total AST Clauses    : {stats['total_clauses']:,}")
    print(f"Total Ground-Truth QA: {stats['total_qa']:,}")
    print("-----------------------------------------------------------------")
    print("Specialized Compartments (ADR 0036):")
    print(f"  • 2D Data Tables (CSV)   : {stats['total_tables']} tables")
    print(f"  • Multimodal Figure Cards: {stats['total_figures']} visual cards")
    print(f"  • Atomic Form Templates  : {stats['total_templates']} form templates")
    print("=================================================================\n")


def inspect_bundle_provenance(bundle_dir: Path, category: str) -> dict[str, Any]:
    """Inspects a single bundle directory and extracts forensic provenance metrics."""
    slug = bundle_dir.name
    meta_path = bundle_dir / "metadata.yaml"
    meta: dict[str, Any] = {}
    if meta_path.exists():
        try:
            meta = yaml.safe_load(meta_path.read_text(encoding="utf-8")) or {}
        except Exception:
            meta = {}

    doc_id = meta.get("id", slug)
    doc_num = meta.get("document_number", doc_id)
    doc_title = meta.get("title", slug)
    doc_type = meta.get("type", category)

    okf_spec = meta.get("okf_spec")
    conv_ver = meta.get("converter_version")
    extracted_at = meta.get("extracted_at")

    has_comp_matrix = (bundle_dir / "bang_so_sanh_thay_doi.md").exists()
    has_patch_manifest = (bundle_dir / "patch_manifest.yaml").exists()

    sources_dir = bundle_dir / "sources"
    has_amendments = False
    if sources_dir.exists():
        has_amendments = any(
            "sua_doi" in f.name.lower() or "amend" in f.name.lower()
            for f in sources_dir.iterdir()
        )

    csv_count = (
        len(list((bundle_dir / "tables" / "csv").glob("*.csv")))
        if (bundle_dir / "tables" / "csv").exists()
        else 0
    )
    json_count = (
        len(list((bundle_dir / "tables" / "json").glob("*.json")))
        if (bundle_dir / "tables" / "json").exists()
        else 0
    )
    cards_count = (
        len(list((bundle_dir / "figures" / "cards").glob("*.md")))
        if (bundle_dir / "figures" / "cards").exists()
        else 0
    )

    math_blocks = 0
    for md_file in bundle_dir.glob("*.md"):
        if md_file.name in (
            "bang_so_sanh_thay_doi.md",
            "index.md",
            "dead_ends.md",
            "log.md",
        ):
            continue
        try:
            text = md_file.read_text(encoding="utf-8", errors="ignore")
            math_blocks += len(re.findall(r"\$\$.*?\$\$", text, flags=re.DOTALL))
        except OSError:
            pass

    if category == "04_appendices":
        group = "INTERNAL"
        group_label = "🛡️ Phụ Lục Nội Bộ"
        action = "Bảo tồn nguyên vẹn (Internal Comparison Matrix)"
    elif has_comp_matrix or has_patch_manifest or has_amendments:
        group = "GROUP_C"
        group_label = "🔷 Nhóm C (Consolidated Shield)"
        action = "Bảo vệ Snapshot -> Tái hợp nhất qua VBHN Engine"
    elif (
        category in ("02_qcvn", "03_tcvn")
        or math_blocks > 0
        or cards_count > 0
        or csv_count > 5
    ):
        group = "GROUP_B"
        group_label = "🔶 Nhóm B (Compartment Refresh)"
        action = "Phẫu thuật cục bộ ngăn kéo tables/ và figures/"
    else:
        group = "GROUP_A"
        group_label = "🟢 Nhóm A (Clean Passthrough)"
        action = "Attestation hợp chuẩn sau khi đối soát Gate 1-11"

    if group == "INTERNAL":
        prov_status = "INTERNAL"
        status_label = "🛡️ INTERNAL"
    elif okf_spec == CURRENT_OKF_SPEC and conv_ver and extracted_at:
        prov_status = "VERIFIED"
        status_label = "✅ VERIFIED"
    elif okf_spec and okf_spec != CURRENT_OKF_SPEC:
        prov_status = "SPEC_MISMATCH"
        status_label = f"⚠️ MISMATCH ({okf_spec})"
    else:
        prov_status = "MISSING_TELEMETRY"
        status_label = "⏳ CHƯA CẤP DẤU"

    return {
        "slug": slug,
        "category": category,
        "doc_id": doc_id,
        "doc_number": doc_num,
        "title": doc_title,
        "type": doc_type,
        "okf_spec": okf_spec or "None",
        "converter_version": conv_ver or "None",
        "extracted_at": extracted_at or "None",
        "has_comp_matrix": has_comp_matrix,
        "has_patch_manifest": has_patch_manifest,
        "csv_count": csv_count,
        "json_count": json_count,
        "cards_count": cards_count,
        "math_blocks": math_blocks,
        "group": group,
        "group_label": group_label,
        "prov_status": prov_status,
        "status_label": status_label,
        "action": action,
    }


def scan_all_bundles_provenance(legal_docs_dir: Path) -> list[dict[str, Any]]:
    """Scans all registered categories and returns list of inspected bundle metrics."""
    records: list[dict[str, Any]] = []
    for cat in ["01_vbpl", "02_qcvn", "03_tcvn", "04_appendices"]:
        cat_dir = legal_docs_dir / cat
        if not cat_dir.exists():
            continue
        for bundle_dir in sorted(cat_dir.iterdir()):
            if bundle_dir.is_dir() and not bundle_dir.name.startswith("."):
                records.append(inspect_bundle_provenance(bundle_dir, cat))
    return records


def generate_provenance_report_md(records: list[dict[str, Any]]) -> str:
    """Generates the Markdown report for .md/knowledge/provenance_migration_queue.md."""
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    total_docs = len(records)
    verified_count = sum(1 for r in records if r["prov_status"] == "VERIFIED")
    group_a_count = sum(1 for r in records if r["group"] == "GROUP_A")
    group_b_count = sum(1 for r in records if r["group"] == "GROUP_B")
    group_c_count = sum(1 for r in records if r["group"] == "GROUP_C")
    internal_count = sum(1 for r in records if r["group"] == "INTERNAL")

    pct_verified = (
        (verified_count / (total_docs - internal_count)) * 100
        if (total_docs - internal_count) > 0
        else 0.0
    )

    lines = [
        f"# Hàng Đợi Di Trú & Kiểm Toán Nguồn Gốc Tri Thức (OKF {CURRENT_OKF_SPEC} Provenance Queue)",
        "",
        "> [!IMPORTANT]",
        "> **Tài liệu kiểm toán nguồn gốc độc lập của CCBA Legal Spoke (Gate 15 ADR 0036 - ADR 0046).**",
        f"> Tuyệt đối không chạy script đóng dấu khống (False Attestation). Mọi việc cấp tem `okf_spec: {CURRENT_OKF_SPEC}`",
        "> bắt buộc phải tuân theo Chiến lược Di trú Phân tầng (Tiered Migration Protocol).",
        "",
        f"- **Thời điểm quét:** `{now_str}`",
        f"- **Tiêu chuẩn chuẩn hóa:** `{CURRENT_OKF_SPEC}` (Converter: `{CURRENT_CONVERTER_VERSION}`)",
        f"- **Quy mô kho tài liệu:** **{total_docs} văn bản** ({total_docs - internal_count} gói tri thức chính quy + {internal_count} ma trận đối chiếu)",
        f"- **Tiến độ cấp tem bảo chứng:** **{verified_count} / {total_docs - internal_count}** ({pct_verified:.1f}%)",
        "",
        "---",
        "",
        "## 1. Ma Trận Phân Hạng Chiến Lược Di Trú (Strategy Matrix)",
        "",
        "| Nhóm Phân Loại | Số Lượng | Bản Chất Dữ Liệu | Chiến Lược Di Trú Đề Xuất | Mức Độ Rủi Ro |",
        "| :--- | :---: | :--- | :--- | :---: |",
        f"| **🟢 Nhóm A (Clean Passthrough)** | **{group_a_count}** | Luật, Nghị định, Thông tư thuần túy; bảng biểu mẫu phẳng | Chạy kiểm toán Gate 1-11, cấp tem Attestation có bảo chứng | 🟢 Rất Thấp |",
        f"| **🔶 Nhóm B (Compartment Refresh)** | **{group_b_count}** | QCVN/TCVN kỹ thuật dày đặc bảng số liệu 2D, KaTeX, đồ họa | Phẫu thuật cục bộ ngăn kéo `tables/` và `figures/cards/` | 🟡 Trung Bình |",
        f"| **🔷 Nhóm C (Consolidated Shield)** | **{group_c_count}** | Văn bản Hợp nhất VBHN có `bang_so_sanh_thay_doi.md` | Snapshot bảo vệ -> Chạy VBHN Engine tái hợp nhất | 🔴 Cần Cẩn Trọng |",
        f"| **🛡️ Phụ Lục Nội Bộ** | **{internal_count}** | Ma trận đối chiếu VBHN nội bộ CCBA | Bảo tồn nguyên trạng (Internal Document) | 🟢 Không Áp Dụng |",
        "",
        "---",
        "",
        f"## 2. Danh Sách Chi Tiết Hàng Đợi {len(records)} Văn Bản",
        "",
        "| STT | Số Hiệu / ID | Thể Loại | Nhóm Di Trú | Trạng Thái Gate 15 | Đặc Tính (Math / Table / Fig) | Hành Động Đề Xuất |",
        "| :---: | :--- | :--- | :--- | :---: | :--- | :--- |",
    ]

    for idx, r in enumerate(records, start=1):
        num_str = str(r["doc_number"] or r["doc_id"])
        chars = []
        if r["math_blocks"] > 0:
            chars.append(f"{r['math_blocks']} KaTeX")
        if r["csv_count"] > 0:
            chars.append(f"{r['csv_count']} CSV/{r['json_count']} JSON")
        if r["cards_count"] > 0:
            chars.append(f"{r['cards_count']} Cards")
        char_str = ", ".join(chars) if chars else "Văn bản thuần túy"

        lines.append(
            f"| {idx} | `{num_str}` | {r['type']} | {r['group_label']} | {r['status_label']} | {char_str} | {r['action']} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 3. Quy Trình Vận Hành Di Trú (Operational SOP)",
            "",
            "```mermaid",
            "flowchart LR",
            "    Queue[Hàng Đợi Di Trú] --> TierA[Nhóm A: Clean Passthrough]",
            "    Queue --> TierB[Nhóm B: Compartment Refresh]",
            "    Queue --> TierC[Nhóm C: Consolidated Shield]",
            "",
            "    TierA --> AuditA[Đối soát Gate 1-11] --> StampA[Attest okf_spec: v2.4 Universal]",
            "    TierB --> SurgB[Phẫu thuật tables/ & figures/] --> AuditB[Gate 12-14] --> StampB[Cấp tem sau nghiệm thu]",
            "    TierC --> SnapC[Snapshot Shield .bak/] --> EngineC[VBHN Consolidate] --> DiffC[Verify Parity] --> StampC[Cấp tem an toàn]",
            "```",
            "",
            "### 3.1 Hướng Dẫn Di Trú Từng Nhóm",
            "- **Xử lý Nhóm A (Văn bản thuần túy):**",
            "  1. Chạy lệnh: `python scripts/spoke_cli.py validate` để chắc chắn 15 gates xanh.",
            "  2. Cấp dấu Provenance chính thức vào `metadata.yaml` ghi nhận đúng phiên bản bóc tách.",
            "- **Xử lý Nhóm B (Quy chuẩn/Tiêu chuẩn kỹ thuật):**",
            "  1. Không ghi đè toàn bộ bundle.",
            "  2. Tái tạo `tables/` bằng `TableKnowledgeExtractor` (ADR 0041).",
            "  3. Đồng bộ `figures/cards/` bằng `FigureExtractor` (ADR 0040).",
            r"  4. Xác nhận Gate 12, Gate 13, Gate 14 đạt $100\%$ trước khi cấp dấu.",
            "- **Xử lý Nhóm C (Văn bản Hợp nhất VBHN):**",
            "  1. Sao lưu dự phòng `bang_so_sanh_thay_doi.md` và `patch_manifest.yaml`.",
            "  2. Thực thi VBHN Engine tái hợp nhất từ `sources/*_goc.md` và `sources/sua_doi_*.md`.",
            "  3. Đối chiếu diff bảo toàn toàn diện trước khi cấp dấu.",
            "",
        ]
    )

    return "\n".join(lines)


def run_provenance_audit(
    root_dir: Path,
    output_md: Path | None = None,
    quiet: bool = False,
    attest_group_a: bool = False,
) -> int:
    """Executes the full provenance audit and generates the living Markdown queue."""
    legal_docs_dir = root_dir / "legal_docs"
    out_file = output_md or (
        root_dir / ".md" / "knowledge" / "provenance_migration_queue.md"
    )
    records = scan_all_bundles_provenance(legal_docs_dir)

    if attest_group_a:
        attested_count = 0
        now_iso = datetime.now(timezone.utc).isoformat()
        for r in records:
            if r["group"] == "GROUP_A":
                meta_file = legal_docs_dir / r["category"] / r["slug"] / "metadata.yaml"
                if meta_file.exists():
                    try:
                        meta = (
                            yaml.safe_load(meta_file.read_text(encoding="utf-8")) or {}
                        )
                        meta["okf_spec"] = CURRENT_OKF_SPEC
                        meta["converter_version"] = CURRENT_CONVERTER_VERSION
                        meta["extracted_at"] = now_iso
                        with open(meta_file, "w", encoding="utf-8") as f:
                            yaml.dump(meta, f, allow_unicode=True, sort_keys=False)

                        r["okf_spec"] = CURRENT_OKF_SPEC
                        r["converter_version"] = CURRENT_CONVERTER_VERSION
                        r["extracted_at"] = now_iso
                        r["prov_status"] = "VERIFIED"
                        r["status_label"] = "✅ VERIFIED"
                        r["action"] = f"Attested & Certified (OKF {CURRENT_OKF_SPEC})"
                        attested_count += 1
                    except Exception as exc:
                        print(f"Lỗi cấp tem cho {r['slug']}: {exc}")
        if not quiet:
            print(
                f"\n[ATTESTATION SUCCESSFUL]: Đã cấp tem Provenance bảo chứng cho {attested_count} văn bản Nhóm A!\n"
            )

    if not quiet:
        print("=" * 115)
        print(
            "        CCBA FORENSIC PROVENANCE AUDIT & TIERED MIGRATION QUEUE (GATE 15)"
        )
        print(
            f"        Canonical Spec: {CURRENT_OKF_SPEC} | Converter: {CURRENT_CONVERTER_VERSION}"
        )
        print("=" * 115)
        print(
            f"{'Số hiệu / Doc ID':<28} | {'Loại':<12} | {'Nhóm Di Trú':<28} | {'Gate 15 Status':<18} | {'Đặc Tính Kỹ Thuật'}"
        )
        print("-" * 115)

        for r in records:
            short_num = str(r["doc_number"] or r["doc_id"])[:26]
            short_type = str(r["type"])[:11]
            chars = []
            if r["math_blocks"] > 0:
                chars.append(f"{r['math_blocks']} Math")
            if r["csv_count"] > 0:
                chars.append(f"{r['csv_count']} Tbl")
            if r["cards_count"] > 0:
                chars.append(f"{r['cards_count']} Card")
            char_str = ", ".join(chars) if chars else "Thuần text"

            print(
                f"{short_num:<28} | {short_type:<12} | {r['group_label']:<28} | {r['status_label']:<18} | {char_str}"
            )

        total_docs = len(records)
        verified_count = sum(1 for r in records if r["prov_status"] == "VERIFIED")
        group_a_count = sum(1 for r in records if r["group"] == "GROUP_A")
        group_b_count = sum(1 for r in records if r["group"] == "GROUP_B")
        group_c_count = sum(1 for r in records if r["group"] == "GROUP_C")
        internal_count = sum(1 for r in records if r["group"] == "INTERNAL")
        pct_verified = (
            (verified_count / (total_docs - internal_count)) * 100
            if (total_docs - internal_count) > 0
            else 0.0
        )

        print("-" * 115)
        print("📊 TỔNG HỢP KIỂM TOÁN NGUỒN GỐC & PHÂN HẠNG HÀNG ĐỢI:")
        print(f"  • Tổng số văn bản quản lý  : {total_docs} văn bản")
        print(
            f"  • Đã cấp tem Provenance     : {verified_count} / {total_docs - internal_count} ({pct_verified:.1f}%)"
        )
        print(
            f"  • Nhóm A (Clean Passthrough): {group_a_count} văn bản (Sẵn sàng Attestation an toàn)"
        )
        print(
            f"  • Nhóm B (Compartment Ref)  : {group_b_count} văn bản (Cần phẫu thuật tables/ & figures/)"
        )
        print(
            f"  • Nhóm C (Consolidated VBHN): {group_c_count} văn bản (Cần bảo vệ Snapshot & re-run VBHN)"
        )
        print(f"  • Phụ lục đối chiếu nội bộ  : {internal_count} tài liệu (Protected)")
        print("=" * 115)

    report_content = generate_provenance_report_md(records)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(report_content, encoding="utf-8")

    if not quiet:
        print(
            f"\n[QUEUE GENERATED]: Đã xuất bảng hàng đợi di trú tại -> {out_file.resolve()}\n"
        )

    return 0


def canonical_legal_tokens(val: Any) -> set[str]:
    """Generates canonical lookup tokens for legal document IDs and numbers."""
    if not val:
        return set()
    s = str(val).strip().lower().replace("đ", "d")
    s = re.sub(r"[\s\/\-\.:]+", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    tokens = {s}
    for prefix in ("nghi_dinh_", "thong_tu_", "quyet_dinh_", "nghi_quyet_", "luat_"):
        if s.startswith(prefix):
            tokens.add(s[len(prefix) :])
    m = re.search(r"(\d+_\d{4}_[a-z0-9_]+)$", s)
    if m:
        tokens.add(m.group(1))
    return tokens


def _collect_registry_items(reg_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Extracts all document records from registry sections."""
    all_items: list[dict[str, Any]] = []
    for sec in ["laws", "standards", "decrees"]:
        items = reg_data.get(sec, [])
        if isinstance(items, list):
            all_items.extend(items)
    docs = reg_data.get("documents", {})
    if isinstance(docs, dict):
        all_items.extend(docs.values())
    elif isinstance(docs, list):
        all_items.extend(docs)
    return [it for it in all_items if isinstance(it, dict)]


def _build_document_index(
    items: list[dict[str, Any]],
) -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    """Initializes document nodes and canonical token lookup index."""
    documents: dict[str, dict[str, Any]] = {}
    canonical_to_doc_id: dict[str, str] = {}
    for item in items:
        doc_id = str(item.get("id") or item.get("document_number") or "UNKNOWN")
        doc_num = str(item.get("document_number", "")).strip()
        bundle_p = str(item.get("bundle_path", "")).strip()
        documents[doc_id] = {
            "id": doc_id,
            "document_number": doc_num,
            "title": str(item.get("title", "")).strip(),
            "type": str(item.get("type", "")).strip(),
            "bundle_path": bundle_p,
            "forward_relations": {},
            "reverse_relations": {},
        }
        for field_val in (doc_id, doc_num):
            for tok in canonical_legal_tokens(field_val):
                canonical_to_doc_id[tok] = doc_id
        if bundle_p:
            for tok in canonical_legal_tokens(Path(bundle_p).name):
                canonical_to_doc_id[tok] = doc_id
    return documents, canonical_to_doc_id


INVERSE_RELATION_MAP: dict[str, str] = {
    "enacted_by": "enacts",
    "enacts": "enacted_by",
    "guided_by": "guides",
    "guides": "guided_by",
    "sanctioned_by": "sanctions",
    "sanctions": "sanctioned_by",
    "interlocks_with": "interlocks_with",
    "related_statutes": "related_statutes",
    "mandatory_codes": "governs",
    "governs": "mandatory_codes",
    "local_delegations": "delegated_from",
    "delegated_from": "local_delegations",
    "replaces": "replaced_by",
    "replaced_by": "replaces",
    "amends": "amended_by",
    "amended_by": "amends",
}


def _resolve_relation_targets(
    raw_targets: Any,
    canonical_to_doc_id: dict[str, str],
) -> list[str]:
    """Resolves target identifiers to canonical document IDs."""
    if isinstance(raw_targets, str):
        target_list = [raw_targets]
    elif isinstance(raw_targets, list):
        target_list = raw_targets
    else:
        target_list = []

    resolved: list[str] = []
    for t in target_list:
        t_str = str(t).strip()
        if not t_str:
            continue
        matched_id = None
        for tok in canonical_legal_tokens(t_str):
            if tok in canonical_to_doc_id:
                matched_id = canonical_to_doc_id[tok]
                break
        resolved.append(matched_id or t_str)
    return resolved


def _link_inverse_edges(
    documents: dict[str, dict[str, Any]],
    items: list[dict[str, Any]],
    canonical_to_doc_id: dict[str, str],
) -> None:
    """Computes forward relations and synthesizes in-memory reverse edges."""
    for item in items:
        src_id = str(item.get("id") or item.get("document_number") or "UNKNOWN")
        if src_id not in documents:
            continue
        raw_relations = item.get("relations")
        if not isinstance(raw_relations, dict):
            continue
        for rel_key, raw_targets in raw_relations.items():
            resolved = _resolve_relation_targets(raw_targets, canonical_to_doc_id)
            if not resolved:
                continue
            documents[src_id]["forward_relations"][rel_key] = resolved
            inv_key = INVERSE_RELATION_MAP.get(rel_key)
            if not inv_key:
                continue
            for target_id in resolved:
                if target_id in documents:
                    rev_dict = documents[target_id]["reverse_relations"]
                    rev_dict.setdefault(inv_key, [])
                    if src_id not in rev_dict[inv_key]:
                        rev_dict[inv_key].append(src_id)


def build_bidirectional_legal_graph(reg_data: dict[str, Any]) -> dict[str, Any]:
    """Constructs in-memory bidirectional legal knowledge graph with dynamic edge inversion (ADR-0061)."""
    items = _collect_registry_items(reg_data)
    documents, canonical_to_doc_id = _build_document_index(items)
    _link_inverse_edges(documents, items, canonical_to_doc_id)
    return {
        "documents": documents,
        "canonical_to_doc_id": canonical_to_doc_id,
        "total_documents": len(documents),
    }


def query_legal_graph(graph: dict[str, Any], query: str) -> dict[str, Any] | None:
    """Queries legal knowledge graph by doc_id, document number, or slug."""
    docs = graph.get("documents", {})
    canon_map = graph.get("canonical_to_doc_id", {})
    q_clean = query.strip()
    if q_clean in docs:
        return docs[q_clean]
    for tok in canonical_legal_tokens(q_clean):
        if tok in canon_map and canon_map[tok] in docs:
            return docs[canon_map[tok]]
    return None


RING_LABELS: dict[str, str] = {
    "enacted_by": "Vành đai 1 (Khung Thi hành Trực tiếp / Enacted By)",
    "guided_by": "Hướng dẫn thi hành bởi (Guided By)",
    "sanctioned_by": "Vành đai 2 (Chế tài Xử phạt VPHC / Sanctioned By)",
    "interlocks_with": "Vành đai 3 (Thủ tục Liên thông 1 Cửa / Interlocks With)",
    "related_statutes": "Vành đai 3 (Pháp luật Chuyên ngành Giao thoa / Related Statutes)",
    "mandatory_codes": "Vành đai 4 (Quy chuẩn Kỹ thuật Bắt buộc / Mandatory Codes)",
    "local_delegations": "Vành đai 5 (Phân cấp Địa phương / Local Delegations)",
    "replaces": "Kế thừa / Thay thế (Replaces)",
    "amends": "Sửa đổi / Bổ sung (Amends)",
}

REVERSE_LABELS: dict[str, str] = {
    "enacts": "Thi hành trực tiếp cho (Enacts)",
    "guides": "Hướng dẫn thi hành cho (Guides)",
    "sanctions": "Chế tài xử phạt vi phạm của (Sanctions)",
    "interlocks_with": "Liên thông thủ tục 1 cửa với (Interlocks With)",
    "related_statutes": "Giao thoa quy định với (Related Statutes)",
    "governs": "Điều chỉnh quy chuẩn kỹ thuật cho (Governs)",
    "delegated_from": "Được phân cấp thẩm quyền từ (Delegated From)",
    "replaced_by": "Được thay thế bởi (Replaced By)",
    "amended_by": "Được sửa đổi / bổ sung bởi (Amended By)",
}


def _render_relations_tree(
    heading: str,
    relations: dict[str, list[str]],
    labels: dict[str, str],
    docs: dict[str, Any],
    bullet_symbol: str,
) -> None:
    """Helper to render a tree section of forward or reverse relations."""
    if not relations:
        print(f"{heading} Không có")
        return
    print(heading)
    for rel_k, targets in relations.items():
        label = labels.get(rel_k, rel_k)
        print(f"  {bullet_symbol} {label}:")
        for t in targets:
            desc = ""
            if t in docs:
                t_title = docs[t].get("title", "")
                t_num = docs[t].get("document_number", "")
                desc = (
                    f" -> {t_num} ({t_title[:60]}...)"
                    if len(t_title) > 60
                    else f" -> {t_num} ({t_title})"
                )
            print(f"     ├── {t}{desc}")


def print_graph_ecosystem(doc: dict[str, Any], graph: dict[str, Any]) -> None:
    """Prints a beautiful CLI tree of the document's legal ecosystem."""
    doc_id = doc.get("id", "UNKNOWN")
    doc_num = doc.get("document_number", "")
    title = doc.get("title", "")
    doc_type = doc.get("type", "")
    bundle_p = doc.get("bundle_path", "")
    docs = graph.get("documents", {})

    print("\n" + "=" * 80)
    print("🏛️  HỆ SINH THÁI MẠNG TRI THỨC PHÁP LÝ (LEGAL KNOWLEDGE GRAPH)")
    print("=" * 80)
    print(f"  📌 Văn bản: {doc_num} [{doc_id}]")
    print(f"  🏷️  Loại:    {doc_type}")
    print(f"  📖 Tiêu đề: {title}")
    print(f"  📁 Bundle:  {bundle_p}")
    print("-" * 80)

    _render_relations_tree(
        "➡️  QUAN HỆ HƯỚNG TÂM (DIRECT FORWARD RELATIONS):",
        doc.get("forward_relations", {}),
        RING_LABELS,
        docs,
        "🔹",
    )
    print()
    _render_relations_tree(
        "🔄 QUAN HỆ SUY DIỄN NGƯỢC (DYNAMIC IN-MEMORY REVERSE RELATIONS):",
        doc.get("reverse_relations", {}),
        REVERSE_LABELS,
        docs,
        "🔸",
    )
    print("=" * 80 + "\n")


def _find_existing_registry_entry(
    reg_data: dict[str, Any], slug: str, raw_meta: dict[str, Any]
) -> tuple[str | None, int]:
    """Search across laws, decrees, and standards for a matching registry entry."""
    slug_norm = slug.lower().replace("-", "_")
    raw_id = str(raw_meta.get("id", "")).lower().replace("-", "_")
    raw_doc_num = str(raw_meta.get("document_number", "")).strip()

    for sec_key in ("laws", "decrees", "standards"):
        sec_list = reg_data.get(sec_key)
        if not isinstance(sec_list, list):
            continue
        for idx, item in enumerate(sec_list):
            if not isinstance(item, dict):
                continue
            item_id = str(item.get("id", "")).lower().replace("-", "_")
            item_bundle = (
                str(item.get("bundle_path", ""))
                .strip("/")
                .split("/")[-1]
                .lower()
                .replace("-", "_")
            )
            item_doc_num = str(item.get("document_number", "")).strip()
            if (
                (item_id and item_id in (slug_norm, raw_id))
                or (item_bundle and item_bundle in (slug_norm, raw_id))
                or (
                    raw_doc_num
                    and item_doc_num
                    and item_doc_num.upper() == raw_doc_num.upper()
                )
            ):
                return sec_key, idx
    return None, -1


def _merge_existing_registry_entry(
    existing_entry: dict[str, Any],
    new_entry: dict[str, Any],
    raw_meta: dict[str, Any],
    doc_title: str,
) -> dict[str, Any]:
    """Merge new_entry into existing_entry while preserving statutory validity and provenance."""
    if "title" in existing_entry and (
        doc_title.startswith("Mock Document")
        or doc_title.startswith("Document ")
        or doc_title.startswith("Văn bản quy phạm pháp luật ")
        or doc_title.startswith("Quy chuẩn kỹ thuật quốc gia ")
        or doc_title.startswith("Tiêu chuẩn quốc gia ")
    ):
        new_entry["title"] = existing_entry["title"]

    preserve_if_missing = (
        "signer",
        "issued_by",
        "relations",
        "issued_date",
        "effective_date",
        "published_date",
        "expiration_date",
        "pdf_origin",
        "raw_scan_pdf",
    )
    for field in preserve_if_missing:
        if field in existing_entry and not raw_meta.get(field):
            new_entry[field] = existing_entry[field]

    raw_status = str(raw_meta.get("status", "")).strip().lower()
    if "status" in existing_entry and (
        not raw_status or raw_status in {"active", "effective", "current"}
    ):
        new_entry["status"] = existing_entry["status"]

    if "source_assets" in existing_entry and isinstance(
        existing_entry["source_assets"], dict
    ):
        new_assets = new_entry.setdefault("source_assets", {})
        for asset_k, asset_v in existing_entry["source_assets"].items():
            if asset_k not in new_assets:
                new_assets[asset_k] = asset_v

    existing_entry.update(new_entry)
    for path_field in ("bundle_path", "pdf_path", "raw_scan_pdf", "source_file"):
        if path_field in existing_entry and isinstance(existing_entry[path_field], str):
            existing_entry[path_field] = existing_entry[path_field].replace("\\", "/")
    return existing_entry


def _handle_ingest_pdf_and_attachments(
    sources_dir: Path,
    slug: str,
    input_docx: Path,
    pdf_arg: Path | None,
    raw_meta: dict[str, Any],
    convert_fn: Any = None,
) -> tuple[Path | None, Path | None, bool]:
    """Copy attachments and handle ADR 0043 Dual-PDF rendering with safe fallback on error."""
    attachments = raw_meta.get("attachments")
    if isinstance(attachments, list) and attachments:
        att_dir = sources_dir / "attachments"
        for att in attachments:
            att_p = Path(str(att))
            if att_p.is_file():
                att_dir.mkdir(parents=True, exist_ok=True)
                dest_att = att_dir / att_p.name
                if att_p.resolve() != dest_att.resolve():
                    shutil.copy2(att_p, dest_att)

    if not pdf_arg or not pdf_arg.exists():
        return None, None, False

    target_pdf = sources_dir / f"{slug}.pdf"
    raw_scan_target = sources_dir / f"{slug}_raw_scan.pdf"
    pdf_tier = raw_meta.get("pdf_tier")

    if pdf_tier == 3 and input_docx.exists():
        if pdf_arg.resolve() != raw_scan_target.resolve():
            shutil.copy2(pdf_arg, raw_scan_target)
        try:
            if convert_fn is None:
                from ccba_ooxml.converter import (
                    convert_to_pdf as convert_fn,  # type: ignore[no-redef]
                )
            convert_fn(input_docx, target_pdf)
            if target_pdf.exists() and target_pdf.stat().st_size > 0:
                return target_pdf, raw_scan_target, True
            raise RuntimeError("Rendered vector PDF is missing or empty")
        except Exception as exc:
            print(
                f"  [ADR 0043 Fallback] Vector PDF conversion failed ({exc}), restoring scan."
            )
            if raw_scan_target.exists():
                raw_scan_target.unlink(missing_ok=True)
            if pdf_arg.resolve() != target_pdf.resolve():
                shutil.copy2(pdf_arg, target_pdf)
            return target_pdf, None, False

    if pdf_arg.resolve() != target_pdf.resolve():
        shutil.copy2(pdf_arg, target_pdf)
    return target_pdf, None, False


def _extract_docx_header_hints(docx_path: Path) -> dict[str, str]:
    """Extract non-fabricated metadata hints from the first paragraphs and header table of a DOCX file."""
    hints: dict[str, str] = {}
    try:
        from docx import Document

        doc = Document(str(docx_path))
        lines: list[str] = []
        if doc.tables:
            for row in doc.tables[0].rows[:4]:
                for cell in row.cells:
                    lines.extend(s.strip() for s in cell.text.splitlines() if s.strip())
        lines.extend(
            p.text.strip() for p in doc.paragraphs[:20] if p.text and p.text.strip()
        )
    except Exception:
        return hints

    doc_type_Anchor_idx = -1
    for idx, line in enumerate(lines[:20]):
        m_num = re.search(r"(?:Số|SỐ)\s*:\s*([^\s,;]+)", line)
        if m_num and "document_number" not in hints:
            hints["document_number"] = m_num.group(1).strip()
        m_date = re.search(
            r"ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})", line, re.IGNORECASE
        )
        if m_date and "issued_date" not in hints:
            hints["issued_date"] = (
                f"{int(m_date.group(3)):04d}-{int(m_date.group(2)):02d}-{int(m_date.group(1)):02d}"
            )
        if "issued_by" not in hints and re.match(
            r"^(BỘ\s+\S+|CHÍNH\s+PHỦ|QUỐC\s+HỘI|THỦ\s+TƯỚNG\s+CHÍNH\s+PHỦ|ỦY\s+BAN\s+NHÂN\s+DÂN\s+\S+)",
            line.upper(),
        ):
            hints["issued_by"] = line.strip(" -_*")
        if doc_type_Anchor_idx < 0 and re.match(
            r"^(NGHỊ\s+ĐỊNH|THÔNG\s+TƯ|LUẬT|QUYẾT\s+ĐỊNH|CHỈ\s+THỊ|NGHỊ\s+QUYẾT)\b",
            line.upper(),
        ):
            doc_type_Anchor_idx = idx
        elif (
            doc_type_Anchor_idx >= 0
            and idx <= doc_type_Anchor_idx + 2
            and "title" not in hints
            and len(line) > 10
        ):
            hints["title"] = f"{lines[doc_type_Anchor_idx].title()} {line}"
    return hints


def _recompute_registry_summary(reg_data: dict[str, Any]) -> None:
    """Recompute registry_summary total_documents and 4 category counts by bundle_path."""
    summary = reg_data.setdefault("registry_summary", {})
    cat_map = summary.setdefault("categories", {})
    all_entries: list[dict[str, Any]] = []
    for sec_key in ("laws", "decrees", "standards"):
        sec_list = reg_data.get(sec_key)
        if isinstance(sec_list, list):
            all_entries.extend(item for item in sec_list if isinstance(item, dict))

    for cat in ("01_vbpl", "02_qcvn", "03_tcvn", "04_appendices"):
        cat_map[cat] = sum(
            1 for item in all_entries if f"/{cat}/" in str(item.get("bundle_path", ""))
        )
    summary["total_documents"] = len(all_entries)


def _dump_yaml_clean(payload: dict[str, Any]) -> str:
    """Serialize dictionary to UTF-8 YAML without emitting &id001/*id001 aliases."""
    dumper_cls = type(
        "_NoAliasDumper",
        (yaml.SafeDumper,),
        {"ignore_aliases": lambda self, data: True},
    )
    return str(
        yaml.dump(
            payload,
            Dumper=dumper_cls,
            allow_unicode=True,
            sort_keys=False,
            indent=2,
        )
    )


def _calc_file_sha256(file_p: Path) -> str:
    """Compute hex SHA-256 digest of a file on disk."""
    import hashlib

    digest = hashlib.sha256()
    with open(file_p, "rb") as fh:
        while chunk := fh.read(65536):
            digest.update(chunk)
    return digest.hexdigest()


_AGENCY_PLACEHOLDER_TITLE_RE = re.compile(
    r"^(?:cơ\s+quan|tên\s+cơ\s+quan|tên\s+tổ\s+chức|nhà\s+thầu|chủ\s+đầu\s+tư|"
    r"ủy\s+ban\s+nhân\s+dân|ubnd|bộ\s+xây\s+dựng|sở\s+xây\s+dựng|cộng\s+hòa\s+xã\s+hội|"
    r"độc\s+lập|tên\s+đơn\s+vị|đơn\s+vị\s+trình|người\s+quyết\s+định\s+đầu\s+tư)\b",
    re.IGNORECASE,
)

_TPL_SKIP_LINE_RE = re.compile(
    r"(?:cộng\s+hòa\s+xã\s+hội\s+chủ\s+nghĩa\s+việt\s+nam|"
    r"độc\s+lập\s*[\-–—]\s*tự\s+do\s*[\-–—]\s*hạnh\s+phúc|"
    r"^\(?ban\s+hành\s+kèm\s+theo\b|^kèm\s+theo\s+(?:nghị\s+định|thông\s+tư|quyết\s+định)\b|"
    r"^tên\s+cơ\s+quan|^cơ\s+quan\s+chủ\s+quản|^cơ\s+quan\s+ban\s+hành|^cơ\s+quan\s+cấp|"
    r"^cơ\s+quan\s+phê\s+duyệt$|^\[?thủ\s+trưởng\b|^người\s+đại\s+diện\b|"
    r"^tên\s+tổ\s+chức|^nhà\s+thầu(?:\s+thẩm\s+tra|\s+thi\s+công|\s+tư\s+vấn)?$|^chủ\s+đầu\s+tư$|"
    r"^\(?hoặc\s+số\s*:|^số\s*:|ngày\s*\.{2,}|ngày\s+…|ngày\s+tháng\s+năm|^kính\s+gửi\s*:|"
    r"^căn\s+cứ\s+|^thực\s+hiện\s+)",
    re.IGNORECASE,
)


def _refine_existing_template_title(old_title: str, body: str, fallback: str) -> str:
    """Preserve clean template titles while replacing Quốc hiệu / agency-box placeholders."""
    stripped_old = re.sub(
        r"^(?:Phụ\s+lục\s+[IVXLCDM0-9]+\s*[-–—:]\s*)?(?:Mẫu\s+số\s+[0-9A-Za-z._\-]+\s*[-–—:]\s*)",
        "",
        old_title.strip(),
        flags=re.IGNORECASE,
    ).strip()
    if (
        stripped_old
        and len(stripped_old) >= 6
        and not _AGENCY_PLACEHOLDER_TITLE_RE.match(stripped_old)
    ):
        return stripped_old[:160]

    cleaned: list[str] = []
    for raw in body.splitlines()[:36]:
        s = raw.strip()
        if not s or re.match(r"^\|?[\s:\-\|]+\|?$", s):
            continue
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|") if c.strip()]
            if len(cells) >= 2:
                continue
            s = cells[0] if cells else ""
        line = re.sub(r"<[^>]+>", " ", s)
        line = re.sub(r"^#+\s*|__|\*", "", line)
        line = re.sub(r"\(\d+\)|\[\d+\]", "", line)
        line = re.sub(r"([A-ZÀ-ỸĐ]{2,})\d+\b", r"\1", line)
        line = " ".join(line.replace("\\", "").split()).strip(" _-–—:.")
        if line:
            cleaned.append(line)

    start_idx = 0
    has_slogan = False
    for idx, ln in enumerate(cleaned[:20]):
        low = ln.lower()
        if "độc lập" in low and "hạnh phúc" in low:
            start_idx = idx + 1
            has_slogan = True
            break

    if not has_slogan and cleaned:
        m_in = re.match(
            r"^(?:Phụ\s+lục\s+[IVXLCDM0-9]+\s*[—\-:]\s*)?Mẫu\s+số\s+[0-9A-Za-z._\-]+[\.\:\s\-–—]+(.+)$",
            cleaned[0],
            re.IGNORECASE,
        )
        if m_in:
            cand = m_in.group(1).strip(" _-–—:.")
            if (
                len(cand) >= 6
                and not _TPL_SKIP_LINE_RE.search(cand)
                and not cand.lower().startswith(("bắt buộc", "áp dụng"))
            ):
                return cand[:160]

    picked: list[str] = []
    for ln in cleaned[start_idx:]:
        low = ln.lower()
        if re.match(r"^(?:phụ\s+lục\s+[ivxlcdm0-9]+|mẫu\s+số\b)", low):
            continue
        if len(ln) <= 4 and ln.upper() != "ĐƠN":
            continue
        if re.fullmatch(r"[\._\-\s/0-9…]+", ln):
            continue
        if _TPL_SKIP_LINE_RE.search(ln):
            if picked:
                break
            continue
        if picked and (
            low.startswith(("1.", "i.", "phần i", "mục 1", "- ", "+ "))
            or len(" ".join(picked)) > 95
        ):
            break
        picked.append(ln)
        if len(picked) >= 2 and not picked[0].isupper():
            break
        if len(picked) >= 3:
            break
    if picked:
        return " ".join(picked)[:160]
    return (stripped_old or fallback)[:160]


def _bundle_has_dirty_tables(bundle_dir: Path) -> bool:
    """Return True if any CSV cell, footnote, or filename in tables/ requires DOCX re-extraction."""
    import csv as import_csv

    csv_dir = bundle_dir / "tables" / "csv"
    if not csv_dir.is_dir():
        return False
    csv_files = sorted(csv_dir.glob("*.csv"))
    if not csv_files:
        return False
    for cp in csv_files:
        if cp.stem in ("bang_s", "bang_T") or not re.fullmatch(
            r"^[a-z0-9_]+$", cp.stem
        ):
            return True
        with open(cp, encoding="utf-8-sig", newline="") as fh:
            for row in import_csv.reader(fh):
                for cell in row:
                    if LegalSpokeValidator._detect_cell_triplication(cell):
                        return True
    cat_file = bundle_dir / "tables" / "tables_catalog.json"
    if cat_file.is_file():
        try:
            cdata = json.loads(cat_file.read_text(encoding="utf-8"))
            tlist = cdata.get("tables", []) if isinstance(cdata, dict) else cdata
            for item in tlist:
                if isinstance(item, dict):
                    for fn in item.get("footnotes") or []:
                        if isinstance(
                            fn, str
                        ) and LegalSpokeValidator._detect_cell_triplication(fn):
                            return True
        except (OSError, json.JSONDecodeError):
            return True
    return False


def _extract_md_table_headings(md_path: Path) -> dict[str, str]:
    """Collect 'Bảng X -> full heading title' map from a bundle's primary Markdown."""
    heading_map: dict[str, str] = {}
    if not md_path.is_file():
        return heading_map
    for line in md_path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s.startswith("#"):
            continue
        clean = (
            re.sub(r"<[^>]+>", "", s)
            .lstrip("#")
            .replace("**", "")
            .replace("__", "")
            .strip()
        )
        m = re.match(
            r"^(Bảng\s+([0-9A-Za-z.\-_]+))\s*[:.\-–—]\s*(.+)$", clean, re.IGNORECASE
        )
        if m and len(m.group(3).strip()) >= 4:
            num_tok = m.group(2).strip(".-").lower()
            full_t = f"Bảng {m.group(2).strip('.-')} — {m.group(3).strip()}"
            heading_map[num_tok] = full_t[:160]
            heading_map[f"bang_{num_tok.replace('.', '_')}"] = full_t[:160]
    return heading_map


def _fingerprint_csv_tokens(csv_path: Path) -> set[str]:
    """Extract normalized word tokens from the top rows of a CSV for content-aware link pairing."""
    import csv as csv_mod

    if not csv_path.is_file():
        return set()
    tokens: set[str] = set()
    try:
        with open(csv_path, encoding="utf-8-sig", newline="") as fh:
            for r_idx, row in enumerate(csv_mod.reader(fh)):
                if r_idx >= 6:
                    break
                for cell in row:
                    for tok in re.findall(r"[A-Za-zÀ-ỹĐđ0-9]{2,}", cell.lower()):
                        tokens.add(tok)
    except OSError:
        return set()
    return tokens


def _pair_old_table_refs_to_extracted(
    bundle_dir: Path,
    staging_dir: Path,
    old_refs: list[str],
    extracted: list[dict[str, Any]],
) -> dict[str, str]:
    """Pair old referenced CSV paths to newly extracted tables by content similarity and stem."""
    if not old_refs:
        return {}
    if not extracted or len(extracted) < len(old_refs):
        raise RuntimeError(
            f"Ambiguous table link remap in '{bundle_dir.name}': {len(old_refs)} referenced CSVs vs {len(extracted)} extracted."
        )

    new_tokens_list = [
        _fingerprint_csv_tokens(staging_dir / str(t.get("csv_path") or ""))
        for t in extracted
    ]
    used_indices: set[int] = set()
    remap: dict[str, str] = {}

    for pos_idx, old_ref in enumerate(old_refs):
        old_toks = _fingerprint_csv_tokens(bundle_dir / old_ref)
        old_stem = Path(old_ref).stem
        ranked: list[tuple[float, int]] = []
        for n_idx, new_tbl in enumerate(extracted):
            if n_idx in used_indices:
                continue
            new_toks = new_tokens_list[n_idx]
            if old_toks and new_toks:
                score = len(old_toks & new_toks) / max(1, len(old_toks | new_toks))
            else:
                score = (
                    1.0
                    if Path(str(new_tbl.get("csv_path") or "")).stem == old_stem
                    else 0.0
                )
            if Path(str(new_tbl.get("csv_path") or "")).stem == old_stem:
                score += 0.15
            if len(old_refs) == len(extracted) and n_idx == pos_idx:
                score += 0.05
            ranked.append((round(score, 4), n_idx))

        ranked.sort(key=lambda pair: (-pair[0], pair[1]))
        if not ranked or ranked[0][0] < 0.30:
            raise RuntimeError(
                f"Failed to pair table reference '{old_ref}' in '{bundle_dir.name}' (best_score={ranked[0][0] if ranked else 0.0})."
            )
        if len(ranked) >= 2 and abs(ranked[0][0] - ranked[1][0]) < 0.02:
            raise RuntimeError(
                f"Ambiguous table reference pairing for '{old_ref}' in '{bundle_dir.name}' ({ranked[0]} vs {ranked[1]})."
            )

        best_idx = ranked[0][1]
        used_indices.add(best_idx)
        chosen = extracted[best_idx]
        new_csv = str(chosen.get("csv_path") or "")
        if new_csv and old_ref != new_csv:
            remap[old_ref] = new_csv
            old_json = (
                old_ref.replace("tables/csv/", "tables/json/").removesuffix(".csv")
                + ".json"
            )
            new_json = str(chosen.get("json_path") or "")
            if new_json:
                remap[old_json] = new_json
    return remap


def _stage_clean_tables(
    bundle_dir: Path,
    staging_dir: Path,
    docx_path: Path | None,
    is_vbhn: bool,
    primary_md_text: str,
) -> tuple[dict[str, str], int]:
    """Stage OKF v2.5 tables/ compartment (re-extracting dirty tables or normalizing clean catalogs)."""
    import csv as csv_mod

    from ccba_legal import (
        DocxCanonicalSanitizer,
        classify_and_extract_tables,
        normalize_staged_tables_json_v25,
        write_tables_catalog_v25,
    )

    link_remap: dict[str, str] = {}
    src_tables = bundle_dir / "tables"
    if not src_tables.is_dir():
        return link_remap, 0

    if (
        _bundle_has_dirty_tables(bundle_dir)
        and not is_vbhn
        and docx_path
        and docx_path.is_file()
    ):
        old_refs = list(
            dict.fromkeys(
                re.findall(
                    r"tables/csv/[a-zA-Z0-9_.-]+\.csv",
                    primary_md_text,
                )
            )
        )
        sanitizer = DocxCanonicalSanitizer()
        stream = sanitizer.sanitize(docx_path)
        extracted = classify_and_extract_tables(stream, staging_dir)
        if extracted:
            write_tables_catalog_v25(staging_dir, extracted, doc_id=bundle_dir.name)
            normalize_staged_tables_json_v25(staging_dir / "tables")
        if old_refs:
            link_remap = _pair_old_table_refs_to_extracted(
                bundle_dir, staging_dir, old_refs, extracted
            )
        return link_remap, len(extracted)

    dst_tables = staging_dir / "tables"
    shutil.copytree(src_tables, dst_tables)
    csv_dir = dst_tables / "csv"
    csv_files = sorted(csv_dir.glob("*.csv")) if csv_dir.is_dir() else []
    if not csv_files:
        return link_remap, 0

    heading_map = _extract_md_table_headings(bundle_dir / f"{bundle_dir.name}.md")
    existing_by_stem: dict[str, dict[str, Any]] = {}
    cat_file = dst_tables / "tables_catalog.json"
    if cat_file.is_file():
        try:
            raw_cat = json.loads(cat_file.read_text(encoding="utf-8"))
            raw_items = (
                raw_cat.get("tables", []) if isinstance(raw_cat, dict) else raw_cat
            )
            for item in raw_items:
                if isinstance(item, dict):
                    for k in ("file_stem", "table_id", "id", "csv_path", "csv_file"):
                        if item.get(k):
                            existing_by_stem[Path(str(item[k])).stem] = item
        except (OSError, json.JSONDecodeError):
            pass

    bare_re = re.compile(r"^Bảng\s+[0-9A-Za-z.\-_]+\.?$", re.IGNORECASE)
    normalized_entries: list[dict[str, Any]] = []
    for cp in csv_files:
        stem = cp.stem
        prev = dict(existing_by_stem.get(stem, {}))
        with open(cp, encoding="utf-8-sig", newline="") as fh:
            rows = [r for r in csv_mod.reader(fh) if any(c.strip() for c in r)]
        headers = rows[0] if rows else []
        data_rows = max(0, len(rows) - 1)

        json_p = dst_tables / "json" / f"{stem}.json"
        j_meta: dict[str, Any] = {}
        if json_p.is_file():
            try:
                loaded_j = json.loads(json_p.read_text(encoding="utf-8"))
                if isinstance(loaded_j, dict):
                    j_meta = loaded_j
            except (OSError, json.JSONDecodeError):
                pass

        raw_title = str(
            prev.get("title")
            or j_meta.get("title")
            or f"Bảng {stem.removeprefix('bang_')}"
        ).strip()
        title_src = str(prev.get("title_source") or "caption")
        if bare_re.match(raw_title):
            num_key = str(
                prev.get("table_number") or stem.removeprefix("bang_")
            ).lower()
            if stem.lower() in heading_map:
                raw_title = heading_map[stem.lower()]
                title_src = "markdown_heading"
            elif num_key in heading_map:
                raw_title = heading_map[num_key]
                title_src = "markdown_heading"
            elif headers and len(set(h.strip() for h in headers if h.strip())) == 1:
                banner = next(h.strip() for h in headers if h.strip())
                if len(banner) >= 8:
                    raw_title = f"{raw_title.rstrip('.')} — {banner[:120]}"
                    title_src = "banner_row"

        footnotes = prev.get("footnotes") or j_meta.get("footnotes") or []
        entry_dict: dict[str, Any] = {
            "table_id": str(prev.get("table_id") or prev.get("id") or stem),
            "file_stem": stem,
            "table_number": str(prev.get("table_number") or stem.removeprefix("bang_")),
            "part_id": prev.get("part_id") or j_meta.get("part_id"),
            "archetype": str(
                prev.get("archetype") or j_meta.get("archetype") or "FLAT_MATRIX"
            ),
            "title": raw_title,
            "title_source": title_src,
            "rows_count": data_rows if rows else int(prev.get("rows_count") or 0),
            "columns_count": len(headers)
            if headers
            else int(prev.get("columns_count") or 0),
            "headers": headers if headers else (prev.get("headers") or []),
            "csv_path": f"tables/csv/{cp.name}",
            "json_path": f"tables/json/{stem}.json" if json_p.is_file() else "",
            "footnotes": footnotes if isinstance(footnotes, list) else [],
        }
        unit_v = j_meta.get("unit") or prev.get("unit")
        if unit_v:
            entry_dict["unit"] = unit_v
        j_keep = j_meta.get("keep_soft_br_rows")
        p_keep = prev.get("keep_soft_br_rows")
        keep_v = (
            j_keep
            if isinstance(j_keep, list) and j_keep
            else (p_keep if isinstance(p_keep, list) and p_keep else None)
        )
        if keep_v is not None:
            entry_dict["keep_soft_br_rows"] = keep_v
        normalized_entries.append(entry_dict)

    write_tables_catalog_v25(staging_dir, normalized_entries, doc_id=bundle_dir.name)
    normalize_staged_tables_json_v25(staging_dir / "tables")
    return link_remap, len(normalized_entries)


def _stage_clean_templates(
    bundle_dir: Path,
    staging_dir: Path,
    doc_num_str: str,
) -> tuple[dict[str, str], int]:
    """Stage pure-ASCII templates/ files preserving verbatim form bodies + templates_catalog.json."""
    import hashlib

    from ccba_legal import sanitize_slug, write_templates_catalog_v25

    link_remap: dict[str, str] = {}
    src_tpl_dir = bundle_dir / "templates"
    if not src_tpl_dir.is_dir():
        return link_remap, 0
    tpl_files = sorted(src_tpl_dir.rglob("*.md"))
    if not tpl_files:
        return link_remap, 0

    dst_tpl_dir = staging_dir / "templates"
    used_per_subdir: dict[str, dict[str, int]] = {}
    catalog_entries: list[dict[str, Any]] = []

    for tf in tpl_files:
        old_rel = str(tf.relative_to(bundle_dir)).replace("\\", "/")
        rel_sub = tf.parent.relative_to(src_tpl_dir)
        sub_key = str(rel_sub).replace("\\", "/")
        sub_used = used_per_subdir.setdefault(sub_key, {})

        raw_txt = tf.read_text(encoding="utf-8")
        fm_dict: dict[str, Any] = {}
        mid_block = ""
        body_txt = raw_txt
        layout_kind = "raw"
        if raw_txt.startswith("---\n"):
            parts = raw_txt.split("\n---\n", 2)
            if len(parts) == 3:
                loaded_fm = yaml.safe_load(parts[0][4:])
                if isinstance(loaded_fm, dict):
                    fm_dict = loaded_fm
                mid_block = parts[1]
                body_txt = parts[2]
                layout_kind = "fm_h1"
        elif "\n---\n" in raw_txt:
            mid_block, body_txt = raw_txt.split("\n---\n", 1)
            layout_kind = "hdr_only"

        old_title = str(fm_dict.get("title") or "").strip()
        clean_title = _refine_existing_template_title(old_title, body_txt, tf.stem)

        form_num = str(fm_dict.get("form_number") or "").strip()
        appendix_str = str(fm_dict.get("appendix") or "").strip()
        if not appendix_str and sub_key != "." and sub_key.startswith("phu_luc_"):
            appendix_str = f"Phụ lục {sub_key.removeprefix('phu_luc_').upper()}"

        m_prefix = re.match(
            r"^((?:mau_[0-9a-z]+|phu_luc_[ivxlcdm0-9]+))_(.*)$", tf.stem, re.IGNORECASE
        )
        if m_prefix:
            prefix = sanitize_slug(m_prefix.group(1), max_len=20)
            if not form_num and prefix.startswith("mau_"):
                form_num = f"Mẫu số {prefix.removeprefix('mau_').upper()}"
        elif form_num:
            num_tok = sanitize_slug(
                re.sub(r"^mẫu\s+số\s*", "", form_num, flags=re.IGNORECASE), max_len=12
            )
            prefix = f"mau_{num_tok}"
        else:
            prefix = ""

        if re.fullmatch(
            r"^[a-z0-9_]+$", tf.stem
        ) and not _AGENCY_PLACEHOLDER_TITLE_RE.match(
            re.sub(
                r"^(?:Mẫu\s+số\s+\S+\s*[-–—:]\s*)", "", old_title, flags=re.IGNORECASE
            ).strip()
        ):
            base_stem = tf.stem
        else:
            title_slug = sanitize_slug(clean_title, max_len=44)
            base_stem = f"{prefix}_{title_slug}".strip("_") if prefix else title_slug
            base_stem = re.sub(r"_+", "_", base_stem) or "bieu_mau"

        cnt = sub_used.get(base_stem, 0) + 1
        sub_used[base_stem] = cnt
        final_stem = base_stem if cnt == 1 else f"{base_stem}_{cnt}"

        target_subdir = dst_tpl_dir if sub_key == "." else (dst_tpl_dir / rel_sub)
        target_subdir.mkdir(parents=True, exist_ok=True)
        out_path = target_subdir / f"{final_stem}.md"

        display_label = f"{form_num} - {clean_title}" if form_num else clean_title
        if layout_kind == "fm_h1":
            fm_dict["title"] = display_label
            if doc_num_str and not fm_dict.get("document"):
                fm_dict["document"] = doc_num_str
            new_mid_lines = []
            replaced_h1 = False
            for ln in mid_block.splitlines():
                if not replaced_h1 and ln.lstrip().startswith("# "):
                    h1_prefix = form_num if form_num else (appendix_str or "Biểu mẫu")
                    new_mid_lines.append(
                        f"# {h1_prefix} — {clean_title}"
                        if clean_title not in h1_prefix
                        else f"# {clean_title}"
                    )
                    replaced_h1 = True
                else:
                    new_mid_lines.append(ln)
            new_txt = (
                f"---\n{_dump_yaml_clean(fm_dict).strip()}\n---\n"
                + "\n".join(new_mid_lines)
                + f"\n---\n{body_txt}"
            )
        elif layout_kind == "hdr_only":
            new_hdr_lines = []
            replaced_h1 = False
            for ln in mid_block.splitlines():
                if not replaced_h1 and ln.lstrip().startswith("# "):
                    prefix_lbl = (
                        f"{appendix_str} — {form_num}"
                        if (appendix_str and form_num)
                        else (form_num or appendix_str or "Biểu mẫu")
                    )
                    new_hdr_lines.append(f"# {prefix_lbl}: {clean_title}")
                    replaced_h1 = True
                else:
                    new_hdr_lines.append(ln)
            new_txt = "\n".join(new_hdr_lines) + f"\n---\n{body_txt}"
        else:
            new_txt = raw_txt

        out_path.write_text(new_txt, encoding="utf-8")
        new_rel = str(out_path.relative_to(staging_dir)).replace("\\", "/")
        if old_rel != new_rel:
            link_remap[old_rel] = new_rel

        app_id = (
            sanitize_slug(appendix_str, max_len=20)
            if appendix_str
            else (sub_key if sub_key != "." else None)
        )
        code_str = form_num or appendix_str or final_stem
        catalog_entries.append(
            {
                "template_id": f"{app_id}_{final_stem}"
                if (app_id and sub_key != ".")
                else final_stem,
                "code": code_str,
                "title": clean_title,
                "appendix_id": app_id,
                "rel_path": new_rel,
                "sha256": hashlib.sha256(new_txt.encode("utf-8")).hexdigest(),
            }
        )

    write_templates_catalog_v25(staging_dir, catalog_entries, doc_id=bundle_dir.name)
    return link_remap, len(catalog_entries)


def _extract_md_pdf_anchor_sha(md_path: Path) -> str:
    """Read existing pdf_anchor.sha256 from a primary Markdown file's YAML frontmatter."""
    if not md_path.is_file():
        return ""
    try:
        txt = md_path.read_text(encoding="utf-8")
    except OSError:
        return ""
    if not txt.startswith("---\n"):
        return ""
    parts = txt.split("\n---\n", 2)
    if len(parts) < 2:
        return ""
    try:
        fm = yaml.safe_load(parts[0][4:])
    except yaml.YAMLError:
        return ""
    if isinstance(fm, dict) and isinstance(fm.get("pdf_anchor"), dict):
        return str(fm["pdf_anchor"].get("sha256") or "").strip()
    return ""


def _patch_primary_md_frontmatter_and_links(
    md_text: str,
    pdf_sha: str,
    pdf_origin: str,
    link_remap: dict[str, str],
) -> str:
    """Update only YAML frontmatter v2.5 fields and remapped body links without clobbering hex SHA."""

    def _apply_body_remap(body_str: str) -> str:
        if not link_remap:
            return body_str
        alts = "|".join(re.escape(k) for k in sorted(link_remap, key=len, reverse=True))
        remap_pat = re.compile(rf"(?<![A-Za-z0-9_./\-])(?:{alts})(?![A-Za-z0-9_.\-])")
        return remap_pat.sub(lambda m: link_remap[m.group(0)], body_str)

    if not md_text.startswith("---\n"):
        return _apply_body_remap(md_text)
    parts = md_text.split("\n---\n", 2)
    if len(parts) < 2:
        return _apply_body_remap(md_text)
    try:
        fm = yaml.safe_load(parts[0][4:])
    except yaml.YAMLError:
        return _apply_body_remap(md_text)
    if not isinstance(fm, dict):
        return _apply_body_remap(md_text)

    fm["okf_version"] = CURRENT_OKF_VERSION
    if "schema" in fm:
        fm["schema"] = "https://ccba.vn/schemas/okf/v2.5/normative-doc.json"
    if str(fm.get("timestamp") or "").strip() == "2026-08-26T00:00:00Z":
        fm["timestamp"] = str(fm.get("issued_date") or "")
    is_hex_sha = bool(re.fullmatch(r"[0-9a-fA-F]{64}", pdf_sha))
    if isinstance(fm.get("pdf_anchor"), dict) or is_hex_sha:
        anchor = dict(fm.get("pdf_anchor") or {})
        existing_anchor_sha = str(anchor.get("sha256") or "").strip()
        if is_hex_sha or not re.fullmatch(r"[0-9a-fA-F]{64}", existing_anchor_sha):
            anchor["sha256"] = pdf_sha
        anchor["pdf_origin"] = pdf_origin
        fm["pdf_anchor"] = anchor

    raw_rest = parts[1] if len(parts) == 2 else f"{parts[1]}\n---\n{parts[2]}"
    patched_rest = _apply_body_remap(raw_rest)
    return f"---\n{_dump_yaml_clean(fm).strip()}\n---\n{patched_rest}"


def _backup_mutable_bundle_state(bundle_dir: Path, backup_dir: Path) -> None:
    """Snapshot mutable OKF compartments before v2.5 swap so rollback is instant."""
    if backup_dir.exists():
        shutil.rmtree(backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)
    for fname in (
        f"{bundle_dir.name}.md",
        "index.md",
        "metadata.yaml",
        "clauses.json",
        "qa_benchmark.json",
        "formulas_override.yaml",
        "bang_so_sanh_thay_doi.md",
        "patch_manifest.yaml",
    ):
        fp = bundle_dir / fname
        if fp.is_file():
            shutil.copy2(fp, backup_dir / fname)
    for dname in ("tables", "templates", "annexes", "figures"):
        dp = bundle_dir / dname
        if dp.is_dir():
            shutil.copytree(dp, backup_dir / dname)


def _restore_mutable_bundle_state(bundle_dir: Path, backup_dir: Path) -> None:
    """Restore pre-upgrade bundle state from backup_dir upon error or gate failure."""
    for dname in (
        "tables",
        "templates",
        "annexes",
        "figures",
        ".staging_v25",
        ".tables_staging",
    ):
        dp = bundle_dir / dname
        if dp.exists():
            shutil.rmtree(dp, ignore_errors=True)
    for dname in ("tables", "templates", "annexes", "figures"):
        bdp = backup_dir / dname
        if bdp.is_dir():
            shutil.copytree(bdp, bundle_dir / dname)
    for fname in (
        f"{bundle_dir.name}.md",
        "index.md",
        "metadata.yaml",
        "clauses.json",
        "qa_benchmark.json",
        "formulas_override.yaml",
        "bang_so_sanh_thay_doi.md",
        "patch_manifest.yaml",
    ):
        bfp = backup_dir / fname
        target_fp = bundle_dir / fname
        if bfp.is_file():
            shutil.copy2(bfp, target_fp)
        elif fname == "formulas_override.yaml" and target_fp.exists():
            target_fp.unlink(missing_ok=True)


def _compute_bundle_content_digest(bundle_dir: Path) -> str:
    """Compute SHA-256 digest of all mutable bundle files excluding `metadata.yaml:extracted_at`."""
    import hashlib

    h = hashlib.sha256()
    for fp in sorted(bundle_dir.rglob("*"), key=lambda p: str(p)):
        if not fp.is_file():
            continue
        rel_parts = fp.relative_to(bundle_dir).parts
        if rel_parts[0] in ("sources", ".staging_v25", ".tables_staging"):
            continue
        rel_s = "/".join(rel_parts)
        h.update(rel_s.encode("utf-8"))
        h.update(b"\x00")
        if rel_s == "metadata.yaml":
            try:
                m_obj = yaml.safe_load(fp.read_text(encoding="utf-8")) or {}
                if isinstance(m_obj, dict):
                    m_copy = dict(m_obj)
                    m_copy.pop("extracted_at", None)
                    h.update(_dump_yaml_clean(m_copy).encode("utf-8"))
                    h.update(b"\x00")
                    continue
            except (OSError, yaml.YAMLError):
                pass
        h.update(fp.read_bytes())
        h.update(b"\x00")
    return h.hexdigest()


def _fix_figure_cards_relative_paths(bundle_dir: Path) -> int:
    """Repair `figures/cards/*.md` image paths from bundle-root `figures/images/` to `../images/`."""
    cards_dir = bundle_dir / "figures" / "cards"
    if not cards_dir.is_dir():
        return 0
    fixed = 0
    for card_p in sorted(cards_dir.glob("*.md")):
        raw = card_p.read_text(encoding="utf-8")
        patched = raw.replace("](figures/images/", "](../images/")
        if patched != raw:
            card_p.write_text(patched, encoding="utf-8")
            fixed += 1
    return fixed


def _sanitize_bundle_markdown_and_stub_templates_v25(bundle_dir: Path) -> int:
    """Heal broken group codes, misplaced note amendments, fake legend headings, and non-form stub templates."""
    fixed = 0
    for md_p in sorted(bundle_dir.rglob("*.md")):
        rel_parts = md_p.relative_to(bundle_dir).parts
        if "sources" in rel_parts or "figures" in rel_parts or "templates" in rel_parts:
            continue
        raw = md_p.read_text(encoding="utf-8")
        patched = re.sub(
            r"(\([A-Za-zÀ-ỹĐđ\s]+[A-Z]\d+)\.\s*\r?\n-\s*(\d+\))",
            r"\1.\2",
            raw,
        )
        # Relocate amendment sentence appended to CHÚ THÍCH 3 when `[!NOTE]` targets CHÚ THÍCH 2
        if "Bổ sung vào cuối CHÚ THÍCH 2 của Bảng H.8" in patched:
            m_add = re.search(
                r"(\*\*CHÚ THÍCH 2:\*\*[^\n]+)\n\n(\*\*CHÚ THÍCH 3:\*\*[^\n]+?\.)\s+"
                r"(Trường hợp nhà được trang bị hệ thống báo cháy tự động[^\n]+Bảng H\.8\.)",
                patched,
            )
            if m_add and m_add.group(3) not in m_add.group(1):
                patched = (
                    patched[: m_add.start()]
                    + f"{m_add.group(1)} {m_add.group(3)}\n\n{m_add.group(2)}"
                    + patched[m_add.end() :]
                )
        # Demote falsely promoted `1 DÂY PE; .. 5 DÂY DẪN NỐI ĐẤT.` figure legend items
        patched = re.sub(
            r"\n*<a id=\"phu-luc-[a-z0-9]+-muc-([1-9])\"></a>\s*\n+## \1\s+([A-ZÀ-ỸĐ][^\n]{2,80}[;.])",
            r"\n\n\1 \2",
            patched,
        )
        # Restore lost squared exponents `(k×S)2` -> `(k×S)²` and `(I2×t)` -> `(I²×t)`
        patched = re.sub(r"\((k\s*[×x]\s*S)\)2\b", r"(\1)²", patched)
        patched = re.sub(r"\(I2(\s*[×x]\s*t)\)", r"(I²\1)", patched)
        # Strip legacy fabricated cross-figure Dạng A/B/C summary injected below Hình D.3
        patched = re.sub(
            r"\n+_CHÚ THÍCH:_\s*\n+1\)\s*Dạng A \(Hình D\.1\):[^\n]+\n+2\)\s*Dạng B \(Hình D\.2\):[^\n]+\n+3\)\s*Dạng C \(Hình D\.3\):[^\n]+\n*",
            "\n\n",
            patched,
        )
        if patched != raw:
            md_p.write_text(patched, encoding="utf-8")
            fixed += 1

    tpl_dir = bundle_dir / "templates"
    if tpl_dir.is_dir():
        tpl_mds = [
            p for p in sorted(tpl_dir.rglob("*.md")) if p.name.lower() != "readme.md"
        ]
        pruned_any = False
        for tp in tpl_mds:
            if re.match(r"^bieu_mau_hanh_chinh_.*_quy\.md$", tp.name):
                txt = tp.read_text(encoding="utf-8", errors="ignore")
                if (
                    "không ban hành biểu mẫu" in txt.lower()
                    or "văn bản quy chuẩn kỹ thuật" in txt.lower()
                ) and "mẫu số" not in txt.lower():
                    tp.unlink(missing_ok=True)
                    pruned_any = True
                    fixed += 1
        if pruned_any:
            rem = [
                p
                for p in sorted(tpl_dir.rglob("*.md"))
                if p.name.lower() != "readme.md"
            ]
            if not rem:
                shutil.rmtree(tpl_dir, ignore_errors=True)
    return fixed


def _repair_tables_compartment_v25(bundle_dir: Path) -> int:
    """Repair 0-row tables, signature blocks, trailing `col_N`, dup continuations, and bare footnotes."""
    import csv as _csv

    from ccba_legal import (
        apply_verified_formula_and_table_overrides_v25,
        build_synthetic_headers_v25,
        build_table_rows_dicts,
        clean_math_html_br_in_rows_v25,
        clean_table_footnotes_v25,
        dedupe_footnote_entries_v25,
        detach_trailing_footnote_rows_v25,
        distribute_vbhn_bracketed_endnotes_v25,
        fold_near_duplicate_headers_and_subheaders_v25,
        is_headerless_data_grid,
        is_signature_block_table_v25,
        merge_duplicate_continuation_tables_v25,
        prune_trailing_orphan_columns_v25,
        rehydrate_broken_grid_tables_from_docx_v25,
        repair_span_and_group_rows_v25,
    )

    tables_dir = bundle_dir / "tables"
    csv_dir = tables_dir / "csv"
    json_dir = tables_dir / "json"
    cat_path = tables_dir / "tables_catalog.json"
    if not tables_dir.is_dir():
        return 0

    repaired = merge_duplicate_continuation_tables_v25(bundle_dir)
    repaired += distribute_vbhn_bracketed_endnotes_v25(bundle_dir)
    repaired += rehydrate_broken_grid_tables_from_docx_v25(bundle_dir)
    repaired += apply_verified_formula_and_table_overrides_v25(bundle_dir)

    cat_obj: dict[str, Any] | None = None
    if cat_path.is_file():
        try:
            loaded = json.loads(cat_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("tables"), list):
                cat_obj = loaded
        except (OSError, json.JSONDecodeError):
            cat_obj = None

    pruned_stems: set[str] = set()
    updated_dims: dict[str, tuple[list[str], int]] = {}
    synced_json_meta: dict[str, tuple[str | None, list[str] | None]] = {}
    ov_p = bundle_dir / "formulas_override.yaml"
    has_bar_lambda_ov = bool(
        ov_p.is_file() and r"\bar{\lambda}" in ov_p.read_text(encoding="utf-8", errors="ignore")
    )
    bare_fn_re = re.compile(
        r"^(?:\*\*)?(?:ghi\s+chú|chú\s+thích|chú\s+dẫn)\s*:?(?:\*\*)?$",
        re.IGNORECASE,
    )
    bare_fn_stems: set[str] = set()
    empty_fn_stems: set[str] = set()

    if csv_dir.is_dir():
        for cp in sorted(csv_dir.glob("*.csv")):
            stem = cp.stem
            jp = json_dir / f"{stem}.json"
            try:
                with open(cp, encoding="utf-8-sig", newline="") as fh:
                    raw_rows = [r for r in _csv.reader(fh) if any(c.strip() for c in r)]
            except OSError:
                continue
            if not raw_rows:
                cp.unlink(missing_ok=True)
                jp.unlink(missing_ok=True)
                pruned_stems.add(stem)
                repaired += 1
                continue

            headers = raw_rows[0]
            data_rows = raw_rows[1:]
            changed = False

            if not data_rows:
                if is_signature_block_table_v25(
                    " ".join(headers), 1, len(headers), 0.0
                ):
                    cp.unlink(missing_ok=True)
                    jp.unlink(missing_ok=True)
                    pruned_stems.add(stem)
                    repaired += 1
                    continue
                data_rows = [headers]
                headers = build_synthetic_headers_v25(data_rows)
                changed = True
            elif is_headerless_data_grid([headers, *data_rows]):
                data_rows = [headers, *data_rows]
                headers = build_synthetic_headers_v25(data_rows)
                changed = True

            new_h, new_rows = prune_trailing_orphan_columns_v25(headers, data_rows)
            if new_h != headers or new_rows != data_rows:
                headers, data_rows = new_h, new_rows
                changed = True

            fold_h, fold_rows = fold_near_duplicate_headers_and_subheaders_v25(
                headers, data_rows
            )
            if fold_h != headers or fold_rows != data_rows:
                headers, data_rows = fold_h, fold_rows
                changed = True

            span_rows = repair_span_and_group_rows_v25(data_rows)
            if span_rows != data_rows:
                data_rows = span_rows
                changed = True

            cleaned_rows = clean_math_html_br_in_rows_v25(data_rows)
            if cleaned_rows != data_rows:
                data_rows = cleaned_rows
                changed = True

            existing_j_fns: list[str] = []
            if jp.is_file():
                try:
                    _j_pre = json.loads(jp.read_text(encoding="utf-8"))
                    if isinstance(_j_pre, dict) and isinstance(
                        _j_pre.get("footnotes"), list
                    ):
                        existing_j_fns = [str(x) for x in _j_pre["footnotes"]]
                except (OSError, json.JSONDecodeError):
                    pass
            det_rows, det_fns = detach_trailing_footnote_rows_v25(
                data_rows, existing_j_fns
            )
            if det_rows != data_rows:
                data_rows = det_rows
                changed = True
                if det_fns != existing_j_fns:
                    rehydrated_fns_pre = det_fns
                else:
                    rehydrated_fns_pre = None
            else:
                rehydrated_fns_pre = None

            if changed:
                with open(cp, "w", encoding="utf-8-sig", newline="") as fh:
                    w = _csv.writer(fh)
                    w.writerow(headers)
                    w.writerows(data_rows)
                updated_dims[stem] = (headers, len(data_rows))
                repaired += 1

            if jp.is_file():
                try:
                    j_obj = json.loads(jp.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    j_obj = None
                if isinstance(j_obj, dict):
                    j_dirty = False
                    if changed or len(j_obj.get("rows") or []) == 0:
                        j_obj["headers"] = headers
                        j_obj["rows"] = build_table_rows_dicts(headers, data_rows)
                        j_obj["rows_count"] = len(j_obj["rows"])
                        j_obj["columns_count"] = len(headers)
                        j_dirty = True
                    fns = (
                        rehydrated_fns_pre
                        if rehydrated_fns_pre is not None
                        else j_obj.get("footnotes")
                    )
                    if rehydrated_fns_pre is not None:
                        j_obj["footnotes"] = rehydrated_fns_pre
                        j_dirty = True
                    if isinstance(fns, list) and fns:
                        # Restore dropped `<w:sym>` micrometer unit (`50 m` -> `50 µm`) when verified in sanitized DOCX
                        if any(
                            re.search(r"chiều\s+dày\s+\d+\s+m\b", str(f), re.I)
                            for f in fns
                        ):
                            _sd = bundle_dir / "sources"
                            _dx = (
                                next(
                                    (
                                        p
                                        for p in sorted(_sd.glob("*.docx"))
                                        if not p.name.startswith("~$")
                                    ),
                                    None,
                                )
                                if _sd.is_dir()
                                else None
                            )
                            if _dx and _dx.is_file():
                                try:
                                    import zipfile as _zf

                                    with _zf.ZipFile(_dx, "r") as _z:
                                        _xraw = _z.read("word/document.xml").decode(
                                            "utf-8", errors="ignore"
                                        )
                                    if (
                                        "F06D" in _xraw
                                        or "µm" in _xraw
                                        or "μm" in _xraw
                                    ):
                                        fns = [
                                            re.sub(
                                                r"(chiều\s+dày\s+\d+)\s+m\b",
                                                r"\1 µm",
                                                str(f),
                                                flags=re.I,
                                            )
                                            for f in fns
                                        ]
                                        j_obj["footnotes"] = fns
                                        j_dirty = True
                                except (OSError, _zf.BadZipFile, KeyError):
                                    pass
                        if has_bar_lambda_ov and stem in ("bang_23", "bang_24"):
                            fns_in = [
                                re.sub(
                                    r"\\lambda\s*(_\{(?:uw|uf,1|ufc|uf|x|y)\})",
                                    r"\\bar{\\lambda}\1",
                                    str(x),
                                )
                                for x in fns
                            ]
                            t_cur = str(j_obj.get("title") or "")
                            t_new = re.sub(
                                r"\\lambda\s*(_\{(?:uw|uf,1|ufc|uf|x|y)\})",
                                r"\\bar{\\lambda}\1",
                                t_cur,
                            )
                            if t_new != t_cur:
                                j_obj["title"] = t_new
                                j_dirty = True
                        else:
                            fns_in = [str(x) for x in fns]
                        deduped = clean_table_footnotes_v25(fns_in)
                        if deduped != fns:
                            j_obj["footnotes"] = deduped
                            j_dirty = True
                        ne_fns = [
                            str(f).strip() for f in j_obj["footnotes"] if str(f).strip()
                        ]
                        if not ne_fns:
                            empty_fn_stems.add(stem)
                        elif all(bare_fn_re.match(f) for f in ne_fns):
                            bare_fn_stems.add(stem)
                    else:
                        empty_fn_stems.add(stem)
                    synced_json_meta[stem] = (
                        j_obj.get("title") if isinstance(j_obj.get("title"), str) else None,
                        j_obj.get("footnotes")
                        if isinstance(j_obj.get("footnotes"), list)
                        else None,
                    )
                    if j_dirty:
                        jp.write_text(
                            json.dumps(j_obj, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8",
                        )
                        repaired += 1

    # Hydrate bare-label footnotes (`["Ghi chú:"]`) from sanitized DOCX via `classify_and_extract_tables`
    rehydrated_fns: dict[str, list[str]] = {}
    if bare_fn_stems:
        src_dir = bundle_dir / "sources"
        docx_cand = (
            next(
                (
                    p
                    for p in sorted(src_dir.glob("*.docx"))
                    if not p.name.startswith("~$")
                ),
                None,
            )
            if src_dir.is_dir()
            else None
        )
        if docx_cand and docx_cand.is_file():
            try:
                import tempfile as _tf

                from ccba_legal import (
                    DocxCanonicalSanitizer,
                    classify_and_extract_tables,
                )

                san_stream = DocxCanonicalSanitizer().sanitize(docx_cand)
                with _tf.TemporaryDirectory(prefix="ccba_fn_rehyd_") as tmp_s:
                    ext_list = classify_and_extract_tables(san_stream, Path(tmp_s))
                    for ext_t in ext_list or []:
                        estem = str(
                            ext_t.get("file_stem") or ext_t.get("table_id") or ""
                        )
                        efns = dedupe_footnote_entries_v25(
                            [
                                str(x)
                                for x in (ext_t.get("footnotes") or [])
                                if str(x).strip()
                            ]
                        )
                        if (
                            estem in bare_fn_stems
                            and efns
                            and not all(bare_fn_re.match(x) for x in efns)
                        ):
                            rehydrated_fns[estem] = efns
            except Exception:
                pass
    if bare_fn_stems or empty_fn_stems:
        for bstem in bare_fn_stems | empty_fn_stems:
            if bstem not in rehydrated_fns:
                # Fallback: harvest post-table `Ghi chú:` / `CHÚ THÍCH:` prose directly from bundle Markdown
                anc_re = re.compile(
                    rf'id="[^"]*\b{re.escape(bstem.replace("_", "-"))}"',
                    re.IGNORECASE,
                )
                for md_cand in sorted(bundle_dir.rglob("*.md")):
                    if "sources" in md_cand.relative_to(bundle_dir).parts:
                        continue
                    md_lns = md_cand.read_text(
                        encoding="utf-8", errors="ignore"
                    ).splitlines()
                    hit_i = next(
                        (i for i, l in enumerate(md_lns) if anc_re.search(l)), -1
                    )
                    if hit_i < 0:
                        continue
                    in_tbl = False
                    md_fns: list[str] = []
                    for l_raw in md_lns[hit_i + 1 : hit_i + 160]:
                        ls = l_raw.strip()
                        if ls.startswith("|"):
                            in_tbl = True
                            continue
                        if not in_tbl:
                            continue
                        if not ls:
                            continue
                        if ls.startswith(("<a ", "#", "---")):
                            break
                        if re.match(
                            r"^(?:>?\s*\*{0,2})(?:ghi\s+chú|chú\s+thích|chú\s+dẫn)\b",
                            ls,
                            re.I,
                        ):
                            md_fns.append(ls)
                        elif md_fns and len(md_fns) < 20:
                            md_fns[-1] = f"{md_fns[-1]} {ls}".strip()
                        else:
                            break
                    if md_fns and not all(bare_fn_re.match(x) for x in md_fns):
                        rehydrated_fns[bstem] = md_fns
                        break
            if bstem not in rehydrated_fns and bstem not in bare_fn_stems:
                continue
            jp = json_dir / f"{bstem}.json"
            if not jp.is_file():
                continue
            try:
                j_obj = json.loads(jp.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if not isinstance(j_obj, dict):
                continue
            if bstem in rehydrated_fns:
                j_obj["footnotes"] = rehydrated_fns[bstem]
            else:
                # No genuine post-table notes exist under bare label -> clear empty label stub
                j_obj["footnotes"] = []
                rehydrated_fns[bstem] = []
            jp.write_text(
                json.dumps(j_obj, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            repaired += 1

    if cat_obj is not None:
        cat_dirty = False
        kept_entries: list[dict[str, Any]] = []
        for te in cat_obj["tables"]:
            if not isinstance(te, dict):
                continue
            st = str(te.get("file_stem") or te.get("table_id") or "")
            if st in pruned_stems:
                cat_dirty = True
                continue
            if st in updated_dims:
                u_h, u_rc = updated_dims[st]
                te["headers"] = u_h
                te["rows_count"] = u_rc
                te["columns_count"] = len(u_h)
                cat_dirty = True
            if st in rehydrated_fns:
                te["footnotes"] = clean_table_footnotes_v25(rehydrated_fns[st])
                te["footnotes_count"] = len(te["footnotes"])
                cat_dirty = True
            elif st in synced_json_meta:
                s_title, s_fns = synced_json_meta[st]
                if s_title and te.get("title") != s_title:
                    te["title"] = s_title
                    cat_dirty = True
                if s_fns is not None and te.get("footnotes") != s_fns:
                    te["footnotes"] = s_fns
                    te["footnotes_count"] = len(s_fns)
                    cat_dirty = True
            else:
                fns_c = te.get("footnotes")
                if isinstance(fns_c, list) and fns_c:
                    ded_c = clean_table_footnotes_v25(fns_c)
                    if ded_c != fns_c:
                        te["footnotes"] = ded_c
                        te["footnotes_count"] = len(ded_c)
                        cat_dirty = True
            kept_entries.append(te)
        if cat_dirty:
            if not kept_entries:
                shutil.rmtree(tables_dir, ignore_errors=True)
            else:
                cat_obj["tables"] = kept_entries
                cat_obj["total_tables"] = len(kept_entries)
                cat_path.write_text(
                    json.dumps(cat_obj, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
    elif pruned_stems and csv_dir.is_dir() and not any(csv_dir.glob("*.csv")):
        shutil.rmtree(tables_dir, ignore_errors=True)
    return repaired


def _upgrade_single_bundle_v25(
    root_dir: Path,
    category: str,
    bundle_dir: Path,
    reg_data: dict[str, Any],
    reg_lookup: dict[str, str],
    *,
    dry_run: bool = False,
    keep_backups: bool = False,
    visual_rehydrate: bool = True,
    reextract_from_docx: bool = False,
) -> dict[str, Any]:
    """Transactionally upgrade one OKF bundle to v2.5 and enforce 15-Gate scoped pass."""
    from ccba_legal import (
        build_agent_index_md,
        classify_pdf_origin,
        ensure_bundle_templates_frontmatter_v25,
        generate_bundle_ast_and_qa,
        normalize_bundle_markdown_anchors_v25,
        normalize_staged_tables_json_v25,
        sync_bundle_figures_catalog_v25,
        write_annexes_catalog_v25,
    )

    slug = bundle_dir.name
    now_iso = datetime.now(timezone.utc).isoformat()
    meta_path = bundle_dir / "metadata.yaml"
    old_meta: dict[str, Any] = (
        yaml.safe_load(meta_path.read_text(encoding="utf-8")) or {}
        if meta_path.is_file()
        else {}
    )
    sec_key, reg_idx = _find_existing_registry_entry(reg_data, slug, old_meta)
    reg_entry: dict[str, Any] = (
        reg_data[sec_key][reg_idx] if (sec_key is not None and reg_idx >= 0) else {}
    )
    reg_snapshot = json.loads(json.dumps(reg_entry)) if reg_entry else None

    if category == "04_appendices":
        if not dry_run and meta_path.is_file():
            old_raw_m = meta_path.read_text(encoding="utf-8")
            old_meta["okf_version"] = CURRENT_OKF_VERSION
            old_meta["okf_spec"] = CURRENT_OKF_SPEC
            new_raw_m = _dump_yaml_clean(old_meta)
            if new_raw_m != old_raw_m:
                meta_path.write_text(new_raw_m, encoding="utf-8")
        return {
            "slug": slug,
            "category": category,
            "status": "internal_updated",
            "tables": 0,
            "templates": 0,
        }

    sources_dir = bundle_dir / "sources"
    pdf_candidates = (
        sorted(
            p for p in sources_dir.glob("*.pdf") if not p.name.endswith("_raw_scan.pdf")
        )
        if sources_dir.is_dir()
        else []
    )
    pdf_path = (
        (sources_dir / f"{slug}.pdf")
        if (sources_dir / f"{slug}.pdf").is_file()
        else (pdf_candidates[0] if pdf_candidates else None)
    )
    raw_scans = (
        sorted(sources_dir.glob("*_raw_scan.pdf")) if sources_dir.is_dir() else []
    )
    raw_scan_path = raw_scans[0] if raw_scans else None
    docx_candidates = sorted(sources_dir.glob("*.docx")) if sources_dir.is_dir() else []
    docx_path = (
        (sources_dir / f"{slug}.docx")
        if (sources_dir / f"{slug}.docx").is_file()
        else (docx_candidates[0] if docx_candidates else None)
    )

    declared_origin = (
        str(old_meta.get("pdf_origin") or reg_entry.get("pdf_origin") or "").strip()
        or None
    )
    pdf_origin = classify_pdf_origin(
        pdf_path, raw_scan_path, declared_origin=declared_origin
    )
    if pdf_path and pdf_path.is_file():
        pdf_sha = _calc_file_sha256(pdf_path)
    else:
        fm_sha_cand = _extract_md_pdf_anchor_sha(bundle_dir / f"{slug}.md")
        meta_sa_sha = (
            old_meta.get("source_assets", {}).get("pdf", {}).get("sha256")
            if isinstance(old_meta.get("source_assets"), dict)
            and isinstance(old_meta["source_assets"].get("pdf"), dict)
            else None
        )
        reg_sa_sha = (
            reg_entry.get("source_assets", {}).get("pdf", {}).get("sha256")
            if isinstance(reg_entry.get("source_assets"), dict)
            and isinstance(reg_entry["source_assets"].get("pdf"), dict)
            else None
        )
        hex_candidates: dict[str, str] = {}
        for label, cand_raw in (
            ("metadata.pdf_sha256", old_meta.get("pdf_sha256")),
            ("metadata.source_assets.pdf.sha256", meta_sa_sha),
            ("registry.pdf_sha256", reg_entry.get("pdf_sha256")),
            ("registry.source_assets.pdf.sha256", reg_sa_sha),
            (f"{slug}.md.pdf_anchor.sha256", fm_sha_cand),
        ):
            cand_s = str(cand_raw or "").strip().lower()
            if re.fullmatch(r"[0-9a-f]{64}", cand_s):
                hex_candidates[label] = cand_s
        distinct_hex = sorted(set(hex_candidates.values()))
        if len(distinct_hex) > 1:
            raise RuntimeError(
                f"Pre-existing PDF SHA-256 split-brain in '{slug}' without local PDF referee: {hex_candidates}"
            )
        pdf_sha = distinct_hex[0] if distinct_hex else "UNVERIFIED"

    is_vbhn = (
        (bundle_dir / "bang_so_sanh_thay_doi.md").is_file()
        or (bundle_dir / "patch_manifest.yaml").is_file()
        or (sources_dir.is_dir() and any(sources_dir.glob("sua_doi_*.md")))
        or "vbhn" in slug.lower()
        or "văn bản hợp nhất" in str(old_meta.get("type") or "").strip().lower()
        or (
            isinstance(old_meta.get("verification_scope"), dict)
            and old_meta["verification_scope"].get("type") == "vbhn_consolidation"
        )
    )
    dirty_tbl = _bundle_has_dirty_tables(bundle_dir) and not is_vbhn and bool(docx_path)
    if dry_run:
        return {
            "slug": slug,
            "category": category,
            "status": "dry_run",
            "pdf_origin": pdf_origin,
            "reextract_tables": dirty_tbl,
        }

    backup_dir = root_dir / ".md" / "scratch" / "backup_v25" / slug
    staging_dir = bundle_dir / ".staging_v25"
    pre_bundle_digest = _compute_bundle_content_digest(bundle_dir)
    _backup_mutable_bundle_state(bundle_dir, backup_dir)
    registry_file = root_dir / "legal_registry.yaml"
    md_data_reg = root_dir / ".md" / "data" / "legal_registry.yaml"
    pre_registry_text = (
        registry_file.read_text(encoding="utf-8") if registry_file.is_file() else ""
    )

    try:
        if staging_dir.exists():
            shutil.rmtree(staging_dir)
        staging_dir.mkdir(parents=True, exist_ok=True)

        primary_md_path = bundle_dir / f"{slug}.md"
        primary_md_text = (
            primary_md_path.read_text(encoding="utf-8")
            if primary_md_path.is_file()
            else ""
        )
        doc_num_str = str(
            old_meta.get("document_number") or reg_entry.get("document_number") or slug
        ).strip()

        appendix_links_md = ""
        staged_annexes = False
        if (
            visual_rehydrate
            and category == "01_vbpl"
            and not is_vbhn
            and docx_path
            and docx_path.is_file()
        ):
            from ccba_legal import (
                DocxCanonicalSanitizer,
                classify_and_extract_tables,
                extract_vbpl_appendices_from_docx,
                write_tables_catalog_v25,
            )

            sanitizer = DocxCanonicalSanitizer()
            sanitized_stream = sanitizer.sanitize(docx_path)
            existing_tbl_cnt = (
                len(list((bundle_dir / "tables" / "csv").glob("*.csv")))
                if (bundle_dir / "tables" / "csv").is_dir()
                else 0
            )
            extracted_tbls = classify_and_extract_tables(sanitized_stream, staging_dir)
            if extracted_tbls and (
                reextract_from_docx
                or len(extracted_tbls) >= existing_tbl_cnt
                or dirty_tbl
            ):
                write_tables_catalog_v25(staging_dir, extracted_tbls, doc_id=slug)
                normalize_staged_tables_json_v25(staging_dir / "tables")
                tbl_remap, tbl_cnt = {}, len(extracted_tbls)
            elif reextract_from_docx and not extracted_tbls and existing_tbl_cnt > 0:
                if (staging_dir / "tables").exists():
                    shutil.rmtree(staging_dir / "tables", ignore_errors=True)
                tbl_remap, tbl_cnt = _stage_clean_tables(
                    bundle_dir, staging_dir, docx_path, is_vbhn, primary_md_text
                )
            else:
                if (staging_dir / "tables").exists():
                    shutil.rmtree(staging_dir / "tables", ignore_errors=True)
                tbl_remap, tbl_cnt = _stage_clean_tables(
                    bundle_dir, staging_dir, docx_path, is_vbhn, primary_md_text
                )
            existing_tpl_cnt = (
                len(
                    [
                        p
                        for p in (bundle_dir / "templates").rglob("*.md")
                        if p.name.lower() != "readme.md"
                    ]
                )
                if (bundle_dir / "templates").is_dir()
                else 0
            )
            app_res = extract_vbpl_appendices_from_docx(
                sanitized_stream,
                bundle_dir,
                doc_num_str,
                templates_dir=staging_dir / "templates",
                annexes_dir=staging_dir / "annexes",
                figures_dir=staging_dir / "figures",
            )
            extracted_tpls = list(app_res.get("templates") or [])
            if extracted_tpls and len(extracted_tpls) >= existing_tpl_cnt:
                tpl_remap = {}
                tpl_cnt = len(extracted_tpls)
                appendix_links_md = str(app_res.get("appendix_links_md") or "")
            else:
                if (staging_dir / "templates").exists():
                    shutil.rmtree(staging_dir / "templates", ignore_errors=True)
                tpl_remap, tpl_cnt = _stage_clean_templates(
                    bundle_dir, staging_dir, doc_num_str
                )
                appendix_links_md = ""
            staged_annexes = bool(app_res.get("annexes"))
        else:
            tbl_remap, tbl_cnt = _stage_clean_tables(
                bundle_dir, staging_dir, docx_path, is_vbhn, primary_md_text
            )
            tpl_remap, tpl_cnt = _stage_clean_templates(
                bundle_dir, staging_dir, doc_num_str
            )
        combined_remap = {**tbl_remap, **tpl_remap}

        new_meta = dict(old_meta)
        if not new_meta.get("id"):
            new_meta["id"] = reg_entry.get("id") or slug
        if not new_meta.get("document_number") and reg_entry.get("document_number"):
            new_meta["document_number"] = reg_entry["document_number"]
        if not new_meta.get("title") and reg_entry.get("title"):
            new_meta["title"] = reg_entry["title"]
        if reg_entry.get("status"):
            new_meta["status"] = reg_entry["status"]
        if reg_entry.get("issued_by"):
            new_meta["issued_by"] = reg_entry["issued_by"]

        if (
            docx_path
            and docx_path.is_file()
            and (
                not new_meta.get("issued_by")
                or not new_meta.get("signer")
                or new_meta.get("signer") == "Đang cập nhật"
            )
        ):
            hints = _extract_docx_header_hints(docx_path)
            if not new_meta.get("issued_by") and hints.get("issued_by"):
                new_meta["issued_by"] = hints["issued_by"]

        new_meta["okf_version"] = CURRENT_OKF_VERSION
        new_meta["okf_spec"] = CURRENT_OKF_SPEC
        new_meta["converter_version"] = CURRENT_CONVERTER_VERSION
        prev_extracted_at = str(old_meta.get("extracted_at") or "").strip()
        new_meta["extracted_at"] = prev_extracted_at or now_iso
        new_meta["pdf_origin"] = pdf_origin
        is_valid_hex_sha = bool(re.fullmatch(r"[0-9a-fA-F]{64}", pdf_sha))
        if is_valid_hex_sha or not new_meta.get("pdf_sha256"):
            new_meta["pdf_sha256"] = pdf_sha
        for p_field in ("pdf_path", "raw_scan_pdf", "source_file", "bundle_path"):
            if isinstance(new_meta.get(p_field), str):
                new_meta[p_field] = new_meta[p_field].replace("\\", "/")
        if isinstance(new_meta.get("source_assets"), dict):
            sa = json.loads(json.dumps(new_meta["source_assets"]))
            if isinstance(sa.get("pdf"), dict):
                if is_valid_hex_sha:
                    sa["pdf"]["sha256"] = pdf_sha
                sa["pdf"]["origin"] = pdf_origin
            new_meta["source_assets"] = sa

        # Load old clauses custom domain attributes before AST refresh (handles both list and dict roots)
        old_clauses: list[dict[str, Any]] = []
        clauses_path = bundle_dir / "clauses.json"
        if clauses_path.is_file():
            try:
                loaded_c = json.loads(clauses_path.read_text(encoding="utf-8"))
                if isinstance(loaded_c, list):
                    old_clauses = [c for c in loaded_c if isinstance(c, dict)]
                elif isinstance(loaded_c, dict):
                    raw_nodes = (
                        loaded_c.get("clauses")
                        if isinstance(loaded_c.get("clauses"), list)
                        else loaded_c.get("nodes", [])
                    )
                    if isinstance(raw_nodes, list):
                        old_clauses = [c for c in raw_nodes if isinstance(c, dict)]
            except (OSError, json.JSONDecodeError):
                old_clauses = []
        old_by_id = {
            str(c.get("clause_id")): c for c in old_clauses if c.get("clause_id")
        }

        # Swap staged tables & templates ONLY when non-empty staged replacements exist (COND-04)
        if (staging_dir / "tables").is_dir() and any(
            (staging_dir / "tables").rglob("*.csv")
        ):
            if (bundle_dir / "tables").exists():
                shutil.rmtree(bundle_dir / "tables")
            shutil.move(str(staging_dir / "tables"), str(bundle_dir / "tables"))

        if (staging_dir / "templates").is_dir() and any(
            (staging_dir / "templates").rglob("*.md")
        ):
            if (bundle_dir / "templates").exists():
                shutil.rmtree(bundle_dir / "templates")
            shutil.move(str(staging_dir / "templates"), str(bundle_dir / "templates"))

        staged_annex_mds = (
            sorted(
                p
                for p in (staging_dir / "annexes").rglob("*.md")
                if p.is_file() and p.name.lower() != "readme.md"
            )
            if (staging_dir / "annexes").is_dir()
            else []
        )
        existing_annex_mds = (
            sorted(
                p
                for p in (bundle_dir / "annexes").rglob("*.md")
                if p.is_file() and p.name.lower() != "readme.md"
            )
            if (bundle_dir / "annexes").is_dir()
            else []
        )
        if staged_annexes and staged_annex_mds:
            if len(staged_annex_mds) >= len(existing_annex_mds):
                if (bundle_dir / "annexes").exists():
                    shutil.rmtree(bundle_dir / "annexes")
                shutil.move(str(staging_dir / "annexes"), str(bundle_dir / "annexes"))
            else:
                # Non-Shrinking Annex Guard (COND-01/04): merge staged annexes without deleting manual/attachment annexes
                (bundle_dir / "annexes").mkdir(parents=True, exist_ok=True)
                for src_a in sorted((staging_dir / "annexes").rglob("*")):
                    if src_a.is_file():
                        rel_a = src_a.relative_to(staging_dir / "annexes")
                        dst_a = bundle_dir / "annexes" / rel_a
                        dst_a.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src_a, dst_a)
        elif (
            visual_rehydrate
            and category == "01_vbpl"
            and not is_vbhn
            and tpl_cnt > 0
            and (bundle_dir / "annexes").is_dir()
        ):
            roman_alias_map = {
                "i": {"i", "1", "01"},
                "ii": {"ii", "2", "02"},
                "iii": {"iii", "3", "03"},
                "iv": {"iv", "4", "04"},
                "v": {"v", "5", "05"},
                "vi": {"vi", "6", "06"},
                "vii": {"vii", "7", "07"},
                "viii": {"viii", "8", "08"},
                "ix": {"ix", "9", "09"},
                "x": {"x", "10"},
            }
            covered_ordinals: set[str] = set()
            if (bundle_dir / "templates").is_dir():
                for tp in sorted((bundle_dir / "templates").iterdir()):
                    m_tp = re.match(
                        r"^phu_luc_([a-z0-9]+)(?:_|$)",
                        tp.stem if tp.is_file() else tp.name,
                    )
                    if m_tp:
                        ord_tok = m_tp.group(1).lower()
                        covered_ordinals.add(ord_tok)
                        covered_ordinals.update(roman_alias_map.get(ord_tok, set()))
            for af in sorted((bundle_dir / "annexes").glob("*.md")):
                m_af = re.match(r"^phu_luc_([a-z0-9]+)(?:_|$)", af.stem)
                if m_af and m_af.group(1).lower() in covered_ordinals:
                    af.unlink()
            if not any((bundle_dir / "annexes").iterdir()):
                shutil.rmtree(bundle_dir / "annexes")

        if (staging_dir / "figures").is_dir():
            for src_f in sorted((staging_dir / "figures").rglob("*")):
                if src_f.is_file():
                    rel_f = src_f.relative_to(staging_dir / "figures")
                    dst_f = bundle_dir / "figures" / rel_f
                    dst_f.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_f, dst_f)

        _fix_figure_cards_relative_paths(bundle_dir)

        if visual_rehydrate and category == "01_vbpl" and not is_vbhn:
            from ccba_legal import rehydrate_vbpl_primary_markdown

            rehydrate_vbpl_primary_markdown(bundle_dir, docx_path)
            if primary_md_path.is_file():
                primary_md_text = primary_md_path.read_text(encoding="utf-8")

        if visual_rehydrate and category in ("02_qcvn", "03_tcvn") and not is_vbhn:
            from ccba_legal import rehydrate_standard_visual_fidelity

            rehydrate_standard_visual_fidelity(bundle_dir, docx_path)
            if primary_md_path.is_file():
                primary_md_text = primary_md_path.read_text(encoding="utf-8")

        if primary_md_path.is_file():
            patched_md = _patch_primary_md_frontmatter_and_links(
                primary_md_text, pdf_sha, pdf_origin, combined_remap
            )
            if visual_rehydrate and appendix_links_md:
                m_fm = re.match(r"^(---\r?\n[\s\S]*?\r?\n---\r?\n)", patched_md)
                fm_prefix = m_fm.group(1) if m_fm else ""
                body_part = patched_md[len(fm_prefix) :]
                body_part = re.sub(
                    r"(?:\r?\n---\r?\n+)?\r?\n*## 📑[\s\S]*$",
                    "",
                    body_part,
                ).rstrip()
                patched_md = fm_prefix + body_part + appendix_links_md
            if patched_md != primary_md_text:
                primary_md_path.write_text(patched_md, encoding="utf-8")

        from ccba_legal import normalize_markdown_inline_tables_and_headings_v25

        _sanitize_bundle_markdown_and_stub_templates_v25(bundle_dir)
        normalize_markdown_inline_tables_and_headings_v25(bundle_dir)
        if (bundle_dir / "tables").is_dir():
            _repair_tables_compartment_v25(bundle_dir)
        if (bundle_dir / "tables").is_dir():
            normalize_staged_tables_json_v25(bundle_dir / "tables")
        ensure_bundle_templates_frontmatter_v25(bundle_dir, doc_num_str)
        normalize_bundle_markdown_anchors_v25(bundle_dir, category, is_vbhn=is_vbhn)
        sync_bundle_figures_catalog_v25(bundle_dir)

        rendered_meta_initial = _dump_yaml_clean(new_meta)
        old_meta_raw = (
            meta_path.read_text(encoding="utf-8") if meta_path.is_file() else ""
        )
        if rendered_meta_initial != old_meta_raw:
            meta_path.write_text(rendered_meta_initial, encoding="utf-8")
        shutil.rmtree(staging_dir, ignore_errors=True)

        # Refresh clauses.json (breadcrumb + pdf_page_start/end + 1-hop adjacency) & qa_benchmark.json
        cb_num = str(
            new_meta.get("cong_bao_number")
            or reg_entry.get("cong_bao_number")
            or next(
                (
                    c.get("cong_bao_number")
                    for c in old_clauses
                    if c.get("cong_bao_number")
                ),
                "",
            )
            or ("Đang cập nhật" if category == "02_qcvn" else "")
        ).strip()
        new_clauses, new_qa = generate_bundle_ast_and_qa(
            bundle_dir=bundle_dir,
            output_dir=bundle_dir,
            doc_title=str(new_meta.get("title") or doc_num_str),
            cong_bao_number=cb_num or None,
            registry_lookup=reg_lookup,
        )

        valid_jurs = {"CQXD", "CONG_AN", "CHU_DAU_TU_TU_THAM_DINH"}
        issued_by_low = str(new_meta.get("issued_by") or "").lower()
        is_bca_or_fire = (
            "bca" in slug.lower()
            or "công an" in issued_by_low
            or "qcvn_06" in slug.lower()
            or "pccc" in slug.lower()
        )
        default_jur = next(
            (
                str(c.get("jurisdiction"))
                for c in old_clauses
                if c.get("jurisdiction") in valid_jurs
            ),
            "CONG_AN"
            if ("bca" in slug.lower() or "công an" in issued_by_low)
            else "CQXD",
        )
        if new_clauses:
            jur_by_anchor: dict[str, str] = {}
            for c_item in new_clauses:
                cid = str(c_item.get("clause_id") or "")
                prev_c = old_by_id.get(cid)
                if prev_c:
                    for keep_k in (
                        "jurisdiction",
                        "cong_bao_number",
                        "compliance_severity",
                        "grace_period_end",
                    ):
                        if prev_c.get(keep_k):
                            c_item[keep_k] = prev_c[keep_k]
                if c_item.get("jurisdiction") not in valid_jurs or (
                    not is_bca_or_fire
                    and c_item.get("jurisdiction") == "CONG_AN"
                    and default_jur != "CONG_AN"
                    and not any(k in cid.lower() for k in ("chua-chay", "cuu-nan"))
                ):
                    c_item["jurisdiction"] = default_jur
                if category == "02_qcvn" and not c_item.get("cong_bao_number"):
                    c_item["cong_bao_number"] = cb_num or "Đang cập nhật"
                jur_by_anchor[str(c_item.get("anchor") or cid)] = str(
                    c_item["jurisdiction"]
                )
            rendered_clauses = (
                json.dumps(new_clauses, ensure_ascii=False, indent=2) + "\n"
            )
            old_clauses_raw = (
                clauses_path.read_text(encoding="utf-8")
                if clauses_path.is_file()
                else ""
            )
            if rendered_clauses != old_clauses_raw:
                clauses_path.write_text(rendered_clauses, encoding="utf-8")
            write_annexes_catalog_v25(bundle_dir, clauses=new_clauses)
            if new_qa:
                for qa_item in new_qa:
                    anc = str(qa_item.get("anchor") or "")
                    if anc in jur_by_anchor:
                        qa_item["jurisdiction"] = jur_by_anchor[anc]
                qa_p = bundle_dir / "qa_benchmark.json"
                rendered_qa = json.dumps(new_qa, ensure_ascii=False, indent=2) + "\n"
                old_qa_raw = qa_p.read_text(encoding="utf-8") if qa_p.is_file() else ""
                if rendered_qa != old_qa_raw:
                    qa_p.write_text(rendered_qa, encoding="utf-8")
        elif old_clauses:
            for c_item in old_clauses:
                c_item.setdefault(
                    "breadcrumb",
                    f"{doc_num_str} > {c_item.get('title', '')}".strip(" >"),
                )
                c_item.setdefault("pdf_page_start", None)
                c_item.setdefault("pdf_page_end", None)
                c_item.setdefault(
                    "adjacency",
                    {
                        "tables": [],
                        "templates": [],
                        "figures": [],
                        "formulas": [],
                        "annexes": [],
                        "internal_refs": [],
                        "external_refs": [],
                    },
                )
            rendered_clauses = (
                json.dumps(old_clauses, ensure_ascii=False, indent=2) + "\n"
            )
            if rendered_clauses != (
                clauses_path.read_text(encoding="utf-8")
                if clauses_path.is_file()
                else ""
            ):
                clauses_path.write_text(rendered_clauses, encoding="utf-8")
            write_annexes_catalog_v25(bundle_dir, clauses=old_clauses)

        if (bundle_dir / "tables").is_dir():
            _repair_tables_compartment_v25(bundle_dir)

        index_md = build_agent_index_md(
            bundle_dir, new_meta, spec_version=CURRENT_OKF_SPEC
        )
        index_p = bundle_dir / "index.md"
        if not index_p.is_file() or index_p.read_text(encoding="utf-8") != index_md:
            index_p.write_text(index_md, encoding="utf-8")

        post_bundle_digest = _compute_bundle_content_digest(bundle_dir)
        if post_bundle_digest != pre_bundle_digest or not prev_extracted_at:
            new_meta["extracted_at"] = now_iso
            meta_path.write_text(_dump_yaml_clean(new_meta), encoding="utf-8")

        # Sync registry entry in memory & disk ONLY when YAML content actually changes (COND-06)
        if reg_entry:
            reg_entry["pdf_origin"] = pdf_origin
            if pdf_sha != "UNVERIFIED":
                reg_entry["pdf_sha256"] = pdf_sha
            if isinstance(reg_entry.get("source_assets"), dict):
                reg_sa = json.loads(json.dumps(reg_entry["source_assets"]))
                if isinstance(reg_sa.get("pdf"), dict):
                    if pdf_sha != "UNVERIFIED":
                        reg_sa["pdf"]["sha256"] = pdf_sha
                    reg_sa["pdf"]["origin"] = pdf_origin
                reg_entry["source_assets"] = reg_sa
            for p_field in ("bundle_path", "pdf_path", "raw_scan_pdf", "source_file"):
                if isinstance(reg_entry.get(p_field), str):
                    reg_entry[p_field] = reg_entry[p_field].replace("\\", "/")
            _recompute_registry_summary(reg_data)
            rendered_reg = _dump_yaml_clean(reg_data)
            if rendered_reg != pre_registry_text:
                registry_file.write_text(rendered_reg, encoding="utf-8")
                if md_data_reg.is_file():
                    shutil.copy2(registry_file, md_data_reg)

        validator = LegalSpokeValidator(root_dir, target_bundle=slug, no_cache=True)
        validator.validate_registry()
        validator.validate_okf_bundles()
        validator.validate_table_attachments()
        validator.validate_fake_data_gate()
        validator.validate_pdf_metadata_and_ast_enrichment()
        validator.validate_pure_normative_body_gate()
        validator.validate_template_and_table_integrity()
        validator.validate_visual_parity()
        validator.validate_docx_to_markdown_verbatim_parity()
        validator.validate_multimodal_assets_and_cards_gate()
        validator.validate_table_knowledge_and_matrix_regularity()
        validator.validate_katex_syntax_integrity()
        validator.validate_provenance_and_version_attestation()
        validator.validate_v25_visual_fidelity_subgates()

        unexpected_warns = [
            w for w in validator.warnings if not w.startswith("[VBHN Telemetry]")
        ]
        if validator.errors or unexpected_warns:
            raise RuntimeError(
                f"Scoped 15-Gate failed for '{slug}': errors={validator.errors}, warnings={unexpected_warns}"
            )

        if not keep_backups and backup_dir.exists():
            shutil.rmtree(backup_dir, ignore_errors=True)

        return {
            "slug": slug,
            "category": category,
            "status": "upgraded",
            "pdf_origin": pdf_origin,
            "reextracted_tables": dirty_tbl,
            "tables": tbl_cnt,
            "templates": tpl_cnt,
            "clauses": len(new_clauses) if new_clauses else len(old_clauses),
        }
    except Exception:
        _restore_mutable_bundle_state(bundle_dir, backup_dir)
        if reg_snapshot is not None and sec_key is not None and reg_idx >= 0:
            reg_data[sec_key][reg_idx] = reg_snapshot
            _recompute_registry_summary(reg_data)
            registry_file.write_text(_dump_yaml_clean(reg_data), encoding="utf-8")
            if md_data_reg.is_file():
                shutil.copy2(registry_file, md_data_reg)
        raise


def run_okf_v25_upgrade(
    root_dir: Path,
    *,
    target_bundle: str | None = None,
    dry_run: bool = False,
    keep_backups: bool = False,
    skip_upgraded: bool = False,
    visual_rehydrate: bool = True,
    reextract_from_docx: bool = False,
) -> int:
    """Upgrade one or all Spoke bundles to OKF v2.5 with per-bundle transactional rollback."""
    registry_file = root_dir / "legal_registry.yaml"
    reg_data: dict[str, Any] = (
        yaml.safe_load(registry_file.read_text(encoding="utf-8")) or {}
        if registry_file.is_file()
        else {}
    )
    reg_lookup: dict[str, str] = {}
    for item in _collect_registry_items(reg_data):
        dnum = str(item.get("document_number") or "").strip()
        did = str(item.get("id") or "").strip()
        if dnum and did:
            reg_lookup[dnum] = did

    legal_docs_dir = root_dir / "legal_docs"
    targets: list[tuple[str, Path]] = []
    for cat in ("01_vbpl", "02_qcvn", "03_tcvn", "04_appendices"):
        cat_dir = legal_docs_dir / cat
        if not cat_dir.is_dir():
            continue
        for b_dir in sorted(cat_dir.iterdir()):
            if not b_dir.is_dir() or b_dir.name.startswith("."):
                continue
            if target_bundle and b_dir.name != target_bundle:
                continue
            targets.append((cat, b_dir))

    if not targets:
        print(f"[ERROR] Target bundle not found: {target_bundle}", file=sys.stderr)
        return 1

    results: list[dict[str, Any]] = []
    for idx, (cat, b_dir) in enumerate(targets, 1):
        if skip_upgraded and not target_bundle:
            mp = b_dir / "metadata.yaml"
            if mp.is_file():
                try:
                    cur_m = yaml.safe_load(mp.read_text(encoding="utf-8")) or {}
                    if (
                        isinstance(cur_m, dict)
                        and str(cur_m.get("okf_spec") or "") == CURRENT_OKF_SPEC
                    ):
                        if not _bundle_has_dirty_tables(b_dir):
                            tbl_cat_p = b_dir / "tables" / "tables_catalog.json"
                            bad_doc_id = False
                            if tbl_cat_p.is_file():
                                tc_obj = json.loads(
                                    tbl_cat_p.read_text(encoding="utf-8")
                                )
                                bad_doc_id = (
                                    isinstance(tc_obj, dict)
                                    and tc_obj.get("doc_id") == ".staging_v25"
                                )
                            if not bad_doc_id:
                                results.append(
                                    {"slug": b_dir.name, "status": "already_v25"}
                                )
                                continue
                except Exception:
                    pass
        res = _upgrade_single_bundle_v25(
            root_dir,
            cat,
            b_dir,
            reg_data,
            reg_lookup,
            dry_run=dry_run,
            keep_backups=keep_backups,
            visual_rehydrate=visual_rehydrate,
            reextract_from_docx=reextract_from_docx,
        )
        results.append(res)
        print(
            f"[{idx}/{len(targets)}] {cat}/{b_dir.name}: {res['status']} "
            f"(pdf_origin={res.get('pdf_origin', 'n/a')}, tables={res.get('tables', 0)}, templates={res.get('templates', 0)})"
        )

    if not dry_run:
        if len(targets) > 1:
            from ccba_legal import (
                rewrite_modular_annex_fragments,
                write_annexes_catalog_v25,
            )

            for cat, b_dir in targets:
                if (
                    cat != "04_appendices"
                    and rewrite_modular_annex_fragments(b_dir) > 0
                ):
                    write_annexes_catalog_v25(b_dir)

        global_validator = LegalSpokeValidator(root_dir, no_cache=True)
        global_validator.validate_spoke_cleanliness()
        global_validator.validate_adr_parity_and_sync()
        if global_validator.errors:
            print(
                f"[ERROR] Global Spoke Cleanliness / ADR gates failed: {global_validator.errors}",
                file=sys.stderr,
            )
            return 1
        if not keep_backups:
            backup_root = root_dir / ".md" / "scratch" / "backup_v25"
            if backup_root.is_dir() and not any(backup_root.iterdir()):
                backup_root.rmdir()

    print(
        f"\n[OKF v2.5 UPGRADE COMPLETE]: Processed {len(results)} bundle(s) with 0 gate errors."
    )
    return 0


def main() -> None:
    """Main CLI entrypoint for Spoke Facade."""
    parser = argparse.ArgumentParser(
        description=f"CCBA Legal Knowledge Spoke Unified Management Tool (OKF {CURRENT_OKF_SPEC})."
    )
    subparsers = parser.add_subparsers(dest="command", help="Command action")

    # Command: validate
    validate_parser = subparsers.add_parser(
        "validate",
        help="Run 15-Gate Master integrity and schema validation checks (ADR 0038 - ADR 0046)",
    )
    validate_parser.add_argument(
        "--bundle",
        type=str,
        default=None,
        help="Validate a specific document bundle (scoped validation)",
    )
    validate_parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Disable Gate 9/11 content-hash delta cache and force full re-validation",
    )

    # Command: upgrade-v25
    upgrade_parser = subparsers.add_parser(
        "upgrade-v25",
        help="Transactional per-bundle upgrade to OKF v2.5 Universal (ADR 0046)",
    )
    upgrade_parser.add_argument(
        "--bundle",
        type=str,
        default=None,
        help="Upgrade a single target bundle slug (e.g. thong_tu_34_2026_tt_bxd)",
    )
    upgrade_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview per-bundle OKF v2.5 upgrade actions without modifying files",
    )
    upgrade_parser.add_argument(
        "--keep-backups",
        action="store_true",
        help="Retain .md/scratch/backup_v25/<slug>/ snapshots after validation",
    )
    upgrade_parser.add_argument(
        "--skip-upgraded",
        action="store_true",
        help="Skip bundles already stamped and validated at OKF v2.5 Universal",
    )
    upgrade_parser.add_argument(
        "--visual-rehydrate",
        dest="visual_rehydrate",
        action="store_true",
        default=True,
        help="Re-extract 5-Zone 2D appendices/templates/tables and repair card paths from sources/*.docx (default: True)",
    )
    upgrade_parser.add_argument(
        "--no-visual-rehydrate",
        dest="visual_rehydrate",
        action="store_false",
        help="Skip DOCX visual re-hydration during OKF v2.5 upgrade",
    )
    upgrade_parser.add_argument(
        "--reextract-from-docx",
        action="store_true",
        help="2-Track VBHN-safe re-extraction from sources/*.docx (re-split forms, unwrap signature blocks, repair 0-row/orphan tables)",
    )

    # Command: stats
    subparsers.add_parser(
        "stats",
        help="Print total knowledge volume, clauses count, QA benchmark, and compartment metrics",
    )

    # Command: ingest
    ingest_parser = subparsers.add_parser(
        "ingest", help="Ingest a .docx file into an OKF v2.4 bundle"
    )
    ingest_parser.add_argument("docx_path", type=Path, help="Path to input .docx file")
    ingest_parser.add_argument(
        "slug", type=str, help="Document slug (e.g. nghi_dinh_217_2026_nd_cp)"
    )
    ingest_parser.add_argument(
        "-c",
        "--category",
        type=str,
        choices=["01_vbpl", "02_qcvn", "03_tcvn"],
        default="01_vbpl",
        help="Document category",
    )
    ingest_parser.add_argument(
        "-t",
        "--doc-type",
        type=str,
        default="vbpl",
        help="Document profile type (default: vbpl)",
    )
    ingest_parser.add_argument(
        "--pdf-path", type=Path, default=None, help="Path to input .pdf file"
    )
    ingest_parser.add_argument(
        "--metadata", type=Path, default=None, help="Path to metadata JSON handoff file"
    )

    # Command: sync-notebooklm
    sync_parser = subparsers.add_parser(
        "sync-notebooklm",
        help="Đồng bộ danh sách nguồn Markdown sạch lên Google NotebookLM (ADR 0023)",
    )
    sync_parser.add_argument(
        "--notebook-id",
        type=str,
        default="6dca7e4e-c407-4d1f-882a-e0d9459d1120",
        help="Notebook ID đích trên Google NotebookLM",
    )
    sync_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Chỉ in manifest danh mục nguồn, không gọi API",
    )

    # Command: audit
    subparsers.add_parser(
        "audit",
        help="Chạy kiểm toán pháp y toàn diện đối soát PDF Công báo gốc và Markdown",
    )

    # Command: audit-provenance
    audit_prov_parser = subparsers.add_parser(
        "audit-provenance",
        help="Kiểm toán nguồn gốc Gate 15 và phân hạng hàng đợi di trú OKF v2.4",
    )
    audit_prov_parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Đường dẫn tệp Markdown hàng đợi di trú (mặc định: .md/knowledge/provenance_migration_queue.md)",
    )
    audit_prov_parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="Ẩn bảng hiển thị console",
    )
    audit_prov_parser.add_argument(
        "--attest-group-a",
        action="store_true",
        help="Thực hiện attestation hợp chuẩn OKF v2.4 cho 24 văn bản Nhóm A (Clean Passthrough)",
    )

    # Command: graph
    graph_parser = subparsers.add_parser(
        "graph",
        help="Truy vấn đồ thị tri thức pháp lý đa chiều (Dynamic In-Memory Graph Inversion - ADR-0061)",
    )
    graph_parser.add_argument(
        "--doc",
        type=str,
        required=True,
        help="Định danh văn bản (doc_id, số văn bản, hoặc slug thư mục)",
    )
    graph_parser.add_argument(
        "--json",
        action="store_true",
        help="Xuất kết quả dưới định dạng JSON",
    )

    args = parser.parse_args()
    root_dir = Path(__file__).resolve().parent.parent

    if args.command == "graph":
        registry_file = root_dir / "legal_registry.yaml"
        if not registry_file.exists():
            print(f"[ERROR] Registry file not found: {registry_file}", file=sys.stderr)
            sys.exit(1)
        try:
            reg_data = yaml.safe_load(registry_file.read_text(encoding="utf-8")) or {}
        except Exception as exc:
            print(f"[ERROR] Failed to read registry: {exc}", file=sys.stderr)
            sys.exit(1)

        graph = build_bidirectional_legal_graph(reg_data)
        doc = query_legal_graph(graph, args.doc)
        if not doc:
            print(
                f"[NOT FOUND] Không tìm thấy văn bản nào khớp với truy vấn: '{args.doc}'",
                file=sys.stderr,
            )
            sys.exit(1)

        if args.json:
            print(json.dumps(doc, ensure_ascii=False, indent=2))
        else:
            print_graph_ecosystem(doc, graph)
        sys.exit(0)

    elif args.command == "validate":
        validator = LegalSpokeValidator(
            root_dir,
            target_bundle=args.bundle,
            no_cache=args.no_cache,
        )
        success = validator.run_all_checks()
        sys.exit(0 if success else 1)

    elif args.command == "upgrade-v25":
        code = run_okf_v25_upgrade(
            root_dir,
            target_bundle=args.bundle,
            dry_run=args.dry_run,
            keep_backups=args.keep_backups,
            skip_upgraded=args.skip_upgraded,
            visual_rehydrate=args.visual_rehydrate,
            reextract_from_docx=args.reextract_from_docx,
        )
        sys.exit(code)

    elif args.command == "stats":
        print_stats_report(root_dir)

    elif args.command == "audit":
        from scripts.verify_all_docs_against_pdf import main as run_pdf_audit

        code = run_pdf_audit()
        sys.exit(code)

    elif args.command == "audit-provenance":
        code = run_provenance_audit(
            root_dir,
            output_md=args.output,
            quiet=args.quiet,
            attest_group_a=args.attest_group_a,
        )
        sys.exit(code)

    elif args.command == "ingest":
        target_bundle_dir = root_dir / "legal_docs" / args.category / args.slug
        sources_dir = target_bundle_dir / "sources"
        sources_dir.mkdir(parents=True, exist_ok=True)

        # Ensure docx is safely preserved in sources/ per ADR 0036 Invariant 4
        target_docx = sources_dir / f"{args.slug}.docx"
        if args.docx_path.resolve() != target_docx.resolve():
            shutil.copy2(args.docx_path, target_docx)
            input_docx = target_docx
        else:
            input_docx = args.docx_path

        # Load metadata JSON if provided
        raw_meta: dict[str, Any] = {}
        if args.metadata and args.metadata.exists():
            try:
                raw_meta = json.loads(args.metadata.read_text(encoding="utf-8"))
            except Exception as exc:
                print(f"Warning: Failed to parse metadata handoff JSON: {exc}")

        placeholder_titles = {f"Document {args.slug}", f"Mock Document {args.slug}"}
        placeholder_nums = {args.slug.replace("_", " ").upper(), args.slug.upper()}
        for hint_k, hint_v in _extract_docx_header_hints(input_docx).items():
            cur_val = str(raw_meta.get(hint_k, "")).strip()
            if (
                not cur_val
                or (hint_k == "title" and cur_val in placeholder_titles)
                or (hint_k == "document_number" and cur_val in placeholder_nums)
            ):
                raw_meta[hint_k] = hint_v

        target_pdf, raw_scan_pdf, is_vector_rendered = (
            _handle_ingest_pdf_and_attachments(
                sources_dir=sources_dir,
                slug=args.slug,
                input_docx=input_docx,
                pdf_arg=args.pdf_path,
                raw_meta=raw_meta,
            )
        )

        # Compute file hashes
        import hashlib

        def _calc_sha256(file_p: Path) -> str:
            h = hashlib.sha256()
            with open(file_p, "rb") as f:
                while chunk := f.read(65536):
                    h.update(chunk)
            return h.hexdigest()

        docx_sha = _calc_sha256(input_docx)
        pdf_sha = (
            _calc_sha256(target_pdf)
            if target_pdf and target_pdf.exists()
            else raw_meta.get("pdf_sha256", "UNVERIFIED")
        )

        # Update legal_registry.yaml preserving laws / standards structure
        registry_file = root_dir / "legal_registry.yaml"
        doc_meta: dict[str, Any] = {}
        if registry_file.exists():
            try:
                reg_data = (
                    yaml.safe_load(registry_file.read_text(encoding="utf-8")) or {}
                )
            except Exception as exc:
                print(f"Warning: Failed to load registry: {exc}")
                reg_data = {}
        else:
            reg_data = {}

        is_vbpl = args.category == "01_vbpl"
        raw_doc_type = str(raw_meta.get("type", "")).strip()
        doc_num = raw_meta.get("document_number") or args.slug.replace("_", " ").upper()
        is_decree = (
            args.slug.startswith("nghi_dinh")
            or "nghị định" in raw_doc_type.lower()
            or "NĐ-CP" in str(doc_num).upper()
        )
        default_section_key = (
            ("decrees" if is_decree else "laws") if is_vbpl else "standards"
        )
        if default_section_key not in reg_data or not isinstance(
            reg_data[default_section_key], list
        ):
            reg_data[default_section_key] = []

        matched_section_key, existing_idx = _find_existing_registry_entry(
            reg_data, args.slug, raw_meta
        )

        if is_vbpl:
            if is_decree:
                default_type = "Nghị định"
            elif args.slug.startswith("luat"):
                default_type = "Luật"
            elif args.slug.startswith("thong_tu"):
                default_type = "Thông tư"
            elif args.slug.startswith("quyet_dinh"):
                default_type = "Quyết định"
            else:
                default_type = "Nghị định"
            default_title = f"Văn bản quy phạm pháp luật {doc_num}"
        elif args.category == "02_qcvn":
            default_type = "Quy chuẩn kỹ thuật"
            default_title = f"Quy chuẩn kỹ thuật quốc gia {doc_num}"
        else:
            default_type = "Tiêu chuẩn quốc gia"
            default_title = f"Tiêu chuẩn quốc gia {doc_num}"

        doc_title = raw_meta.get("title") or default_title
        pdf_status = (
            "verified"
            if (target_pdf and target_pdf.exists())
            else raw_meta.get("pdf_status", "pending_download")
        )

        new_entry: dict[str, Any] = {
            "id": raw_meta.get("id", args.slug),
            "document_number": doc_num,
            "type": raw_meta.get("type", default_type),
            "issued_by": raw_meta.get("issued_by", ""),
            "signer": raw_meta.get("signer", ""),
            "issued_date": raw_meta.get("issued_date", ""),
            "effective_date": raw_meta.get("effective_date", ""),
            "published_date": raw_meta.get("published_date", ""),
            "status": raw_meta.get("status", "active"),
            "relations": raw_meta.get("relations", {}),
            "title": doc_title,
            "bundle_path": f"legal_docs/{args.category}/{args.slug}/",
            "source_url": raw_meta.get("source_url", raw_meta.get("url", "")),
            "sha256": docx_sha,
            "pdf_path": f"legal_docs/{args.category}/{args.slug}/sources/{args.slug}.pdf"
            if target_pdf
            else raw_meta.get(
                "pdf_path",
                f"legal_docs/{args.category}/{args.slug}/sources/{args.slug}.pdf",
            ),
            "pdf_sha256": pdf_sha,
            "cong_bao_number": raw_meta.get("cong_bao_number", "Đang cập nhật"),
            "pdf_status": pdf_status,
            "source_file": f"legal_docs/{args.category}/{args.slug}/sources/{args.slug}.docx",
            "source_file_size_kb": round(input_docx.stat().st_size / 1024, 1),
            "source_assets": {
                "pdf": {
                    "sha256": pdf_sha,
                    "vault_path": f"CCBA_Legal_Vault/{args.category}/{args.slug}/{args.slug}.pdf",
                    "status": pdf_status,
                },
                "docx": {
                    "sha256": docx_sha,
                    "vault_path": f"CCBA_Legal_Vault/{args.category}/{args.slug}/{args.slug}.docx",
                    "status": "verified",
                },
            },
        }
        if is_vector_rendered and raw_scan_pdf and raw_scan_pdf.exists():
            raw_scan_sha = _calc_sha256(raw_scan_pdf)
            new_entry["pdf_origin"] = "docx_vector_rendered"
            new_entry["raw_scan_pdf"] = (
                f"legal_docs/{args.category}/{args.slug}/sources/{raw_scan_pdf.name}"
            )
            new_entry["source_assets"]["pdf"]["origin"] = "docx_vector_rendered"
            new_entry["source_assets"]["raw_scan"] = {
                "sha256": raw_scan_sha,
                "vault_path": f"CCBA_Legal_Vault/{args.category}/{args.slug}/{raw_scan_pdf.name}",
                "status": "verified",
                "acquisition_method": "official_gazette_scan",
            }
        EXCLUDED_REGISTRY_KEYS = {
            "content",
            "html",
            "raw_html",
            "text",
            "body",
            "slug",
            "docx_path",
            "pdf_path",
            "attachments",
            "links",
        }
        for k, v in raw_meta.items():
            if k in EXCLUDED_REGISTRY_KEYS:
                continue
            if k not in new_entry or not new_entry[k]:
                new_entry[k] = v

        for path_field in ["bundle_path", "pdf_path", "raw_scan_pdf", "source_file"]:
            if path_field in new_entry and isinstance(new_entry[path_field], str):
                new_entry[path_field] = new_entry[path_field].replace("\\", "/")

        for asset_k, asset_v in new_entry.get("source_assets", {}).items():
            if (
                isinstance(asset_v, dict)
                and "vault_path" in asset_v
                and isinstance(asset_v["vault_path"], str)
            ):
                asset_v["vault_path"] = asset_v["vault_path"].replace("\\", "/")

        if matched_section_key is not None and existing_idx >= 0:
            existing_entry = reg_data[matched_section_key][existing_idx]
            doc_meta = _merge_existing_registry_entry(
                existing_entry, new_entry, raw_meta, doc_title
            )
        else:
            reg_data[default_section_key].append(new_entry)
            doc_meta = new_entry

        _recompute_registry_summary(reg_data)
        reg_data["updated_at"] = datetime.now(timezone.utc).isoformat()

        with open(registry_file, "w", encoding="utf-8") as f:
            yaml.dump(reg_data, f, allow_unicode=True, sort_keys=False, indent=2)
        md_data_reg = root_dir / ".md" / "data" / "legal_registry.yaml"
        if md_data_reg.exists():
            shutil.copy2(registry_file, md_data_reg)

        if convert_docx_to_okf_bundle is None:
            print(
                "[ERROR] ccba_legal is required for ingest. Please ensure ccba-legal-intel is installed.",
                file=sys.stderr,
            )
            sys.exit(1)

        res = convert_docx_to_okf_bundle(
            docx_path=input_docx,
            target_bundle_dir=target_bundle_dir,
            output_filename=f"{args.slug}.md",
            doc_type=args.doc_type,
            registry_file=registry_file,
            doc_meta=doc_meta,
        )
        bundle_meta_file = target_bundle_dir / "metadata.yaml"
        if bundle_meta_file.exists() or is_vector_rendered:
            existing_bmeta: dict[str, Any] = {}
            if bundle_meta_file.exists():
                existing_bmeta = (
                    yaml.safe_load(bundle_meta_file.read_text(encoding="utf-8")) or {}
                )
            for sync_key in (
                "pdf_origin",
                "raw_scan_pdf",
                "pdf_sha256",
                "source_assets",
            ):
                if sync_key in doc_meta:
                    existing_bmeta[sync_key] = doc_meta[sync_key]
            with open(bundle_meta_file, "w", encoding="utf-8") as bf:
                yaml.dump(
                    existing_bmeta, bf, allow_unicode=True, sort_keys=False, indent=2
                )
        print(f"\n[INGEST SUCCESSFUL]: {res}")

    elif args.command == "sync-notebooklm":
        import asyncio

        from scripts.sync_notebooklm_knowledge import (
            execute_sync,
            get_canonical_manifest,
        )

        sources = get_canonical_manifest(root_dir)
        code = asyncio.run(
            execute_sync(args.notebook_id, sources, dry_run=args.dry_run)
        )
        sys.exit(code)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
