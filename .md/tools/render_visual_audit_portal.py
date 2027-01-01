"""100% Self-Contained Stratified Visual Audit Portal Builder for OKF v2.5 Bundles.

Generates `.md/reports/visual_audit_v25/` where every `<slug>.html` is 100% standalone
(working inside Antigravity/VS Code built-in `Preview`, Chromium/Firefox `file://`, and
`http://127.0.0.1`) with:
- 100% of ALL primary PDF pages + 100% of ALL Gazette `*_raw_scan.pdf` pages embedded
  inline as `data:image/png;base64,...` via an Adaptive Lossless Indexed-PNG Budget Ladder
  (`<= 19.2 MB` total HTML size, `0` dropped pages, `0` external image requests).
- Deduplicated inline `IMG_BANK` (`__CCBA_IMG_N__`) for all standalone figures, inline
  assets, and `[Sơ đồ: figures/...]` table-cell sketches.
- Built-in `--verify-portal` Pre-Flight Smoke Check guaranteeing 100% resolved `data:image/`
  coverage across every page and figure token.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

import pymupdf as fitz
import yaml
from ccba_legal._pdf_span_locator import (
    PdfPageIndex,
    locate_clause_spans_v25,
    locate_figure_spans_v25,
    locate_table_spans_v25,
    locate_template_spans_v25,
)
from PIL import Image

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent.parent
for _p in (str(ROOT_DIR), str(TOOLS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from _visual_audit_templates import (
    CSP_CONTENT,
    build_bundle_inspector_html,
    build_portal_index_html,
)
from render_bundle_visual_diff import (
    LEGAL_DOCS_DIR,
    REPORTS_DIR,
    _csv_to_md,
    _find_matching_pdf_pages,
    _is_toc_pdf_page,
    _norm_match_str,
    _render_md_to_html_offline,
    run_symmetry_audit,
)

DEFAULT_PORTAL_DIR = REPORTS_DIR / "visual_audit_v25"

STRATIFIED_SAMPLES: tuple[dict[str, str], ...] = (
    {
        "rel_dir": "01_vbpl/thong_tu_03_2024_tt_bkhdt",
        "slug": "thong_tu_03_2024_tt_bkhdt",
        "group_short": "Nhóm 1 (VBPL Biểu mẫu)",
        "group_title": "Nhóm 1 — VBPL Hành chính, Biểu mẫu mật độ cao & Định mức có sơ đồ inline (01_vbpl)",
        "rationale": "41 biểu mẫu đấu thầu + 19 bảng 2D trên born_digital_vector_pdf (257 trang).",
    },
    {
        "rel_dir": "01_vbpl/nghi_dinh_217_2026_nd_cp",
        "slug": "nghi_dinh_217_2026_nd_cp",
        "group_short": "Nhóm 1 (VBPL Trụ cột)",
        "group_title": "Nhóm 1 — VBPL Hành chính, Biểu mẫu mật độ cao & Định mức có sơ đồ inline (01_vbpl)",
        "rationale": "Nghị định trụ cột 01/07/2026: 23 biểu mẫu, đối chiếu song song DOCX-Vector và Raw Scan Công báo.",
    },
    {
        "rel_dir": "01_vbpl/thong_tu_36_2026_tt_bxd",
        "slug": "thong_tu_36_2026_tt_bxd",
        "group_short": "Nhóm 1 (Định mức Inline)",
        "group_title": "Nhóm 1 — VBPL Hành chính, Biểu mẫu mật độ cao & Định mức có sơ đồ inline (01_vbpl)",
        "rationale": "41 bảng định mức + 45 ảnh inline_asset không có figure card riêng.",
    },
    {
        "rel_dir": "01_vbpl/luat_57_2024_qh15",
        "slug": "luat_57_2024_qh15",
        "group_short": "Nhóm 2 (Luật Sửa đổi)",
        "group_title": "Nhóm 2 — VBPL Sửa đổi lồng trích dẫn & Văn bản Hợp nhất VBHN (01_vbpl)",
        "rationale": "gazette_scan_pdf (38 trang): kiểm chứng tách khối trích dẫn sửa đổi “Điều X...” không gãy cây điều khoản.",
    },
    {
        "rel_dir": "01_vbpl/14_vbhn_bgddt",
        "slug": "14_vbhn_bgddt",
        "group_short": "Nhóm 2 (Hợp nhất VBHN)",
        "group_title": "Nhóm 2 — VBPL Sửa đổi lồng trích dẫn & Văn bản Hợp nhất VBHN (01_vbpl)",
        "rationale": "born_digital_signed_pdf: 138 mục Quy chế kèm theo + ma trận bang_so_sanh_thay_doi.md.",
    },
    {
        "rel_dir": "02_qcvn/qcvn_07_2023_bxd",
        "slug": "qcvn_07_2023_bxd",
        "group_short": "Nhóm 3 (QCVN 10 Phần)",
        "group_title": "Nhóm 3 — QCVN Đa phần, PCCC Đa phụ lục & Lai ghép Điều–Khoản (02_qcvn)",
        "rationale": "1,004 mục xuyên 10 phần độc lập (p01..p10) + 25 bảng có part_id + Raw Scan 130 trang.",
    },
    {
        "rel_dir": "02_qcvn/qcvn_06_2022_bxd",
        "slug": "qcvn_06_2022_bxd",
        "group_short": "Nhóm 3 (QCVN PCCC)",
        "group_title": "Nhóm 3 — QCVN Đa phần, PCCC Đa phụ lục & Lai ghép Điều–Khoản (02_qcvn)",
        "rationale": "723 mục + 64 bảng ma trận PCCC + 9 phụ lục chữ cái (A..I) + VBHN + Raw Scan 182 trang.",
    },
    {
        "rel_dir": "02_qcvn/qcvn_12_2014_bxd",
        "slug": "qcvn_12_2014_bxd",
        "group_short": "Nhóm 3 (QCVN Lai ghép)",
        "group_title": "Nhóm 3 — QCVN Đa phần, PCCC Đa phụ lục & Lai ghép Điều–Khoản (02_qcvn)",
        "rationale": "born_digital_vector_pdf: cấu trúc lai Điều–Khoản, 17 bảng, 13 phụ lục, 14 hình, 6 công thức.",
    },
    {
        "rel_dir": "03_tcvn/tcvn_5575_2024",
        "slug": "tcvn_5575_2024",
        "group_short": "Nhóm 4 (TCVN Thép)",
        "group_title": "Nhóm 4 — TCVN Siêu phức hợp Toán KaTeX, Bảng gộp ô/2-up & Sơ đồ ô bảng (03_tcvn)",
        "rationale": "107 bảng 2D + 197 công thức KaTeX + 221 ảnh (48 thẻ hình + 173 sơ đồ ô bảng table_cell_sketch).",
    },
    {
        "rel_dir": "03_tcvn/tcvn_2737_2023",
        "slug": "tcvn_2737_2023",
        "group_short": "Nhóm 4 (TCVN Tải trọng)",
        "group_title": "Nhóm 4 — TCVN Siêu phức hợp Toán KaTeX, Bảng gộp ô/2-up & Sơ đồ ô bảng (03_tcvn)",
        "rationale": "37 bảng tải trọng/phân vùng (thẻ bảng tách mảnh a/b) + 44 công thức + 49 hình + Raw Scan 87 trang.",
    },
)

_CELL_SKETCH_TOKEN_RE = re.compile(r"\[Sơ\s+đồ:\s*([^\]]+)\]", re.IGNORECASE)
_MD_IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
_HTML_IMG_RE = re.compile(
    r"(<img\b[^>]*\bsrc=[\"'])([^\"']+)([\"'][^>]*>)", re.IGNORECASE
)
_SCAN_CLEAN_LUT: list[int] = [
    0 if i < 75 else (255 if i > 218 else i) for i in range(256)
]


def safe_inline_json(payload: Any) -> str:
    """Serialize data into inline-script-safe JSON escaping `</`, U+2028, and U+2029."""
    return (
        json.dumps(payload, ensure_ascii=False)
        .replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _is_within_root(candidate: Path, root: Path) -> bool:
    """Return True strictly when `candidate` resolves inside `root`."""
    try:
        return candidate.resolve().is_relative_to(root.resolve())
    except (OSError, ValueError):
        return False


def link_or_copy_asset(src: Path, dst: Path) -> None:
    """Hardlink `src` to `dst` with cross-platform `OSError` fallback to `shutil.copy2`."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def encode_figure_data_uri(img_path: Path) -> str:
    """Encode a bundle SVG/PNG/JPEG asset into a compact `data:image/...;base64,...` URI."""
    ext = img_path.suffix.lower()
    raw = img_path.read_bytes()
    if ext == ".svg":
        return "data:image/svg+xml;base64," + base64.b64encode(raw).decode("ascii")
    if len(raw) > 55_000 and ext in (".png", ".jpg", ".jpeg", ".webp"):
        try:
            with Image.open(io.BytesIO(raw)) as im:
                gray = im.convert("L")
                if max(gray.size) > 1200:
                    gray.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
                q = gray.quantize(
                    colors=16,
                    method=Image.Quantize.FASTOCTREE,
                    dither=Image.Dither.NONE,
                )
                buf = io.BytesIO()
                q.save(buf, format="PNG", optimize=True)
                if buf.tell() < len(raw):
                    raw = buf.getvalue()
                    ext = ".png"
        except OSError:
            pass
    mime = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".gif": "image/gif",
    }.get(ext, "image/png")
    return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")


