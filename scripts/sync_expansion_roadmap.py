"""sync_expansion_roadmap.py — Autonomous Living Document Engine for Legal Knowledge Expansion Roadmap.

Reads:
- legal_registry.yaml (SSOT of currently ingested bundles)
- .md/knowledge/expansion_candidates.yaml (Target catalog of legal candidates)
- legal_docs/**/*.md (Dynamic citation scanner across 7,181 clauses)

Outputs:
- .md/knowledge/expansion_roadmap.md (Living Document with auto-updated progress & tiers)
"""

from __future__ import annotations

import os
import re
import sys
import tempfile
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any
import yaml

# Ensure UTF-8 output on Windows terminal
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True, encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(line_buffering=True, encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
REGISTRY_FILE = ROOT_DIR / "legal_registry.yaml"
CANDIDATES_FILE = ROOT_DIR / ".md" / "knowledge" / "expansion_candidates.yaml"
ROADMAP_OUTPUT_FILE = ROOT_DIR / ".md" / "knowledge" / "expansion_roadmap.md"
LEGAL_DOCS_DIR = ROOT_DIR / "legal_docs"


def _normalize_doc_key(val: Any) -> str:
    """Normalize document identifier/number to NFC uppercase with Đ->D equivalence."""
    return unicodedata.normalize("NFC", str(val or "")).strip().upper().replace("Đ", "D")


def _parse_tier(raw_tier: Any) -> int:
    """Safely parse and clamp tier_override into {1, 2, 3, 4}."""
    if raw_tier is None or isinstance(raw_tier, bool):
        return 1
    if isinstance(raw_tier, int):
        return min(4, max(1, raw_tier))
    s = str(raw_tier).strip()
    if s.isascii() and s.isdigit():
        return min(4, max(1, int(s)))
    return 1


def _atomic_write_text(target_file: Path, content: str) -> None:
    """Atomically write UTF-8 text to target_file via sibling temp file and os.replace."""
    target_file.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=target_file.parent,
            prefix=f".{target_file.name}.",
            suffix=".tmp",
            delete=False,
        ) as tmp_f:
            tmp_f.write(content)
            tmp_path = Path(tmp_f.name)
        os.replace(tmp_path, target_file)
    finally:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    return loaded if isinstance(loaded, dict) else {}


def scan_citations_across_corpus(candidate_doc_nums: list[str]) -> dict[str, int]:
    """Scans all markdown files in legal_docs/ for mentions of candidate document numbers.
    Excludes constituent drafts in 'sources/' to avoid duplicate counting.
    """
    counts = {num: 0 for num in candidate_doc_nums}

    # Pre-compile normalized regex for each doc num (NFC + Đ/D equivalence)
    regexes = {}
    for num in candidate_doc_nums:
        clean_num = (
            unicodedata.normalize("NFC", str(num))
            .strip()
            .replace("Đ", "D")
            .replace("đ", "d")
        )
        if clean_num.upper().startswith(("QCVN", "TCVN")):
            base_num = clean_num.split("/")[
                0
            ].strip()  # 'QCVN 10:2024' or 'TCVN 5575:2024'
            pattern = re.escape(base_num).replace(r"\ ", r"\s*")
        elif "/" in clean_num:
            # Handle administrative documents (e.g. 10/2024/TT-BXD) without cutting at first slash
            parts = clean_num.split("/")
            if len(parts) >= 2 and parts[1].isascii() and parts[1].isdigit():
                pattern = (
                    rf"\b{re.escape(parts[0])}/{re.escape(parts[1])}(?:/{re.escape(parts[2])})?\b"
                    if len(parts) >= 3
                    else rf"\b{re.escape(clean_num)}\b"
                )
            else:
                pattern = rf"\b{re.escape(clean_num)}\b"
        else:
            pattern = rf"\b{re.escape(clean_num)}\b"
        regexes[num] = re.compile(pattern, re.IGNORECASE)

    for md_file in sorted(LEGAL_DOCS_DIR.rglob("*.md")):
        # Exclude bundle-internal sources/ only (never match parent directories above LEGAL_DOCS_DIR)
        if "sources" in md_file.relative_to(LEGAL_DOCS_DIR).parts:
            continue
        try:
            content = (
                unicodedata.normalize("NFC", md_file.read_text(encoding="utf-8"))
                .replace("Đ", "D")
                .replace("đ", "d")
            )
            for num, reg in regexes.items():
                matches = len(reg.findall(content))
                if matches > 0:
                    counts[num] += matches
        except OSError:
            continue

    return counts