def rewrite_markdown_media_to_bank(
    md_text: str,
    base_dir: Path,
    bundle_dir: Path,
    img_bank: dict[str, str],
    key_by_rel: dict[str, str],
) -> str:
    """Rewrite `[Sơ đồ: ...]` tokens and relative image links to deduplicated `__CCBA_IMG_N__` keys."""

    def _to_bank_token(raw_rel: str) -> str | None:
        clean = raw_rel.strip().split("?", 1)[0].split("#", 1)[0]
        if not clean or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", clean):
            return None
        cand = (base_dir / clean).resolve()
        if not _is_within_root(cand, bundle_dir) or not cand.is_file():
            alt_cand = (bundle_dir / clean).resolve()
            if not _is_within_root(alt_cand, bundle_dir) or not alt_cand.is_file():
                return None
            cand = alt_cand
        rel = cand.relative_to(bundle_dir.resolve()).as_posix()
        if rel not in key_by_rel:
            token = f"__CCBA_IMG_{len(key_by_rel)}__"
            key_by_rel[rel] = token
            img_bank[token] = encode_figure_data_uri(cand)
        return key_by_rel[rel]

    expanded = _CELL_SKETCH_TOKEN_RE.sub(
        lambda m: f"![Sơ đồ]({m.group(1).strip()})", md_text
    )
    expanded = _MD_IMG_RE.sub(
        lambda m: (
            f"![{m.group(1)}]({tok})"
            if (tok := _to_bank_token(m.group(2)))
            else m.group(0)
        ),
        expanded,
    )
    return _HTML_IMG_RE.sub(
        lambda m: (
            f"{m.group(1)}{tok}{m.group(3)}"
            if (tok := _to_bank_token(m.group(2)))
            else m.group(0)
        ),
        expanded,
    )


def _ocr_textless_pdf_pages(pdf_path: Path, cache_dir: Path | None) -> list[str] | None:
    """Run SHA-256-cached Tesseract Vietnamese OCR on textless scanned PDFs (`gazette_scan_pdf`)."""
    tess_bin = shutil.which("tesseract")
    if not tess_bin:
        return None
    digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()[:24]
    cache_file = (cache_dir / f"ocr_{digest}.json") if cache_dir is not None else None
    if cache_file is not None and cache_file.is_file():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if isinstance(cached, list) and all(isinstance(x, str) for x in cached):
                return cached
        except (OSError, json.JSONDecodeError):
            pass

    png_pages: list[bytes] = []
    with fitz.open(str(pdf_path)) as doc:
        for page in doc:
            pix = page.get_pixmap(dpi=130, colorspace=fitz.csGRAY, alpha=False)
            png_pages.append(pix.tobytes("png"))

    def _ocr_one(png_bytes: bytes) -> str:
        proc = subprocess.run(
            [tess_bin, "stdin", "stdout", "-l", "vie", "--psm", "6"],
            input=png_bytes,
            capture_output=True,
            check=False,
            timeout=30,
        )
        return (
            proc.stdout.decode("utf-8", errors="ignore") if proc.returncode == 0 else ""
        )

    workers = min(8, max(1, os.cpu_count() or 4))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        ocr_texts = list(pool.map(_ocr_one, png_pages))

    if cache_file is not None and any(t.strip() for t in ocr_texts):
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(
            json.dumps(ocr_texts, ensure_ascii=False), encoding="utf-8"
        )
    return ocr_texts


def extract_pdf_text_context(
    pdf_path: Path | None,
    *,
    ocr_cache_dir: Path | None = None,
) -> tuple[list[str], list[str], list[bool]]:
    """Extract raw text (falling back to cached Tesseract OCR on textless scans), normalized text, and TOC flags."""
    if pdf_path is None or not pdf_path.is_file():
        return [], [], []
    raw_texts: list[str] = []
    with fitz.open(str(pdf_path)) as doc:
        for page in doc:
            raw_texts.append(page.get_text("text") or "")

    total_chars = sum(len(t.strip()) for t in raw_texts)
    if raw_texts and total_chars < max(180, len(raw_texts) * 20):
        ocr_pages = _ocr_textless_pdf_pages(pdf_path, ocr_cache_dir)
        if ocr_pages and len(ocr_pages) == len(raw_texts):
            raw_texts = ocr_pages

    norm_texts = [_norm_match_str(pt) for pt in raw_texts]
    toc_flags = [_is_toc_pdf_page(pt, idx) for idx, pt in enumerate(raw_texts)]
    return raw_texts, norm_texts, toc_flags


def _encode_single_pdf_page_b64(
    doc: Any,
    page_idx: int,
    cache_png: Path | None,
    pdf_mtime: float,
    target_dpi: int,
    n_colors: int,
    clean_scan_noise: bool,
) -> str:
    """Encode 1 PDF page (reusing 180 DPI disk cache if fresh) as quantized PNG data URI."""
    im: Image.Image
    if (
        cache_png is not None
        and cache_png.is_file()
        and cache_png.stat().st_mtime >= pdf_mtime
    ):
        with Image.open(cache_png) as cached_im:
            im = cached_im.convert("L")
        if target_dpi < 180:
            scale = target_dpi / 180.0
            new_size = (max(1, int(im.width * scale)), max(1, int(im.height * scale)))
            im = im.resize(new_size, Image.Resampling.LANCZOS)
    else:
        pix = doc[page_idx].get_pixmap(
            dpi=target_dpi, colorspace=fitz.csGRAY, alpha=False
        )
        im = Image.frombytes("L", (pix.width, pix.height), pix.samples)

    if clean_scan_noise:
        im = im.point(_SCAN_CLEAN_LUT)
    quant = im.quantize(
        colors=n_colors,
        method=Image.Quantize.FASTOCTREE,
        dither=Image.Dither.NONE,
    )
    buf = io.BytesIO()
    quant.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def encode_all_pdf_pages_within_budget(
    pdf_path: Path | None,
    cache_dir: Path,
    budget_bytes: int,
    *,
    is_raw_scan: bool = False,
    max_dpi: int = 165,
) -> tuple[dict[str, str], str]:
    """Embed 100% of `pdf_path` pages into a `{page_str: data_uri}` map under `budget_bytes`."""
    if pdf_path is None or not pdf_path.is_file():
        return {}, "0 DPI"
    ladder = (
        [(min(max_dpi, 132), 4), (116, 4), (102, 4), (90, 4), (80, 4)]
        if is_raw_scan
        else [
            (min(max_dpi, 165), 8),
            (min(max_dpi, 152), 4),
            (138, 4),
            (122, 4),
            (108, 4),
            (96, 4),
        ]
    )
    pdf_mtime = pdf_path.stat().st_mtime
    with fitz.open(str(pdf_path)) as doc:
        total = len(doc)
        if total == 0:
            return {}, "0 DPI"
        step = max(1, total // 10)
        sample_idxs = list(range(0, total, step))
        chosen_dpi, chosen_colors = ladder[-1]
        for cand_dpi, cand_colors in ladder:
            sample_sz = sum(
                len(
                    _encode_single_pdf_page_b64(
                        doc,
                        idx,
                        cache_dir / f"p_{idx + 1:04d}.png",
                        pdf_mtime,
                        cand_dpi,
                        cand_colors,
                        is_raw_scan,
                    )
                )
                for idx in sample_idxs
            )
            est_total = (sample_sz / len(sample_idxs)) * total
            if est_total <= budget_bytes:
                chosen_dpi, chosen_colors = cand_dpi, cand_colors
                break

        pages_map: dict[str, str] = {}
        for idx in range(total):
            pages_map[str(idx + 1)] = _encode_single_pdf_page_b64(
                doc,
                idx,
                cache_dir / f"p_{idx + 1:04d}.png",
                pdf_mtime,
                chosen_dpi,
                chosen_colors,
                is_raw_scan,
            )
    return pages_map, f"{chosen_dpi} DPI PNG-{chosen_colors}g"


def _clamp_pages(start: Any, end: Any, total: int) -> list[int]:
    """Convert `(start, end)` page bounds into a valid 1-indexed list within `[1..total]`."""
    if total <= 0 or not isinstance(start, int) or start < 1:
        return []
    s_clamped = min(max(1, start), total)
    e_val = end if isinstance(end, int) and end >= s_clamped else s_clamped
    e_clamped = min(max(s_clamped, e_val), total)
    return list(range(s_clamped, e_clamped + 1))


def map_raw_scan_pages(
    group: str,
    name: str,
    raw_md: str,
    primary_pages: list[int],
    primary_total: int,
    scan_ctx: tuple[list[str], list[str], list[bool]],
) -> tuple[list[int], str]:
    """Map an item to Gazette `raw_scan.pdf` pages via text layer or proportional interpolation."""
    scan_raw, scan_norm, scan_toc = scan_ctx
    scan_total = len(scan_raw)
    if scan_total == 0:
        return [], "none"
    has_text_layer = sum(1 for t in scan_raw if len(t.strip()) > 40) >= max(
        1, scan_total // 5
    )
    if has_text_layer:
        matched = _find_matching_pdf_pages(
            group, name, raw_md, scan_raw, scan_norm, scan_toc, max_span=8
        )
        if matched:
            return matched, "text_matched"
    if not primary_pages or primary_total <= 0:
        return [1], "interpolated"
    s_est = (
        round(
            (primary_pages[0] - 1) / max(1, primary_total - 1) * max(1, scan_total - 1)
        )
        + 1
    )
    e_est = (
        round(
            (primary_pages[-1] - 1) / max(1, primary_total - 1) * max(1, scan_total - 1)
        )
        + 1
    )
    lo = max(1, min(s_est, e_est) - 1)
    hi = min(scan_total, max(s_est, e_est) + 1)
    return list(range(lo, hi + 1)), "interpolated"


def _build_clauses_tab(
    bundle_dir: Path,
    primary_ctx: tuple[list[str], list[str], list[bool]],
    scan_ctx: tuple[list[str], list[str], list[bool]],
    img_bank: dict[str, str],
    key_by_rel: dict[str, str],
) -> list[dict[str, Any]]:
    """Build 100% of `clauses.json` slices strictly isolated by per-clause `source_file`."""
    clauses_path = bundle_dir / "clauses.json"
    if not clauses_path.is_file():
        return []
    raw_clauses: list[dict[str, Any]] = json.loads(
        clauses_path.read_text(encoding="utf-8")
    )
    lines_cache: dict[str, list[str]] = {}
    primary_total = len(primary_ctx[0])
    scan_total = len(scan_ctx[0])

    def _get_file_lines(rel_src: str) -> list[str]:
        if rel_src not in lines_cache:
            cand = bundle_dir / rel_src
            if _is_within_root(cand, bundle_dir) and cand.is_file():
                lines_cache[rel_src] = cand.read_text(encoding="utf-8").splitlines()
            else:
                lines_cache[rel_src] = []
        return lines_cache[rel_src]

    slice_mds: list[str] = []
    for cl in raw_clauses:
        src_rel = str(cl.get("source_file") or f"{bundle_dir.name}.md")
        src_lines = _get_file_lines(src_rel)
        l_start = max(1, int(cl.get("line_start") or 1))
        l_end = max(l_start, int(cl.get("line_end") or l_start))
        slice_mds.append("\n".join(src_lines[l_start - 1 : l_end]) if src_lines else "")

    primary_viterbi_spans: list[tuple[int | None, int | None]] | None = None
    if primary_total > 0 and any(c.get("pdf_page_start") is None for c in raw_clauses):
        p_idx = PdfPageIndex.from_pdf(None, preloaded_pages=primary_ctx[0])
        if p_idx is not None:
            primary_viterbi_spans = locate_clause_spans_v25(
                p_idx, raw_clauses, slice_mds
            )

    scan_viterbi_spans: list[tuple[int | None, int | None]] | None = None
    if scan_total > 0:
        s_idx = PdfPageIndex.from_pdf(None, preloaded_pages=scan_ctx[0])
        if s_idx is not None:
            scan_viterbi_spans = locate_clause_spans_v25(s_idx, raw_clauses, slice_mds)

    items: list[dict[str, Any]] = []
    for idx, cl in enumerate(raw_clauses):
        src_rel = str(cl.get("source_file") or f"{bundle_dir.name}.md")
        l_start = max(1, int(cl.get("line_start") or 1))
        l_end = max(l_start, int(cl.get("line_end") or l_start))
        slice_md = slice_mds[idx]
        src_parent = (
            (bundle_dir / src_rel).parent
            if _is_within_root(bundle_dir / src_rel, bundle_dir)
            else bundle_dir
        )
        rewritten_md = rewrite_markdown_media_to_bank(
            slice_md, src_parent, bundle_dir, img_bank, key_by_rel
        )

        p_start, p_end = cl.get("pdf_page_start"), cl.get("pdf_page_end")
        if p_start is None and primary_viterbi_spans is not None:
            p_start, p_end = primary_viterbi_spans[idx]
        if p_start is None:
            for nxt in raw_clauses[idx + 1 : idx + 12]:
                if nxt.get("source_file") == src_rel and isinstance(
                    nxt.get("pdf_page_start"), int
                ):
                    p_start = nxt["pdf_page_start"]
                    p_end = nxt.get("pdf_page_end") or p_start
                    break
        p_pages = _clamp_pages(p_start, p_end, primary_total)
        if not p_pages and primary_total > 0:
            est_p = min(
                primary_total,
                max(
                    1,
                    round((idx / max(1, len(raw_clauses) - 1)) * (primary_total - 1))
                    + 1,
                ),
            )
            p_pages = [est_p]

        if scan_viterbi_spans is not None and scan_viterbi_spans[idx][0] is not None:
            sps, spe = scan_viterbi_spans[idx]
            s_pages = _clamp_pages(sps, spe, scan_total)
            s_mode = "text_matched"
        else:
            s_pages, s_mode = map_raw_scan_pages(
                "Clause",
                str(cl.get("clause_id") or ""),
                slice_md,
                p_pages,
                primary_total,
                scan_ctx,
            )
        cid = str(cl.get("clause_id") or f"clause-{idx + 1}")
        part_id = cl.get("part_id")
        chips = [f"ID: {cid}", f"File: {src_rel} (L{l_start}..L{l_end})"]
        if part_id:
            chips.append(f"Part: {part_id}")
        if cl.get("aliases"):
            chips.append("Aliases: " + ", ".join(str(a) for a in cl["aliases"]))
        if cl.get("amendment_pdf_path"):
            a_pgs = cl.get("amendment_pdf_pages") or []
            a_lbl = f"tr.{'..'.join(str(x) for x in a_pgs)}" if a_pgs else ""
            chips.append(f"VB sửa đổi: {cl['amendment_pdf_path']} {a_lbl}".strip())
        items.append(
            {
                "uid": f"clause::{cid}",
                "source_tab": "clauses",
                "id": cid,
                "badge": f"[{part_id}] {cid}" if part_id else cid,
                "title": str(cl.get("title") or cid),
                "subtitle": str(cl.get("breadcrumb") or ""),
                "chips": chips,
                "primary_pages": p_pages,
                "raw_scan_pages": s_pages,
                "raw_scan_mode": s_mode,
                "raw_md": slice_md,
                "html": _render_md_to_html_offline(rewritten_md),
                "payload": cl,
                "search_text": slice_md[:600],
            }
        )
    return items


def _build_tables_tab(
    bundle_dir: Path,
    primary_ctx: tuple[list[str], list[str], list[bool]],
    scan_ctx: tuple[list[str], list[str], list[bool]],
    img_bank: dict[str, str],
    key_by_rel: dict[str, str],
    hydrated_clauses: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Build 100% of 2D tables combining `tables_catalog.json`, `tables/json/`, and `tables/csv/`."""
    cat_path = bundle_dir / "tables" / "tables_catalog.json"
    if not cat_path.is_file():
        return []
    cat_data = json.loads(cat_path.read_text(encoding="utf-8"))
    entries = cat_data.get("tables", []) if isinstance(cat_data, dict) else []
    primary_total = len(primary_ctx[0])
    scan_total = len(scan_ctx[0])
    clauses_for_ref: list[dict[str, Any]] = []
    if hydrated_clauses:
        for hc in hydrated_clauses:
            pl = dict(hc.get("payload") or {})
            pgs = hc.get("primary_pages") or []
            if pgs and pl.get("pdf_page_start") is None:
                pl["pdf_page_start"] = pgs[0]
                pl["pdf_page_end"] = pgs[-1]
            clauses_for_ref.append(pl)
    elif (bundle_dir / "clauses.json").is_file():
        clauses_for_ref = json.loads(
            (bundle_dir / "clauses.json").read_text(encoding="utf-8")
        )

    primary_tbl_spans: list[tuple[int | None, int | None]] | None = None
    if primary_total > 0 and any(t.get("pdf_page_start") is None for t in entries):
        p_idx = PdfPageIndex.from_pdf(None, preloaded_pages=primary_ctx[0])
        if p_idx is not None:
            primary_tbl_spans = locate_table_spans_v25(
                p_idx, bundle_dir, entries, clauses_for_ref
            )

    scan_tbl_spans: list[tuple[int | None, int | None]] | None = None
    if scan_total > 0:
        s_idx = PdfPageIndex.from_pdf(None, preloaded_pages=scan_ctx[0])
        if s_idx is not None:
            scan_tbl_spans = locate_table_spans_v25(s_idx, bundle_dir, entries, [])

    items: list[dict[str, Any]] = []

    for idx_t, tbl in enumerate(entries):
        tid = str(tbl.get("table_id") or tbl.get("file_stem") or "table")
        csv_rel = str(tbl.get("csv_path") or f"tables/csv/{tid}.csv")
        json_rel = str(tbl.get("json_path") or f"tables/json/{tid}.json")
        csv_p = bundle_dir / csv_rel
        json_p = bundle_dir / json_rel
        tbl_json: dict[str, Any] = {}
        if _is_within_root(json_p, bundle_dir) and json_p.is_file():
            tbl_json = json.loads(json_p.read_text(encoding="utf-8"))
        grid_md = (
            _csv_to_md(csv_p)
            if (_is_within_root(csv_p, bundle_dir) and csv_p.is_file())
            else "_(Missing CSV)_"
        )
        unit = tbl_json.get("unit") or tbl.get("unit")
        footnotes = tbl.get("footnotes") or tbl_json.get("footnotes") or []
        header_lines = [f"### {tbl.get('title') or tid}"]
        if unit:
            header_lines.append(f"> **Đơn vị tính (`unit`):** `{unit}`")
        full_md = "\n\n".join(header_lines) + "\n\n" + grid_md
        if footnotes:
            full_md += "\n\n#### Chú thích chân bảng (`footnotes`):\n" + "\n".join(
                "- " + re.sub(r"^(\d+)([.)])\s+", r"\1\\\2 ", str(fn))
                for fn in footnotes
            )
        rewritten = rewrite_markdown_media_to_bank(
            full_md, bundle_dir, bundle_dir, img_bank, key_by_rel
        )

        tps, tpe = tbl.get("pdf_page_start"), tbl.get("pdf_page_end")
        if tps is None and primary_tbl_spans is not None:
            tps, tpe = primary_tbl_spans[idx_t]
        p_pages = _clamp_pages(tps, tpe, primary_total)
        if not p_pages and primary_total > 0:
            p_pages = _find_matching_pdf_pages(
                "Tables", Path(csv_rel).name, full_md, *primary_ctx, max_span=8
            ) or [1]
        if scan_tbl_spans is not None and scan_tbl_spans[idx_t][0] is not None:
            sps, spe = scan_tbl_spans[idx_t]
            s_pages = _clamp_pages(sps, spe, scan_total)
            s_mode = "text_matched"
        else:
            s_pages, s_mode = map_raw_scan_pages(
                "Tables", Path(csv_rel).name, full_md, p_pages, primary_total, scan_ctx
            )
        chips = [
            f"Table: {tid}",
            f"{tbl.get('rows_count', 0)}×{tbl.get('columns_count', 0)}",
            f"Archetype: {tbl.get('archetype', 'N/A')}",
        ]
        if tbl.get("part_id"):
            chips.append(f"Part: {tbl['part_id']}")
        if unit:
            chips.append(f"Unit: {unit}")
        payload = dict(tbl)
        payload["unit"] = unit
        items.append(
            {
                "uid": f"table::{tid}",
                "source_tab": "tables",
                "id": tid,
                "badge": tid,
                "title": str(tbl.get("title") or tid),
                "subtitle": "Tham chiếu bởi: "
                + (", ".join(tbl.get("referenced_by_clauses") or []) or "—"),
                "chips": chips,
                "primary_pages": p_pages,
                "raw_scan_pages": s_pages,
                "raw_scan_mode": s_mode,
                "raw_md": full_md,
                "html": _render_md_to_html_offline(rewritten),
                "payload": payload,
                "search_text": full_md[:600],
            }
        )
    return items


def _extract_image_context_snippet(
    bundle_dir: Path, fig: dict[str, Any]
) -> tuple[str, Path]:
    """Locate surrounding Markdown lines where an inline/table-cell figure is used."""
    img_name = Path(str(fig.get("image_relpath") or "")).name
    refs = fig.get("referenced_in") or [f"{bundle_dir.name}.md"]
    for rel in refs:
        cand = bundle_dir / str(rel)
        if not _is_within_root(cand, bundle_dir) or not cand.is_file():
            continue
        lines = cand.read_text(encoding="utf-8").splitlines()
        for idx, line in enumerate(lines):
            if img_name and img_name in line:
                lo = max(0, idx - 3)
                hi = min(len(lines), idx + 4)
                return "\n".join(lines[lo:hi]), cand.parent
    return "", bundle_dir


def _build_figures_tab(
    bundle_dir: Path,
    table_pages_by_id: dict[str, list[int]],
    annex_pages_by_rel: dict[str, list[int]],
    primary_ctx: tuple[list[str], list[str], list[bool]],
    scan_ctx: tuple[list[str], list[str], list[bool]],
    img_bank: dict[str, str],
    key_by_rel: dict[str, str],
) -> list[dict[str, Any]]:
    """Build 100% of figures including standalone cards AND `table_cell_sketch`/`inline_asset`."""
    cat_p = bundle_dir / "figures" / "figures_catalog.yaml"
    if not cat_p.is_file():
        return []
    cat_data = yaml.safe_load(cat_p.read_text(encoding="utf-8")) or {}
    figs = cat_data.get("figures", []) if isinstance(cat_data, dict) else []
    primary_total = len(primary_ctx[0])
    scan_total = len(scan_ctx[0])
    clauses_list: list[dict[str, Any]] = []
    if (bundle_dir / "clauses.json").is_file():
        clauses_list = json.loads(
            (bundle_dir / "clauses.json").read_text(encoding="utf-8")
        )
    tables_list: list[dict[str, Any]] = []
    if (bundle_dir / "tables" / "tables_catalog.json").is_file():
        tables_list = (
            json.loads(
                (bundle_dir / "tables" / "tables_catalog.json").read_text(
                    encoding="utf-8"
                )
            ).get("tables")
            or []
        )

    primary_fig_spans: list[tuple[int | None, int | None]] | None = None
    if primary_total > 0 and any(f.get("pdf_page_start") is None for f in figs):
        p_idx = PdfPageIndex.from_pdf(None, preloaded_pages=primary_ctx[0])
        if p_idx is not None:
            primary_fig_spans = locate_figure_spans_v25(
                p_idx, bundle_dir, figs, clauses_list, tables_list
            )

    scan_fig_spans: list[tuple[int | None, int | None]] | None = None
    if scan_total > 0:
        s_idx = PdfPageIndex.from_pdf(None, preloaded_pages=scan_ctx[0])
        if s_idx is not None:
            scan_fig_spans = locate_figure_spans_v25(
                s_idx, bundle_dir, figs, [], tables_list
            )

    items: list[dict[str, Any]] = []

    for idx_f, fig in enumerate(figs):
        fid = str(fig.get("figure_id") or fig.get("slug") or "fig")
        role = str(fig.get("role") or "standalone_figure")
        slug = str(fig.get("slug") or "")
        img_rel = str(fig.get("image_relpath") or "")
        card_p = bundle_dir / "figures" / "cards" / f"hinh_{slug}.md"
        if not card_p.is_file() and img_rel:
            card_p = bundle_dir / "figures" / "cards" / f"{Path(img_rel).stem}.md"

        if card_p.is_file():
            raw_md = card_p.read_text(encoding="utf-8")
            rewritten = rewrite_markdown_media_to_bank(
                raw_md, card_p.parent, bundle_dir, img_bank, key_by_rel
            )
        else:
            ctx_snip, ctx_parent = _extract_image_context_snippet(bundle_dir, fig)
            raw_md = f"### {fig.get('title') or fid}\n\n![{fid}]({img_rel})\n\n"
            rewritten = rewrite_markdown_media_to_bank(
                raw_md, bundle_dir, bundle_dir, img_bank, key_by_rel
            )
            if ctx_snip:
                raw_md += "#### Ngữ cảnh xuất hiện trong văn bản:\n\n" + ctx_snip
                rewritten += (
                    "\n\n#### Ngữ cảnh xuất hiện trong văn bản:\n\n"
                    + rewrite_markdown_media_to_bank(
                        ctx_snip, ctx_parent, bundle_dir, img_bank, key_by_rel
                    )
                )

        fps, fpe = fig.get("pdf_page_start"), fig.get("pdf_page_end")
        if fps is None and primary_fig_spans is not None:
            fps, fpe = primary_fig_spans[idx_f]
        p_pages = _clamp_pages(fps, fpe, primary_total)
        parent_tbl = str(fig.get("parent_table_id") or "")
        if not p_pages and parent_tbl in table_pages_by_id:
            p_pages = table_pages_by_id[parent_tbl]
        if not p_pages:
            for ref_rel in fig.get("referenced_in") or []:
                if str(ref_rel) in annex_pages_by_rel:
                    p_pages = annex_pages_by_rel[str(ref_rel)][:3]
                    break
        if not p_pages and primary_total > 0:
            p_pages = _find_matching_pdf_pages(
                "Figure", fid, raw_md, *primary_ctx, max_span=4
            ) or [1]

        if scan_fig_spans is not None and scan_fig_spans[idx_f][0] is not None:
            sps, spe = scan_fig_spans[idx_f]
            s_pages = _clamp_pages(sps, spe, scan_total)
            s_mode = "text_matched"
        else:
            s_pages, s_mode = map_raw_scan_pages(
                "Figure", fid, raw_md, p_pages, primary_total, scan_ctx
            )
        chips = [f"ID: {fid}", f"Role: {role}", f"Asset: {img_rel}"]
        if parent_tbl:
            chips.append(f"Parent Table: {parent_tbl}")
        items.append(
            {
                "uid": f"figure::{fid}",
                "source_tab": "figures",
                "id": fid,
                "badge": f"[{role}] {fid}",
                "title": str(fig.get("title") or fid),
                "subtitle": "Tệp chứa: "
                + (", ".join(fig.get("referenced_in") or []) or card_p.name),
                "chips": chips,
                "primary_pages": p_pages,
                "raw_scan_pages": s_pages,
                "raw_scan_mode": s_mode,
                "raw_md": raw_md,
                "html": _render_md_to_html_offline(rewritten),
                "payload": fig,
                "search_text": raw_md[:400],
            }
        )
    return items


def _build_templates_tab(
    bundle_dir: Path,
    primary_ctx: tuple[list[str], list[str], list[bool]],
    scan_ctx: tuple[list[str], list[str], list[bool]],
    img_bank: dict[str, str],
    key_by_rel: dict[str, str],
) -> list[dict[str, Any]]:
    """Build 100% of atomic templates with YAML frontmatter inspection."""
    tpl_dir = bundle_dir / "templates"
    if not tpl_dir.is_dir():
        return []
    cat_map: dict[str, dict[str, Any]] = {}
    cat_entries: list[dict[str, Any]] = []
    cat_p = tpl_dir / "templates_catalog.json"
    if cat_p.is_file():
        cat_obj = json.loads(cat_p.read_text(encoding="utf-8"))
        cat_entries = list(cat_obj.get("templates", []))
        for entry in cat_entries:
            cat_map[str(entry.get("rel_path") or "")] = entry

    primary_total = len(primary_ctx[0])
    scan_total = len(scan_ctx[0])
    scan_tpl_by_rel: dict[str, tuple[int | None, int | None]] = {}
    if scan_total > 0 and cat_entries:
        s_idx = PdfPageIndex.from_pdf(None, preloaded_pages=scan_ctx[0])
        if s_idx is not None:
            s_spans = locate_template_spans_v25(s_idx, bundle_dir, cat_entries)
            for ce, sp in zip(cat_entries, s_spans, strict=True):
                scan_tpl_by_rel[str(ce.get("rel_path") or "")] = sp
    items: list[dict[str, Any]] = []
    for tf in sorted(tpl_dir.rglob("*.md"), key=lambda p: p.as_posix()):
        if not _is_within_root(tf, bundle_dir):
            continue
        rel = tf.resolve().relative_to(bundle_dir.resolve()).as_posix()
        raw_md = tf.read_text(encoding="utf-8")
        fm_dict: dict[str, Any] = {}
        m_fm = re.match(r"\A---\n([\s\S]*?)\n---\n?", raw_md)
        if m_fm:
            try:
                fm_dict = yaml.safe_load(m_fm.group(1)) or {}
            except yaml.YAMLError:
                fm_dict = {}
        cat_entry = cat_map.get(rel, {})
        tid = str(cat_entry.get("template_id") or fm_dict.get("template_id") or tf.stem)
        code = str(cat_entry.get("code") or fm_dict.get("form_code") or tf.stem)
        title = str(cat_entry.get("title") or fm_dict.get("title") or tf.name)
        p_pages = _clamp_pages(
            cat_entry.get("pdf_page_start"),
            cat_entry.get("pdf_page_end"),
            primary_total,
        )
        if not p_pages and primary_total > 0:
            p_pages = _find_matching_pdf_pages(
                "Templates", tf.name, raw_md, *primary_ctx, max_span=10
            ) or [1]
        if rel in scan_tpl_by_rel and scan_tpl_by_rel[rel][0] is not None:
            sps, spe = scan_tpl_by_rel[rel]
            s_pages = _clamp_pages(sps, spe, scan_total)
            s_mode = "text_matched"
        else:
            s_pages, s_mode = map_raw_scan_pages(
                "Templates", tf.name, raw_md, p_pages, primary_total, scan_ctx
            )
        rewritten = rewrite_markdown_media_to_bank(
            raw_md, tf.parent, bundle_dir, img_bank, key_by_rel
        )
        payload = {"catalog_entry": cat_entry, "frontmatter": fm_dict, "rel_path": rel}
        items.append(
            {
                "uid": f"template::{tid}",
                "source_tab": "templates",
                "id": tid,
                "badge": code,
                "title": title,
                "subtitle": rel,
                "chips": [
                    f"Code: {code}",
                    f"Path: {rel}",
                    f"Frontmatter keys: {len(fm_dict)}",
                ],
                "primary_pages": p_pages,
                "raw_scan_pages": s_pages,
                "raw_scan_mode": s_mode,
                "raw_md": raw_md,
                "html": _render_md_to_html_offline(rewritten),
                "payload": payload,
                "search_text": raw_md[:600],
            }
        )
    return items


def _build_annexes_and_vbhn_tab(
    bundle_dir: Path,
    primary_ctx: tuple[list[str], list[str], list[bool]],
    scan_ctx: tuple[list[str], list[str], list[bool]],
    img_bank: dict[str, str],
    key_by_rel: dict[str, str],
) -> tuple[list[dict[str, Any]], dict[str, list[int]]]:
    """Iterate each `annexes/*.md` independently with per-file `annexes_catalog.json` ranges."""
    primary_total = len(primary_ctx[0])
    cat_map: dict[str, dict[str, Any]] = {}
    cat_p = bundle_dir / "annexes" / "annexes_catalog.json"
    if cat_p.is_file():
        cat_obj = json.loads(cat_p.read_text(encoding="utf-8"))
        for entry in cat_obj.get("annexes", []):
            cat_map[str(entry.get("rel_path") or "")] = entry

    items: list[dict[str, Any]] = []
    annex_pages_by_rel: dict[str, list[int]] = {}
    anx_dir = bundle_dir / "annexes"
    if anx_dir.is_dir():
        for af in sorted(anx_dir.glob("*.md"), key=lambda p: p.as_posix()):
            if not _is_within_root(af, bundle_dir):
                continue
            rel = af.resolve().relative_to(bundle_dir.resolve()).as_posix()
            raw_md = af.read_text(encoding="utf-8")
            entry = cat_map.get(rel, {})
            aid = str(entry.get("annex_id") or af.stem)
            code = str(entry.get("code") or af.stem)
            p_pages = _clamp_pages(
                entry.get("pdf_page_start"), entry.get("pdf_page_end"), primary_total
            )
            if not p_pages and primary_total > 0:
                p_pages = _find_matching_pdf_pages(
                    "Annexes", af.name, raw_md, *primary_ctx, max_span=20
                ) or [1]
            annex_pages_by_rel[rel] = p_pages
            s_pages, s_mode = map_raw_scan_pages(
                "Annexes", af.name, raw_md, p_pages, primary_total, scan_ctx
            )
            rewritten = rewrite_markdown_media_to_bank(
                raw_md, af.parent, bundle_dir, img_bank, key_by_rel
            )
            items.append(
                {
                    "uid": f"annex::{aid}",
                    "source_tab": "annexes",
                    "id": aid,
                    "badge": code,
                    "title": re.sub(
                        r"<[^>]+>", "", str(entry.get("title") or af.name)
                    ).strip(),
                    "subtitle": rel,
                    "chips": [
                        f"Annex: {code}",
                        f"Status: {entry.get('normative_status', 'N/A')}",
                        f"Path: {rel}",
                    ],
                    "primary_pages": p_pages,
                    "raw_scan_pages": s_pages,
                    "raw_scan_mode": s_mode,
                    "raw_md": raw_md,
                    "html": _render_md_to_html_offline(rewritten),
                    "payload": entry or {"rel_path": rel},
                    "search_text": raw_md[:600],
                }
            )

    for special_name, label in (
        ("bang_so_sanh_thay_doi.md", "Ma trận So sánh Hợp nhất VBHN"),
        ("index.md", "Bản đồ Định vị Bundle (index.md)"),
    ):
        sp = bundle_dir / special_name
        if sp.is_file():
            raw_md = sp.read_text(encoding="utf-8")
            p_pages = [1] if primary_total > 0 else []
            s_pages = [1] if len(scan_ctx[0]) > 0 else []
            rewritten = rewrite_markdown_media_to_bank(
                raw_md, bundle_dir, bundle_dir, img_bank, key_by_rel
            )
            items.append(
                {
                    "uid": f"doc::{special_name}",
                    "source_tab": "annexes",
                    "id": special_name,
                    "badge": "VBHN" if "so_sanh" in special_name else "INDEX",
                    "title": label,
                    "subtitle": special_name,
                    "chips": [f"File: {special_name}"],
                    "primary_pages": p_pages,
                    "raw_scan_pages": s_pages,
                    "raw_scan_mode": "interpolated",
                    "raw_md": raw_md,
                    "html": _render_md_to_html_offline(rewritten),
                    "payload": {"rel_path": special_name},
                    "search_text": raw_md[:600],
                }
            )
    return items, annex_pages_by_rel


def build_auto_hotspots(
    tabs: dict[str, list[dict[str, Any]]], limit: int = 15
) -> list[dict[str, Any]]:
    """Deterministically rank high-risk visual/semantic hotspots across all compartments."""
    scored: list[tuple[float, str, dict[str, Any], str]] = []

    for cl in tabs.get("clauses", []):
        md = cl["raw_md"]
        payload = cl["payload"]
        score = 0.0
        reasons: list[str] = []
        if re.search(r"\\begin\{(?:aligned|cases|gather)\}", md):
            score += 6.0
            reasons.append("Công thức KaTeX đa dòng")
        elif "$$" in md:
            score += 3.5
            reasons.append("Công thức toán học")
        if payload.get("aliases"):
            score += 4.5
            reasons.append("Neo đồng vị (aliases)")
        if re.search(r"[“\"']Điều\s+\d+", md):
            score += 5.0
            reasons.append("Khối trích dẫn sửa đổi “Điều...”")
        if payload.get("part_id") and str(cl["id"]).endswith("-muc-1"):
            score += 4.0
            reasons.append(f"Ranh giới mở đầu Phần {payload['part_id']}")
        if score > 0:
            scored.append((score, cl["uid"], cl, " + ".join(reasons)))

    for tb in tabs.get("tables", []):
        md = tb["raw_md"]
        payload = tb["payload"]
        score = 0.0
        reasons = []
        if "__CCBA_IMG_" in tb["html"] or "[Sơ đồ:" in md:
            score += 6.5
            reasons.append("Bảng chứa sơ đồ trong ô")
        if "<br>" in md and int(payload.get("rows_count") or 0) >= 10:
            score += 4.0
            reasons.append("Bảng gộp dòng <br> phức hợp")
        if int(payload.get("footnotes_count") or 0) >= 2:
            score += 3.0
            reasons.append("Bảng nhiều chú thích chân")
        if score > 0:
            scored.append((score, tb["uid"], tb, " + ".join(reasons)))

    for fg in tabs.get("figures", [])[:6]:
        role = str(fg["payload"].get("role") or "")
        score = 5.2 if role in ("table_cell_sketch", "inline_asset") else 3.8
        scored.append((score, fg["uid"], fg, f"Kiểm tra thị giác ({role})"))

    for tp in tabs.get("templates", [])[:3]:
        scored.append((4.2, tp["uid"], tp, "Biểu mẫu hành chính + Frontmatter v2.5"))

    for ax in tabs.get("annexes", []):
        if ax["id"] == "bang_so_sanh_thay_doi.md":
            scored.append((5.8, ax["uid"], ax, "Ma trận đối chiếu sửa đổi VBHN"))

    scored.sort(key=lambda x: (-round(x[0], 4), x[1]))
    hotspots: list[dict[str, Any]] = []
    for score, _uid, item, reason in scored[:limit]:
        clone = dict(item)
        clone["chips"] = [
            f"🔥 Hotspot ({score:.1f}đ): {reason}",
            *item.get("chips", []),
        ]
        hotspots.append(clone)
    return hotspots


def build_single_bundle_portal_page(
    sample: dict[str, str],
    portal_dir: Path,
    all_samples: list[dict[str, str]],
    *,
    dpi: int = 165,
    force: bool = False,
) -> dict[str, Any]:
    """Build a 100% self-contained `<slug>.html` with inline PDF pages and deduplicated `img_bank`."""
    bundle_dir = LEGAL_DOCS_DIR / sample["rel_dir"]
    slug = bundle_dir.name
    meta = (
        yaml.safe_load((bundle_dir / "metadata.yaml").read_text(encoding="utf-8")) or {}
    )
    pdf_origin = str(meta.get("pdf_origin") or "unknown")

    sources_dir = bundle_dir / "sources"
    primary_pdf = next(
        (
            p
            for p in [
                sources_dir / f"{slug}.pdf",
                *(
                    sorted(
                        p
                        for p in sources_dir.glob("*.pdf")
                        if "_raw_scan" not in p.name
                    )
                    if sources_dir.is_dir()
                    else []
                ),
            ]
            if p.is_file()
        ),
        None,
    )
    raw_scan_pdf = next(
        (
            p
            for p in (
                sorted(sources_dir.glob("*raw_scan*.pdf"))
                if sources_dir.is_dir()
                else []
            )
            if p.is_file()
        ),
        None,
    )

    ocr_cache_dir = portal_dir / "ocr_cache"
    primary_ctx = extract_pdf_text_context(primary_pdf, ocr_cache_dir=ocr_cache_dir)
    scan_ctx = extract_pdf_text_context(raw_scan_pdf, ocr_cache_dir=ocr_cache_dir)
    sym_audit = run_symmetry_audit(bundle_dir)

    img_bank: dict[str, str] = {}
    key_by_rel: dict[str, str] = {}

    clauses = _build_clauses_tab(
        bundle_dir, primary_ctx, scan_ctx, img_bank, key_by_rel
    )
    tables = _build_tables_tab(
        bundle_dir, primary_ctx, scan_ctx, img_bank, key_by_rel, clauses
    )
    annexes, annex_pages_by_rel = _build_annexes_and_vbhn_tab(
        bundle_dir, primary_ctx, scan_ctx, img_bank, key_by_rel
    )
    table_pages_by_id = {t["id"]: t["primary_pages"] for t in tables}
    figures = _build_figures_tab(
        bundle_dir,
        table_pages_by_id,
        annex_pages_by_rel,
        primary_ctx,
        scan_ctx,
        img_bank,
        key_by_rel,
    )
    templates = _build_templates_tab(
        bundle_dir, primary_ctx, scan_ctx, img_bank, key_by_rel
    )

    tabs: dict[str, list[dict[str, Any]]] = {
        "clauses": clauses,
        "tables": tables,
        "figures": figures,
        "templates": templates,
        "annexes": annexes,
    }
    tabs["hotspots"] = build_auto_hotspots(tabs)

    text_and_figs_est = len(json.dumps(tabs, ensure_ascii=False)) + len(
        json.dumps(img_bank, ensure_ascii=False)
    )
    remaining_pdf_budget = max(6_500_000, 17_500_000 - text_and_figs_est)
    has_scan = len(scan_ctx[0]) > 0
    primary_budget = int(remaining_pdf_budget * (0.55 if has_scan else 1.0))
    scan_budget = int(remaining_pdf_budget * 0.45) if has_scan else 0

    existing_html = portal_dir / f"{slug}.html"
    reused_banks = False
    pdf_primary_map: dict[str, str] = {}
    pdf_scan_map: dict[str, str] = {}
    primary_dpi_info = "0 DPI"
    scan_dpi_info = "0 DPI"
    if not force and existing_html.is_file():
        try:
            ex_raw = existing_html.read_text(encoding="utf-8")
            m_tag = "<script>window.CCBA_BUNDLE_AUDIT = "
            if m_tag in ex_raw:
                e0 = ex_raw.index(m_tag) + len(m_tag)
                e1 = ex_raw.index(";</script>", e0)
                ex_obj = json.loads(ex_raw[e0:e1])
                ex_p = ex_obj.get("pdf_primary") or {}
                ex_s = ex_obj.get("pdf_raw_scan") or {}
                if (
                    len(ex_p) == len(primary_ctx[0])
                    and len(ex_s) == len(scan_ctx[0])
                    and sum(len(str(v)) for v in ex_p.values()) <= primary_budget
                    and sum(len(str(v)) for v in ex_s.values()) <= scan_budget
                ):
                    pdf_primary_map = ex_p
                    pdf_scan_map = ex_s
                    primary_dpi_info = str(
                        (ex_obj.get("meta") or {}).get("primary_dpi_info") or "cached"
                    )
                    scan_dpi_info = str(
                        (ex_obj.get("meta") or {}).get("raw_scan_dpi_info") or "cached"
                    )
                    reused_banks = True
        except (OSError, ValueError, json.JSONDecodeError):
            reused_banks = False

    if not reused_banks:
        pdf_primary_map, primary_dpi_info = encode_all_pdf_pages_within_budget(
            primary_pdf,
            portal_dir / "pages" / slug / "primary",
            primary_budget,
            is_raw_scan=False,
            max_dpi=dpi,
        )
        pdf_scan_map, scan_dpi_info = encode_all_pdf_pages_within_budget(
            raw_scan_pdf,
            portal_dir / "pages" / slug / "raw_scan",
            scan_budget,
            is_raw_scan=True,
            max_dpi=min(dpi, 132),
        )

    bundle_payload = {
        "meta": {
            "slug": slug,
            "group_title": sample["group_title"],
            "rationale": sample["rationale"],
            "pdf_origin": pdf_origin,
            "primary_pages": len(primary_ctx[0]),
            "raw_scan_pages": len(scan_ctx[0]),
            "primary_dpi_info": primary_dpi_info,
            "raw_scan_dpi_info": scan_dpi_info,
            "embedded_figures": len(img_bank),
            "symmetry_audit": sym_audit,
        },
        "img_bank": img_bank,
        "pdf_primary": pdf_primary_map,
        "pdf_raw_scan": pdf_scan_map,
        "tabs": tabs,
    }
    portal_dir.mkdir(parents=True, exist_ok=True)
    html_text = build_bundle_inspector_html(
        slug,
        safe_inline_json(bundle_payload),
        all_samples,
        has_raw_scan=has_scan,
        all_clean=bool(sym_audit.get("all_clean")),
    )
    out_html = portal_dir / f"{slug}.html"
    out_html.write_text(html_text, encoding="utf-8")
    lite_bundle = _build_compact_lite_bundle(bundle_payload)

    return {
        "slug": slug,
        "group_short": sample["group_short"],
        "group_title": sample["group_title"],
        "rationale": sample["rationale"],
        "pdf_origin": pdf_origin,
        "primary_pages": len(primary_ctx[0]),
        "raw_scan_pages": len(scan_ctx[0]),
        "primary_dpi_info": primary_dpi_info,
        "html_mb": round(out_html.stat().st_size / (1024 * 1024), 2),
        "clauses_count": len(clauses),
        "tables_count": len(tables),
        "figures_count": len(figures),
        "templates_count": len(templates),
        "annexes_count": len(annexes),
        "hotspots_count": len(tabs["hotspots"]),
        "top_hotspots": [
            {"id": h["id"], "badge": h["badge"], "title": h["title"]}
            for h in tabs["hotspots"][:5]
        ],
        "_lite_bundle": lite_bundle,
    }


MAX_IDE_INDEX_HTML_BYTES = 16_000_000
MAX_IDE_BUNDLE_HTML_BYTES = 19_950_000


def _build_compact_lite_bundle(
    bundle_payload: dict[str, Any],
    *,
    max_pdf_bytes: int = 950_000,
) -> dict[str, Any]:
    """Build a size-capped embedded SPA preview bundle so `index.html` stays well under 20 MB."""
    tabs = bundle_payload.get("tabs") or {}
    img_bank = bundle_payload.get("img_bank") or {}
    pdf_primary_map = bundle_payload.get("pdf_primary") or {}
    hotspots = tabs.get("hotspots") or []

    hs_token_re = re.compile(r"__CCBA_IMG_\d+__")
    hs_img_bank: dict[str, str] = {}
    hs_pdf_primary: dict[str, str] = {}
    used_pdf_bytes = 0

    lite_hotspots: list[dict[str, Any]] = []
    for hs_item in hotspots:
        for tok in hs_token_re.findall(str(hs_item.get("html") or "")):
            if tok in img_bank:
                hs_img_bank[tok] = img_bank[tok]
        hs_copy = dict(hs_item)
        raw_md = str(hs_copy.get("raw_md") or "")
        if len(raw_md) > 8000:
            hs_copy["raw_md"] = (
                raw_md[:8000]
                + "\n\n... [Xem đầy đủ 100% Raw Markdown sau khi nâng cấp nạp tệp đầy đủ] ..."
            )
        lite_hotspots.append(hs_copy)

    # Pass 1: guarantee opening page of hotspots first within per-bundle budget
    for hs_item in hotspots:
        pages = hs_item.get("primary_pages") or []
        if not pages:
            continue
        p_key = str(pages[0])
        uri = pdf_primary_map.get(p_key)
        if not uri or p_key in hs_pdf_primary:
            continue
        if hs_pdf_primary and used_pdf_bytes + len(uri) > max_pdf_bytes:
            continue
        hs_pdf_primary[p_key] = uri
        used_pdf_bytes += len(uri)

    # Pass 2: include trailing/second hotspot pages while under `max_pdf_bytes`
    for hs_item in hotspots:
        for pno in (hs_item.get("primary_pages") or [])[1:3]:
            p_key = str(pno)
            uri = pdf_primary_map.get(p_key)
            if not uri or p_key in hs_pdf_primary:
                continue
            if used_pdf_bytes + len(uri) > max_pdf_bytes:
                break
            hs_pdf_primary[p_key] = uri
            used_pdf_bytes += len(uri)

    lite: dict[str, Any] = {
        "meta": {
            **(bundle_payload.get("meta") or {}),
            "is_embedded_lite": True,
            "full_counts": {k: len(v) for k, v in tabs.items()},
        },
        "img_bank": hs_img_bank,
        "pdf_primary": hs_pdf_primary,
        "pdf_raw_scan": {},
        "tabs": {
            "hotspots": lite_hotspots,
            "clauses": [],
            "tables": [],
            "figures": [],
            "templates": [],
            "annexes": [],
        },
    }
    if "auto_punchlist" in bundle_payload:
        lite["auto_punchlist"] = bundle_payload["auto_punchlist"]
    return lite


def verify_portal_output(portal_dir: Path, expected_slugs: list[str]) -> list[str]:
    """Run deterministic Pre-Flight Smoke Check ensuring 100% inline data-URI resolution and <20MB IDE budget."""
    errors: list[str] = []
    index_p = portal_dir / "index.html"
    if not index_p.is_file():
        errors.append("Missing index.html in portal directory.")

    token_re = re.compile(r"__CCBA_IMG_\d+__")
    ext_img_re = re.compile(r'(?:src=|")((?:assets|pages)/[^"\'<>\\\s]+)')
    marker = "<script>window.CCBA_BUNDLE_AUDIT = "
    idx_marker = "<script>window.CCBA_PORTAL_INDEX = "

    if index_p.is_file():
        idx_sz = index_p.stat().st_size
        if idx_sz > MAX_IDE_INDEX_HTML_BYTES:
            errors.append(
                f"index.html: size {idx_sz} bytes exceeds IDE Preview budget {MAX_IDE_INDEX_HTML_BYTES} (<20MB)"
            )
        idx_raw = index_p.read_text(encoding="utf-8")
        if "\u2028" in idx_raw or "\u2029" in idx_raw:
            errors.append("index.html: unescaped U+2028/U+2029 in HTML")
        if (
            "ground_truth_secret" in idx_raw
            or "okf_v25_calibration_secret_v1" in idx_raw
        ):
            errors.append(
                "index.html: leaked calibration ground_truth_secret into portal HTML"
            )
        if idx_marker in idx_raw:
            i_start = idx_raw.find(idx_marker) + len(idx_marker)
            i_end = idx_raw.find(";</script>", i_start)
            if i_end == -1:
                errors.append(
                    "index.html: malformed CCBA_PORTAL_INDEX script terminator"
                )
            else:
                idx_slice = idx_raw[i_start:i_end]
                if "</script" in idx_slice.lower():
                    errors.append("index.html: leaked </script inside inline JSON")
                idx_payload = json.loads(idx_slice)
                embedded = idx_payload.get("embedded_bundles") or {}
                for slug in expected_slugs:
                    eb = embedded.get(slug)
                    if not isinstance(eb, dict):
                        errors.append(f"index.html: missing embedded_bundles[{slug!r}]")
                        continue
                    eb_imgs = eb.get("img_bank") or {}
                    eb_pdfs = eb.get("pdf_primary") or {}
                    hotspots = (eb.get("tabs") or {}).get("hotspots") or []
                    for hs in hotspots:
                        for tok in token_re.findall(hs.get("html") or ""):
                            if not str(eb_imgs.get(tok, "")).startswith("data:image/"):
                                errors.append(
                                    f"index.html [{slug}:{hs['id']}]: unresolved embedded token {tok}"
                                )
                    for p_key, uri in eb_pdfs.items():
                        if not str(uri).startswith("data:image/png;base64,"):
                            errors.append(
                                f"index.html [{slug}]: invalid embedded PDF URI for page {p_key}"
                            )
                    if (
                        hotspots
                        and int((eb.get("meta") or {}).get("primary_pages") or 0) > 0
                        and not eb_pdfs
                    ):
                        errors.append(
                            f"index.html [{slug}]: empty embedded PDF preview bank"
                        )

    for slug in expected_slugs:
        html_p = portal_dir / f"{slug}.html"
        if not html_p.is_file():
            errors.append(f"{slug}: missing {slug}.html")
            continue
        b_sz = html_p.stat().st_size
        if b_sz > MAX_IDE_BUNDLE_HTML_BYTES:
            errors.append(
                f"{slug}: size {b_sz} bytes exceeds IDE Preview 20MB limit ({MAX_IDE_BUNDLE_HTML_BYTES})"
            )
        raw = html_p.read_text(encoding="utf-8")
        if "\u2028" in raw or "\u2029" in raw:
            errors.append(f"{slug}: unescaped U+2028/U+2029 in HTML")
        if "ground_truth_secret" in raw or "okf_v25_calibration_secret_v1" in raw:
            errors.append(
                f"{slug}: leaked calibration ground_truth_secret into bundle HTML"
            )
        if ext_img_re.search(raw):
            errors.append(
                f"{slug}: residual external pages/ or assets/ path breaks IDE Preview"
            )
        m_start = raw.find(marker)
        if m_start == -1:
            errors.append(f"{slug}: missing inline CCBA_BUNDLE_AUDIT payload")
            continue
        j_start = m_start + len(marker)
        j_end = raw.find(";</script>", j_start)
        if j_end == -1:
            errors.append(f"{slug}: malformed inline script terminator")
            continue
        json_slice = raw[j_start:j_end]
        if "</script" in json_slice.lower():
            errors.append(f"{slug}: leaked </script inside inline JSON")
        payload = json.loads(json_slice)
        meta = payload["meta"]
        p_total = int(meta["primary_pages"])
        s_total = int(meta["raw_scan_pages"])
        p_bank = payload.get("pdf_primary") or {}
        s_bank = payload.get("pdf_raw_scan") or {}
        img_bank = payload.get("img_bank") or {}

        for pno in range(1, p_total + 1):
            uri = p_bank.get(str(pno), "")
            if not str(uri).startswith("data:image/png;base64,"):
                errors.append(
                    f"{slug}: missing inline data:image URI for primary page {pno}"
                )
                break
        for pno in range(1, s_total + 1):
            uri = s_bank.get(str(pno), "")
            if not str(uri).startswith("data:image/png;base64,"):
                errors.append(
                    f"{slug}: missing inline data:image URI for raw_scan page {pno}"
                )
                break

        for tab_name, items in payload["tabs"].items():
            for it in items:
                for tok in token_re.findall(it.get("html") or ""):
                    if not str(img_bank.get(tok, "")).startswith("data:image/"):
                        errors.append(
                            f"{slug} [{tab_name}:{it['id']}]: unresolved img_bank token {tok}"
                        )
                for p in it.get("primary_pages") or []:
                    if not (1 <= int(p) <= max(1, p_total)):
                        errors.append(
                            f"{slug} [{tab_name}:{it['id']}]: out-of-range primary page {p}/{p_total}"
                        )
                for p in it.get("raw_scan_pages") or []:
                    if s_total > 0 and not (1 <= int(p) <= s_total):
                        errors.append(
                            f"{slug} [{tab_name}:{it['id']}]: out-of-range raw_scan page {p}/{s_total}"
                        )
    return errors


def build_stratified_portal(
    portal_dir: Path = DEFAULT_PORTAL_DIR,
    selected_slugs: list[str] | None = None,
    *,
    dpi: int = 165,
    force: bool = False,
    verify: bool = True,
) -> dict[str, Any]:
    """Render the full 100% self-contained Stratified Visual Audit Portal and verify."""
    portal_dir.mkdir(parents=True, exist_ok=True)
    samples = [
        dict(s)
        for s in STRATIFIED_SAMPLES
        if not selected_slugs or s["slug"] in set(selected_slugs)
    ]
    summaries: list[dict[str, Any]] = []
    embedded_bundles: dict[str, dict[str, Any]] = {}
    for sample in samples:
        summary = build_single_bundle_portal_page(
            sample, portal_dir, samples, dpi=dpi, force=force
        )
        lite = summary.pop("_lite_bundle", None)
        if isinstance(lite, dict):
            embedded_bundles[summary["slug"]] = lite
        summaries.append(summary)

    portal_payload = {"bundles": summaries, "embedded_bundles": embedded_bundles}
    index_html = build_portal_index_html(safe_inline_json(portal_payload), summaries)
    (portal_dir / "index.html").write_text(index_html, encoding="utf-8")

    smoke_errors = (
        verify_portal_output(portal_dir, [s["slug"] for s in samples]) if verify else []
    )
    return {
        "portal_dir": str(portal_dir),
        "bundles": summaries,
        "smoke_errors": smoke_errors,
    }


_ALLOWED_HTML_FILE_RE = re.compile(r"^[a-z0-9_]+\.html$")
_ALLOWED_WEBVIEW_ORIGIN_RE = re.compile(r"^vscode-webview://[a-zA-Z0-9._-]+$")


def _resolve_allowed_cors_origin(origin: str | None, port: int) -> str | None:
    """Validate Origin header against strict loopback & IDE webview allow-list (never wildcard `*`)."""
    if not origin:
        return None
    trimmed = origin.strip()
    if trimmed in (
        f"http://127.0.0.1:{port}",
        f"http://localhost:{port}",
        "http://127.0.0.1:8765",
        "http://localhost:8765",
        # Opaque origin sent by local sandboxed IDE srcdoc Preview and file:// documents on 127.0.0.1
        "null",
    ):
        return trimmed
    if _ALLOWED_WEBVIEW_ORIGIN_RE.match(trimmed):
        return trimmed
    return None


def create_portal_http_server(
    portal_dir: Path,
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
) -> ThreadingHTTPServer:
    """Create a read-only loopback-only HTTP server strictly confined to `portal_dir/*.html`."""
    if host not in ("127.0.0.1", "localhost"):
        raise ValueError(
            f"Security violation: portal server must bind to 127.0.0.1 or localhost, got {host!r}"
        )
    portal_root = portal_dir.resolve()
    portal_prefix = str(portal_root) + os.sep

    class _PortalReadOnlyHandler(BaseHTTPRequestHandler):
        server_version = "CCBAVisualAuditPortal/2.5"

        def log_message(self, fmt: str, *args: Any) -> None:
            sys.stderr.write(f"[portal-127.0.0.1] {fmt % args}\n")

        def _send_security_headers(self) -> bool:
            _, bound_port = self.server.server_address[:2]
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "SAMEORIGIN")
            self.send_header(
                "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
            )
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", CSP_CONTENT)
            origin = self.headers.get("Origin")
            allowed_origin = _resolve_allowed_cors_origin(origin, int(bound_port))
            if origin and not allowed_origin:
                return False
            if allowed_origin:
                self.send_header("Access-Control-Allow-Origin", allowed_origin)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
                self.send_header("Access-Control-Allow-Private-Network", "true")
            return True

        def _resolve_safe_html_target(self) -> tuple[int, Path | None]:
            raw_path = unquote(urlsplit(self.path).path)
            if ".." in raw_path or "\\" in raw_path or "\x00" in raw_path:
                return 403, None
            rel = "index.html" if raw_path in ("", "/") else raw_path.lstrip("/")
            if "/" in rel or not _ALLOWED_HTML_FILE_RE.match(rel):
                return 403, None
            candidate = (portal_root / rel).resolve()
            if not str(candidate).startswith(portal_prefix):
                return 403, None
            if not candidate.is_file():
                return 404, None
            return 200, candidate

        def _reject_unsupported_method(self) -> None:
            self.send_response(405)
            self._send_security_headers()
            self.send_header("Allow", "GET, HEAD, OPTIONS")
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_OPTIONS(self) -> None:
            origin = self.headers.get("Origin")
            _, bound_port = self.server.server_address[:2]
            if origin and not _resolve_allowed_cors_origin(origin, int(bound_port)):
                self.send_response(403)
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            self.send_response(204)
            self._send_security_headers()
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_HEAD(self) -> None:
            self._serve_html(send_body=False)

        def do_GET(self) -> None:
            self._serve_html(send_body=True)

        def do_POST(self) -> None:
            self._reject_unsupported_method()

        def do_PUT(self) -> None:
            self._reject_unsupported_method()

        def do_DELETE(self) -> None:
            self._reject_unsupported_method()

        def do_PATCH(self) -> None:
            self._reject_unsupported_method()

        def _serve_html(self, *, send_body: bool) -> None:
            origin = self.headers.get("Origin")
            _, bound_port = self.server.server_address[:2]
            if origin and not _resolve_allowed_cors_origin(origin, int(bound_port)):
                self.send_response(403)
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            code, target = self._resolve_safe_html_target()
            if code != 200 or target is None:
                self.send_response(code)
                self._send_security_headers()
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                msg = b"Forbidden" if code == 403 else b"Not Found"
                self.send_header("Content-Length", str(len(msg)))
                self.end_headers()
                if send_body:
                    self.wfile.write(msg)
                return
            payload = target.read_bytes()
            self.send_response(200)
            self._send_security_headers()
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            if send_body:
                self.wfile.write(payload)

    return ThreadingHTTPServer((host, port), _PortalReadOnlyHandler)


def retemplate_existing_portal(
    portal_dir: Path,
    *,
    auto_punchlist_path: Path | None = None,
) -> list[str]:
    """Re-apply current HTML/CSS/JS templates and optional AI punchlist via `safe_inline_json`."""
    idx_p = portal_dir / "index.html"
    idx_marker = "<script>window.CCBA_PORTAL_INDEX = "
    bnd_marker = "<script>window.CCBA_BUNDLE_AUDIT = "
    idx_raw = idx_p.read_text(encoding="utf-8")
    i0 = idx_raw.index(idx_marker) + len(idx_marker)
    i1 = idx_raw.index(";</script>", i0)
    idx_payload = json.loads(idx_raw[i0:i1])
    summaries: list[dict[str, Any]] = idx_payload["bundles"]

    auto_pl: dict[str, Any] | None = None
    if auto_punchlist_path is not None:
        auto_pl = json.loads(auto_punchlist_path.read_text(encoding="utf-8"))
        idx_payload["auto_punchlist"] = auto_pl

    auto_bundles = (auto_pl.get("bundles") or {}) if isinstance(auto_pl, dict) else {}
    embedded = idx_payload.get("embedded_bundles") or {}

    for item in summaries:
        slug = str(item["slug"])
        bp = portal_dir / f"{slug}.html"
        b_raw = bp.read_text(encoding="utf-8")
        b0 = b_raw.index(bnd_marker) + len(bnd_marker)
        b1 = b_raw.index(";</script>", b0)
        b_payload = json.loads(b_raw[b0:b1])
        if auto_pl is not None:
            slug_verdicts = auto_bundles.get(slug) or {}
            b_payload["auto_punchlist"] = slug_verdicts
        embedded[slug] = _build_compact_lite_bundle(b_payload)
        b_safe_json = safe_inline_json(b_payload)
        meta = b_payload.get("meta") or {}
        new_b_html = build_bundle_inspector_html(
            slug,
            b_safe_json,
            summaries,
            has_raw_scan=int(meta.get("raw_scan_pages") or 0) > 0,
            all_clean=bool((meta.get("symmetry_audit") or {}).get("all_clean")),
        )
        bp.write_text(new_b_html, encoding="utf-8")

    idx_safe_json = safe_inline_json(idx_payload)
    new_idx_html = build_portal_index_html(idx_safe_json, summaries)
    idx_p.write_text(new_idx_html, encoding="utf-8")
    return verify_portal_output(portal_dir, [str(s["slug"]) for s in summaries])


def main() -> int:
    """CLI entrypoint for building, verifying, and optionally serving the OKF v2.5 Visual Audit Portal."""
    parser = argparse.ArgumentParser(
        description="Build OKF v2.5 Self-Contained Visual Audit Portal."
    )
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_PORTAL_DIR)
    parser.add_argument(
        "--bundles", nargs="*", default=None, help="Optional subset of sample slugs."
    )
    parser.add_argument("--dpi", type=int, default=165)
    parser.add_argument("--force-rerender", action="store_true")
    parser.add_argument(
        "--retemplate-only",
        action="store_true",
        help="Fast re-wrap existing inline JSON payloads in --output-dir with updated HTML/CSS/JS templates.",
    )
    parser.add_argument(
        "--inject-auto-punchlist",
        type=Path,
        default=None,
        help="Optional path to okf_v25_visual_audit_punchlist_v1 JSON to embed via safe_inline_json.",
    )
    parser.add_argument("--verify-portal", action="store_true", default=True)
    parser.add_argument(
        "--serve",
        action="store_true",
        help="Serve the portal over read-only loopback http://127.0.0.1:<port> after building.",
    )
    parser.add_argument(
        "--only-serve",
        action="store_true",
        help="Skip rebuilding and immediately serve --output-dir over http://127.0.0.1:<port>.",
    )
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    if args.retemplate_only or args.inject_auto_punchlist is not None:
        smoke_errors = retemplate_existing_portal(
            args.output_dir,
            auto_punchlist_path=args.inject_auto_punchlist,
        )
        if smoke_errors:
            for err in smoke_errors:
                print(f"[SMOKE-FAIL] {err}", file=sys.stderr)
            return 1
        print(
            f"[SMOKE-PASS] Re-templated 0 errors across existing HTML bundles -> {args.output_dir}"
        )
    elif not args.only_serve:
        result = build_stratified_portal(
            portal_dir=args.output_dir,
            selected_slugs=args.bundles,
            dpi=args.dpi,
            force=args.force_rerender,
            verify=args.verify_portal,
        )
        for b in result["bundles"]:
            print(
                f"[OK] {b['slug']:28s} | {b['html_mb']:5.2f} MB ({b['primary_dpi_info']}) | "
                f"PDF={b['primary_pages']:3d}p (scan={b['raw_scan_pages']:3d}p) | "
                f"clauses={b['clauses_count']:4d} | tbl={b['tables_count']:3d} | figs={b['figures_count']:3d}"
            )
        if result["smoke_errors"]:
            for err in result["smoke_errors"]:
                print(f"[SMOKE-FAIL] {err}", file=sys.stderr)
            return 1
        print(
            f"[SMOKE-PASS] 0 errors across {len(result['bundles'])} self-contained HTML bundles -> {result['portal_dir']}"
        )

    if args.serve or args.only_serve:
        srv = create_portal_http_server(
            args.output_dir, host="127.0.0.1", port=args.port
        )
        bound_host, bound_port = srv.server_address[:2]
        print(
            f"[SERVING] Read-only OKF v2.5 Visual Audit Portal on http://{bound_host}:{bound_port}/index.html",
            flush=True,
        )
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