def get_ingested_document_numbers() -> set[str]:
    """Retrieves all document numbers currently registered in legal_registry.yaml."""
    reg = load_yaml(REGISTRY_FILE)
    ingested: set[str] = set()

    for k, v in reg.items():
        if isinstance(v, list):
            for doc in v:
                if not isinstance(doc, dict):
                    continue
                doc_num = doc.get("document_number")
                if doc_num:
                    ingested.add(_normalize_doc_key(doc_num))
                doc_id = doc.get("id")
                if doc_id:
                    ingested.add(_normalize_doc_key(doc_id))
                # ADR 0036: Include consolidated constituent documents
                relations = doc.get("relations")
                if isinstance(relations, dict):
                    consolidates = relations.get("consolidates")
                    if isinstance(consolidates, list):
                        for c in consolidates:
                            if c:
                                ingested.add(_normalize_doc_key(c))

    # Also scan bundle directories in legal_docs/
    for b_dir in sorted(LEGAL_DOCS_DIR.glob("*/*")):
        if b_dir.is_dir():
            meta = load_yaml(b_dir / "metadata.yaml")
            if meta.get("document_number"):
                ingested.add(_normalize_doc_key(meta["document_number"]))
            ingested.add(_normalize_doc_key(b_dir.name))

    return ingested


def sync_roadmap() -> dict[str, Any]:
    """Main execution engine to compile and refresh the Living Roadmap."""
    candidates_data = load_yaml(CANDIDATES_FILE)
    raw_candidates = candidates_data.get("candidates")
    candidates: list[dict[str, Any]] = (
        [c for c in raw_candidates if isinstance(c, dict) and c.get("document_number")]
        if isinstance(raw_candidates, list)
        else []
    )

    ingested_set = get_ingested_document_numbers()
    doc_nums = [c["document_number"] for c in candidates]
    citations_map = scan_citations_across_corpus(doc_nums)

    tier_groups: dict[int, list[dict[str, Any]]] = {1: [], 2: [], 3: [], 4: []}
    ingested_candidates: list[dict[str, Any]] = []

    for c in candidates:
        num = c["document_number"]
        norm_num = _normalize_doc_key(num)
        c_id = _normalize_doc_key(c.get("id", ""))

        # Check if already ingested
        is_ingested = norm_num in ingested_set or (bool(c_id) and c_id in ingested_set)
        citations = citations_map.get(num, 0)
        c["citations"] = citations

        # Compute dynamic score
        raw_base = c.get("base_impact_score")
        base_score = float(raw_base) if raw_base is not None else 7.0
        bonus = min(0.5, citations * 0.05)
        final_score = round(base_score + bonus, 1)
        c["final_score"] = final_score

        tier = _parse_tier(c.get("tier_override", 1))
        if is_ingested:
            c["status"] = "INGESTED"
            ingested_candidates.append(c)
        else:
            c["status"] = "PENDING"
            tier_groups[tier].append(c)

    # Sort tiers by final_score descending with deterministic tie-breaker
    for t in tier_groups:
        tier_groups[t].sort(
            key=lambda x: (
                -round(float(x["final_score"]), 4),
                str(x.get("document_number", "")),
            )
        )
    pending_count = sum(len(v) for v in tier_groups.values())

    # Dynamic document count from legal_registry.yaml or valid bundle directories
    reg = load_yaml(REGISTRY_FILE)
    raw_summary = reg.get("registry_summary")
    reg_summary = raw_summary if isinstance(raw_summary, dict) else {}
    total_docs_val = reg_summary.get("total_documents")
    if (
        isinstance(total_docs_val, int)
        and not isinstance(total_docs_val, bool)
        and total_docs_val > 0
    ):
        current_registry_total = total_docs_val
    else:
        current_registry_total = len(
            [
                b
                for b in LEGAL_DOCS_DIR.glob("*/*")
                if b.is_dir() and (b / "metadata.yaml").exists()
            ]
        )
    total_projected = current_registry_total + pending_count
    current_pct = (
        current_registry_total / total_projected * 100.0 if total_projected > 0 else 0.0
    )
    pending_pct = (
        pending_count / total_projected * 100.0 if total_projected > 0 else 0.0
    )

    # Render Markdown Document
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    md_content = (
        f"""# 🗺️ Bản Đồ Chiến Lược & Lộ Trình Mở Rộng Kho Tri Thức Pháp Lý CCBA
## (Living Knowledge Expansion Roadmap — OKF v2.4 Universal)

> [!NOTE]
> **Đây là Tài Liệu Sống (Living Document) tự động cập nhật.**  
> Được đồng bộ tự động bởi `scripts/sync_expansion_roadmap.py` mỗi khi có văn bản mới được nạp vào Spoke hoặc khi chạy Master CI Gate.  
> **Lần cập nhật cuối:** `{now_str}` | **Tiêu chuẩn:** OKF v2.4 Universal (ADRs 0021–0041)

---

## 📊 I. Bảng Đồng Hồ Tiến Độ Số Hóa (Live Ingestion KPI)

| Chỉ số theo dõi | Số lượng | Tỷ lệ hoàn thành | Trạng thái hệ thống |
|:---|:---:|:---:|:---:|
| **Hiện có trong Spoke (Active Bundles)** | **{current_registry_total}** | **{current_pct:.1f}%** | 🟢 Sẵn sàng phục vụ Agent |
| **Ứng viên Đang Chờ Nạp (Pending Target)** | **{pending_count}** | **{pending_pct:.1f}%** | 🟡 Trong lộ trình ưu tiên |
| **Tổng quy mô mục tiêu giai đoạn 1** | **{total_projected}** | **100.0%** | 🚀 Bao phủ toàn diện 4 bộ môn |

---

## 🧭 II. Bản Đồ Phân Tầng Trực Quan (Live Tiering Radar)

```mermaid
graph TD
    subgraph T1["🔴 TIER 1: THỂ CHẾ CỐT LÕI, ĐẤU THẦU & AN TOÀN ("""
        + f"{len(tier_groups[1])}"
        + """ Văn bản)"]
"""
    )
    for idx, c in enumerate(tier_groups[1], 1):
        md_content += f'        T1_{idx}["{c["document_number"]}<br/>({c["discipline"]} - Điểm: {c["final_score"]})"]\n'
    md_content += (
        """    end

    subgraph T2["🟠 TIER 2: THIẾT KẾ CÔNG TRÌNH & MẪU ĐẤU THẦU ("""
        + f"{len(tier_groups[2])}"
        + """ Văn bản)"]\n"""
    )
    for idx, c in enumerate(tier_groups[2], 1):
        md_content += f'        T2_{idx}["{c["document_number"]}<br/>({c["discipline"]} - Điểm: {c["final_score"]})"]\n'
    md_content += (
        """    end

    subgraph T3["🟡 TIER 3: MEP, PCCC, MÔI TRƯỜNG & CHUYÊN NGÀNH ("""
        + f"{len(tier_groups[3])}"
        + """ Văn bản)"]\n"""
    )
    for idx, c in enumerate(tier_groups[3], 1):
        md_content += f'        T3_{idx}["{c["document_number"]}<br/>({c["discipline"]} - Điểm: {c["final_score"]})"]\n'
    md_content += (
        """    end

    subgraph T4["🔵 TIER 4: ĐỊA KỸ THUẬT, KIỂM ĐỊNH & BIM VẬN HÀNH ("""
        + f"{len(tier_groups[4])}"
        + """ Văn bản)"]\n"""
    )
    for idx, c in enumerate(tier_groups[4], 1):
        md_content += f'        T4_{idx}["{c["document_number"]}<br/>({c["discipline"]} - Điểm: {c["final_score"]})"]\n'
    md_content += """    end

    T1 --> T2
    T2 --> T3
    T3 --> T4
```

---

## 📋 III. Chi Tiết Các Tầng Ưu Tiên & Mã Lệnh Nạp Tự Động

"""
    tier_titles = {
        1: "🔴 TIER 1: Thể Chế Cốt Lõi, Đấu Thầu & Quy Chuẩn Kỹ Thuật An Toàn",
        2: "🟠 TIER 2: Thiết Kế Công Trình & Mẫu Hồ Sơ Đấu Thầu",
        3: "🟡 TIER 3: MEP, PCCC, Môi Trường & Chuyên Ngành Kỹ Thuật",
        4: "🔵 TIER 4: Địa Kỹ Thuật, Kiểm Định Thi Công & Quản Trị BIM ISO",
    }

    for t_idx in [1, 2, 3, 4]:
        t_list = tier_groups[t_idx]
        md_content += f"### {tier_titles[t_idx]}\n\n"
        if not t_list:
            md_content += "*✅ Đã hoàn thành 100% các văn bản trong tầng này!*\n\n"
            continue

        md_content += "| STT | Ký hiệu văn bản | Tên quy chuẩn / tiêu chuẩn | Bộ môn | Viện dẫn | Điểm | Lệnh nạp 1-Command (Universal Ingest) |\n"
        md_content += "|:---:|:---|:---|:---:|:---:|:---:|:---|\n"
        for s_idx, c in enumerate(t_list, 1):
            target = c.get("search_query", c["document_number"])
            cmd = f'`python -m ccba_platform_cli ingest-legal "{target}" --category {c["category"]} --upload-drive`'
            md_content += f"| {s_idx} | **[{c['document_number']}]({c['tvpl_url']})** | {c['title']} | {c['discipline']} | {c['citations']} | **{c['final_score']}** | {cmd} |\n"
        md_content += "\n"

    # Completed Section
    if ingested_candidates:
        md_content += "## ✅ IV. Danh Mục Ứng Viên Đã Được Nạp Hoàn Tất\n\n"
        md_content += (
            "| Ký hiệu | Tên văn bản | Bộ môn | Ngày có hiệu lực | Trạng thái |\n"
        )
        md_content += "|:---|:---|:---:|:---:|:---:|\n"
        for c in ingested_candidates:
            md_content += f"| **{c['document_number']}** | {c['title']} | {c['discipline']} | {c.get('effective_date', 'N/A')} | 🟢 `INGESTED` |\n"
        md_content += "\n"

    md_content += """---

## 🛠️ V. Giao Thức Tự Đồng Bộ & Tự Lành (Self-Healing Protocol)

Living Document này được bảo vệ và cập nhật tự động qua các cơ chế:
1. **Sau mỗi lệnh nạp mới (`ingest`)**: Engine tự động kiểm tra `legal_registry.yaml`, nhận diện văn bản mới và chuyển trạng thái từ `PENDING` $\\rightarrow$ `INGESTED`.
2. **Khi chạy Master CI Validator (`scripts/validate_legal_spoke.py`)**: Gate 10 tự động gọi `sync_expansion_roadmap.py` để tính toán lại điểm trích dẫn và đồng bộ thứ tự ưu tiên.
"""

    ROADMAP_OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    if ROADMAP_OUTPUT_FILE.exists():
        existing_text = ROADMAP_OUTPUT_FILE.read_text(encoding="utf-8").replace(
            "\r\n", "\n"
        )
        existing_substantive = re.sub(
            r">\s*\*\*Lần cập nhật cuối:\*\*.*", "", existing_text
        ).strip()
        new_substantive = re.sub(
            r">\s*\*\*Lần cập nhật cuối:\*\*.*", "", md_content
        ).strip()
        if existing_substantive == new_substantive:
            print("ℹ️ Living Expansion Roadmap is up to date (no substantive changes).")
            return {
                "status": "up_to_date",
                "current_total": current_registry_total,
                "pending_count": pending_count,
                "total_projected": total_projected,
                "output_file": str(ROADMAP_OUTPUT_FILE),
            }

    _atomic_write_text(ROADMAP_OUTPUT_FILE, md_content)
    print(
        f"✅ Successfully compiled Living Expansion Roadmap at: {ROADMAP_OUTPUT_FILE}"
    )
    print(f"   - Current Spoke Total : {current_registry_total}")
    print(f"   - Pending Candidates  : {pending_count}")
    print(f"   - Total Projected     : {total_projected}")

    return {
        "status": "success",
        "current_total": current_registry_total,
        "pending_count": pending_count,
        "total_projected": total_projected,
        "output_file": str(ROADMAP_OUTPUT_FILE),
    }


if __name__ == "__main__":
    sync_roadmap()
