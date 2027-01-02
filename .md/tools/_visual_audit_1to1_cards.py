"""Composite Side-by-Side Visual Card Renderer & Blind Calibration Generator (OKF v2.5).

Renders high-resolution (`@165 DPI` PDF + `1.5x` Playwright device scale) 2-column
visual comparison cards pairing:
- Left column: Ground-truth PDF page(s) `[pdf_page_start..pdf_page_end]`
- Right column: Extracted OKF v2.5 HTML slice (2D tables, KaTeX math, footnotes,
  cell sketches, templates, clauses, annexes) styled identically to the Visual Portal.

Also builds the 25-card Blind Calibration & Fault-Injection Pack (`cal_01..cal_25.png`)
with physical secret answer-key isolation in `.md/cache/visual_audit_calibration/`.
"""

from __future__ import annotations

import html
import json
import random
import re
from pathlib import Path
from typing import Any

from _visual_audit_templates import BUNDLE_INSPECTOR_CSS

_IMG_TOKEN_RE = re.compile(r"__CCBA_IMG_\d+__")
_TR_SPLIT_RE = re.compile(r"(<tr\b[^>]*>.*?</tr>)", re.IGNORECASE | re.DOTALL)
_TBODY_RE = re.compile(r"(<tbody\b[^>]*>)(.*?)(</tbody>)", re.IGNORECASE | re.DOTALL)
_CALIBRATION_SEED = 20261231


def select_representative_pages(pages: list[int], max_pages: int = 4) -> list[int]:
    """Select up to `max_pages` ordered pages preserving start, middle, and footnote tail.

    Args:
        pages: Sorted 1-based page numbers mapped to the item.
        max_pages: Maximum pages to stack vertically on a single comparison card.

    Returns:
        Ordered list of 1-based page numbers (`<= max_pages`).
    """
    clean = sorted({int(p) for p in pages if int(p) > 0})
    if len(clean) <= max_pages:
        return clean
    mid = clean[len(clean) // 2]
    picked = [clean[0], mid, clean[-2], clean[-1]]
    dedup: list[int] = []
    for p in picked:
        if p not in dedup:
            dedup.append(p)
    return dedup


def resolve_html_media_tokens(html_fragment: str, img_bank: dict[str, str]) -> str:
    """Inline `__CCBA_IMG_N__` placeholders from `img_bank` data URIs.

    Args:
        html_fragment: Portal HTML snippet containing `__CCBA_IMG_N__` tokens.
        img_bank: Mapping from token string to `data:image/...;base64,...` URI.

    Returns:
        Self-contained HTML string with resolved `data:image/` attributes.
    """
    if not html_fragment:
        return ""
    return _IMG_TOKEN_RE.sub(
        lambda m: img_bank.get(m.group(0), ""),
        html_fragment,
    )


def compact_tall_table_preserve_tail(html_fragment: str, max_rows: int = 26) -> str:
    """Compact ultra-long `<tbody>` rows and multi-page annex prose while preserving head and tail.

    Only activates when a table exceeds `max_rows` body rows (or HTML exceeds 18,000 chars
    without tables) so multi-page items never clip their bottom section or footnotes.

    Args:
        html_fragment: Resolved HTML of the extracted slice.
        max_rows: Maximum `<tbody>` rows before middle-elision kicks in.

    Returns:
        HTML string with bounded height and 100% intact footnotes/ending.
    """

    def _compact_tbody(match: re.Match[str]) -> str:
        open_tag, inner, close_tag = match.group(1), match.group(2), match.group(3)
        rows = _TR_SPLIT_RE.findall(inner)
        if len(rows) <= max_rows:
            return match.group(0)
        head_rows = rows[:10]
        mid_idx = len(rows) // 2
        mid_rows = rows[max(10, mid_idx - 2) : min(len(rows) - 10, mid_idx + 2)]
        tail_rows = rows[-10:]
        omitted = len(rows) - (len(head_rows) + len(mid_rows) + len(tail_rows))
        banner = (
            '<tr><td colspan="20" style="background:#fef3c7;color:#92400e;'
            'font-weight:700;text-align:center;padding:8px;">'
            f"[... Lược hiển thị {omitted} dòng giữa của bảng dài để đối chiếu trọn vẹn "
            "đầu bảng, giữa bảng và toàn bộ cuối bảng + chú thích chân bảng ...]"
            "</td></tr>"
        )
        combined = (
            "".join(head_rows)
            + banner
            + "".join(mid_rows)
            + banner
            + "".join(tail_rows)
        )
        return f"{open_tag}{combined}{close_tag}"

    compacted = _TBODY_RE.sub(_compact_tbody, html_fragment)
    if len(compacted) > 14000:
        # Multi-page annex/clause (pure prose or mixed prose+tables): keep head + tail cleanly
        blocks = re.findall(
            r"<(?:p|h[1-6]|ul|ol|blockquote|pre|div|table)\b[\s\S]*?</(?:p|h[1-6]|ul|ol|blockquote|pre|div|table)>",
            compacted,
            flags=re.IGNORECASE,
        )
        if len(blocks) > 24:
            omitted_b = len(blocks) - 18
            note_div = (
                '<div style="background:#fef3c7;color:#92400e;font-weight:700;'
                'text-align:center;padding:10px;margin:10px 0;border-radius:6px;">'
                f"[... Lược hiển thị {omitted_b} khối nội dung giữa của phụ lục nhiều trang để "
                "đối chiếu trọn vẹn phần mở đầu và phần kết thúc với các trang PDF đại diện ...]"
                "</div>"
            )
            return "".join(blocks[:9]) + note_div + "".join(blocks[-9:])
    return compacted


def build_composite_card_html(
    *,
    card_label: str,
    title: str,
    pages_label: str,
    pdf_page_entries: list[tuple[str, str]],
    extracted_html: str,
    chips: list[str] | None = None,
) -> str:
    """Assemble a 2-column side-by-side HTML document for Playwright PNG capture.

    Args:
        card_label: Neutral identifier displayed in the top bar.
        title: Human-readable slice title.
        pages_label: Formatted page range label (e.g. `Trang 49..51 / 177`).
        pdf_page_entries: List of `(caption, data_uri)` pairs for the left PDF column.
        extracted_html: Resolved HTML fragment for the right extracted-data column.
        chips: Optional non-sensitive metadata chips (table dimensions, code, etc.).

    Returns:
        Complete standalone HTML document ready for `page.set_content(...)`.
    """
    left_cards = []
    for cap, uri in pdf_page_entries:
        if not uri:
            continue
        left_cards.append(
            f'<div class="pdf-box"><div class="pdf-cap">{html.escape(cap)}</div>'
            f'<img src="{uri}" alt="{html.escape(cap)}" /></div>'
        )
    if not left_cards:
        left_cards.append('<div class="pdf-empty">Không có ảnh trang PDF</div>')

    chips_html = "".join(
        f'<span class="meta-chip">{html.escape(c)}</span>' for c in (chips or [])
    )
    meta_block = (
        f'<div class="meta-box"><div class="meta-grid">{chips_html}</div></div>'
        if chips_html
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<style>
{BUNDLE_INSPECTOR_CSS}
body {{
  margin: 0; padding: 0; width: 1740px;
  background: #0f172a; color: #0f172a;
  font-family: "DejaVu Sans", "Liberation Sans", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}}
.card-hdr {{
  background: #1e293b; color: #f8fafc; padding: 12px 20px;
  border-bottom: 2px solid #3b82f6; display: flex; justify-content: space-between;
  align-items: center; gap: 16px;
}}
.card-hdr .id {{ font-size: 14px; font-weight: 800; color: #93c5fd; }}
.card-hdr .ttl {{ font-size: 14px; font-weight: 600; color: #e2e8f0; flex: 1; }}
.card-hdr .pg {{ font-size: 13px; font-weight: 700; background: #1d4ed8; padding: 4px 10px; border-radius: 999px; }}
.grid-2col {{
  display: grid; grid-template-columns: 860px 860px; gap: 12px;
  padding: 10px; align-items: start; background: #0f172a;
}}
.col-left {{
  background: #1e293b; border: 1px solid #475569; border-radius: 8px; padding: 10px;
}}
.col-hdr {{
  font-size: 13px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.04em;
  padding: 6px 10px; margin-bottom: 10px; border-radius: 6px;
}}
.col-hdr.left {{ background: #1e3a8a; color: #dbeafe; }}
.col-hdr.right {{ background: #065f46; color: #d1fae5; }}
.pdf-box {{
  background: #0f172a; border: 1px solid #334155; border-radius: 6px;
  padding: 6px; margin-bottom: 10px;
}}
.pdf-cap {{ color: #93c5fd; font-size: 12px; font-weight: 700; margin-bottom: 6px; text-align: center; }}
.pdf-box img {{ width: 100%; height: auto; display: block; background: #fff; }}
.col-right {{
  background: #ffffff; border: 2px solid #cbd5e1; border-radius: 8px;
  padding: 14px 18px; color: #0f172a;
}}
.col-right .md-body {{ font-size: 16px; line-height: 1.6; font-family: "DejaVu Sans", "Liberation Sans", sans-serif; }}
.col-right .table-wrapper {{ overflow: visible; }}
.col-right table {{ width: 100%; border-collapse: collapse; table-layout: auto; word-break: normal; overflow-wrap: anywhere; font-size: 13px; line-height: 1.48; font-family: "DejaVu Sans", "Liberation Sans", sans-serif; }}
.col-right table.wide-tbl {{ font-size: 11px; }}
.col-right th, .col-right td {{ border: 1px solid #64748b; padding: 4px 6px; vertical-align: top; }}
.col-right tbody tr:nth-child(even) td {{ background: #f1f5f9; }}
.col-right .m-sqrt {{ display: inline-flex; flex-wrap: nowrap; align-items: stretch; vertical-align: middle; margin: 0 1px; white-space: nowrap; }}
.col-right .m-rad-svg {{ width: 0.78em; flex-shrink: 0; align-self: stretch; color: #0f172a; }}
.col-right .m-rad {{ border-top: 2.2px solid #0f172a; padding: 4px 5px 0 3px; display: inline-block; white-space: nowrap; }}
.col-right .m-frac, .col-right .m-rad, .col-right .m-math, .col-right sub, .col-right sup {{ font-family: "Liberation Serif", "DejaVu Serif", Georgia, serif; }}
</style>
</head>
<body>
  <div class="card-hdr">
    <span class="id">{html.escape(card_label)}</span>
    <span class="ttl">{html.escape(title)}</span>
    <span class="pg">{html.escape(pages_label)}</span>
  </div>
  <div class="grid-2col">
    <div class="col-left">
      <div class="col-hdr left">BẢN GỐC PDF ĐỐI CHIẾU ({html.escape(pages_label)})</div>
      {"".join(left_cards)}
    </div>
    <div class="col-right">
      <div class="col-hdr right">DỮ LIỆU TRI THỨC ĐÃ BÓC TÁCH (OKF v2.5)</div>
      {meta_block}
      <div class="md-body">{extracted_html}</div>
    </div>
  </div>
</body>
</html>"""


def render_html_cards_via_playwright(
    card_jobs: list[tuple[str, Path]],
    *,
    max_height_px: int = 9800,
) -> list[Path]:
    """Render `(html_doc, output_png_path)` jobs using one headless Chromium instance.

    Args:
        card_jobs: Sequence of `(standalone_html, target_png_path)` pairs.
        max_height_px: Maximum screenshot height in CSS pixels (stays well under 16384px).

    Returns:
        List of written PNG paths.
    """
    if not card_jobs:
        return []
    from playwright.sync_api import sync_playwright

    written: list[Path] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1740, "height": 1200},
            device_scale_factor=1.35,
        )
        page = context.new_page()
        for html_doc, out_png in card_jobs:
            out_png.parent.mkdir(parents=True, exist_ok=True)
            page.set_viewport_size({"width": 1740, "height": 800})
            page.set_content(html_doc, wait_until="load")
            doc_h = int(page.evaluate("() => Math.ceil(document.body.scrollHeight)"))
            clip_h = max(600, min(doc_h + 24, max_height_px))
            page.set_viewport_size({"width": 1740, "height": clip_h})
            page.screenshot(
                path=str(out_png),
                type="png",
                full_page=False,
            )
            written.append(out_png)
        context.close()
        browser.close()
    return written


def _mutate_drop_footnote(resolved_html: str) -> str | None:
    """Remove footnotes block or trailing CHÚ THÍCH list item to simulate dropped text."""
    fn_re = re.compile(
        r"<p><strong>Chú thích chân bảng.*?</ul>",
        re.IGNORECASE | re.DOTALL,
    )
    if fn_re.search(resolved_html):
        return fn_re.sub("", resolved_html, count=1)
    note_re = re.compile(
        r"<(?:li|p)[^>]*>[^<]*(?:CHÚ THÍCH|GHI CHÚ|Chú thích)[\s\S]*?</(?:li|p)>",
    )
    if note_re.search(resolved_html):
        return note_re.sub("", resolved_html, count=1)
    return None


def _mutate_table_grid(resolved_html: str) -> str | None:
    """Duplicate header cells into data row 1 and drop last cell of row 2 to break 2D grid."""
    th_cells = re.findall(
        r"<th\b[^>]*>(.*?)</th>", resolved_html, flags=re.IGNORECASE | re.DOTALL
    )
    tbody_m = _TBODY_RE.search(resolved_html)
    if len(th_cells) < 2 or not tbody_m:
        return None
    dup_row = "<tr>" + "".join(f"<td>{c}</td>" for c in th_cells) + "</tr>"
    rows = _TR_SPLIT_RE.findall(tbody_m.group(2))
    if not rows:
        return None
    first_row_shifted = re.sub(
        r"<td\b[^>]*>(?:(?!<td\b).)*?</td>\s*</tr>$",
        "<td></td></tr>",
        rows[0],
        count=1,
        flags=re.IGNORECASE | re.DOTALL,
    )
    mutated_body = (
        tbody_m.group(1)
        + dup_row
        + first_row_shifted
        + "".join(rows[1:])
        + tbody_m.group(3)
    )
    return (
        resolved_html[: tbody_m.start()] + mutated_body + resolved_html[tbody_m.end() :]
    )


def _mutate_katex_math(resolved_html: str) -> str | None:
    """Corrupt mathematical symbols, operators, and numbers in formulas/table cells."""
    out = resolved_html
    changed = 0
    for old, new in (
        ("≤", "≥"),
        ("&le;", "&ge;"),
        ("<sub>", "<sup>"),
        ("</sub>", "</sup>"),
        ("+", "−"),
    ):
        if old in out:
            out = out.replace(old, new, 2)
            changed += 1

    def _corrupt_td_numbers(m: re.Match[str]) -> str:
        nonlocal changed
        cell = m.group(0)
        if "<img" in cell.lower():
            return cell

        def _bump(nm: re.Match[str]) -> str:
            nonlocal changed
            changed += 1
            val = int(nm.group(1))
            dec = nm.group(2) or ""
            return f"{val + 73}{dec}"

        return re.sub(r"\b(\d{1,4})([.,]\d+)?\b", _bump, cell, count=2)

    out = re.sub(
        r"<td\b[^>]*>.*?</td>",
        _corrupt_td_numbers,
        out,
        count=4,
        flags=re.IGNORECASE | re.DOTALL,
    )
    return out if changed >= 2 and out != resolved_html else None


def _mutate_missing_sketch(resolved_html: str) -> str | None:
    """Strip inline `<img ...>` diagrams from extracted HTML while PDF still displays them."""
    img_re = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
    if not img_re.search(resolved_html):
        return None
    return img_re.sub("", resolved_html)


def _find_item(bundle: dict[str, Any], tab: str, item_id: str) -> dict[str, Any] | None:
    """Locate a specific item by `id` within `bundle['tabs'][tab]`."""
    for it in (bundle.get("tabs") or {}).get(tab) or []:
        if it.get("id") == item_id:
            return it
    return None


def _build_pdf_entries_for_pages(
    bundle: dict[str, Any], pages: list[int]
) -> tuple[str, list[tuple[str, str]]]:
    """Build `(pages_label, [(caption, data_uri), ...])` from bundle primary PDF bank."""
    total = int((bundle.get("meta") or {}).get("primary_pages") or 0)
    p_bank = bundle.get("pdf_primary") or {}
    rep = select_representative_pages(pages, max_pages=3)
    entries = [
        (f"[PDF GỐC] Trang {p} / {total}", str(p_bank.get(str(p), "")))
        for p in rep
        if p_bank.get(str(p))
    ]
    label = f"Trang {','.join(str(p) for p in rep)} / {total}"
    return label, entries


def generate_blind_calibration_pack(
    bundles_by_slug: dict[str, dict[str, Any]],
    cards_dir: Path,
    blind_manifest_path: Path,
    secret_key_path: Path,
) -> dict[str, Any]:
    """Create the 25-card Blind Calibration Pack (20 seeded visual defects + 5 clean controls).

    Guarantees zero leakage of `expected_status` or `expected_category` into `cards_dir`
    or `blind_manifest_path`; stores the answer key exclusively at `secret_key_path`
    under `.md/cache/visual_audit_calibration/` (`c3`).

    Args:
        bundles_by_slug: Loaded 10-bundle payloads keyed by bundle slug.
        cards_dir: Output directory for blind `cal_01.png .. cal_25.png` images.
        blind_manifest_path: Public manifest path read by the VLM calibration runner.
        secret_key_path: Isolated cache path storing ground-truth labels for scoring.

    Returns:
        Summary dictionary with card count and paths.
    """
    specs: list[tuple[str, str, str, str, str]] = [
        # (slug, tab, item_id, fault_kind, expected_category)
        # 5 Clean controls (human-verified passed tables + clean clauses/tables)
        ("tcvn_5575_2024", "tables", "bang_07", "clean", ""),
        ("tcvn_5575_2024", "tables", "bang_22", "clean", ""),
        ("tcvn_5575_2024", "tables", "bang_g_7", "clean", ""),
        ("qcvn_07_2023_bxd", "tables", "bang_p04_03", "clean", ""),
        ("14_vbhn_bgddt", "tables", "bang_01", "clean", ""),
        # 4 Dropped footnotes / regulatory notes
        ("tcvn_5575_2024", "tables", "bang_32", "drop_footnote", "dropped_text"),
        ("tcvn_5575_2024", "tables", "bang_d_2", "drop_footnote", "dropped_text"),
        ("tcvn_5575_2024", "tables", "bang_f_1", "drop_footnote", "dropped_text"),
        ("qcvn_07_2023_bxd", "tables", "bang_p09_01", "drop_footnote", "dropped_text"),
        # 4 Table 2D grid / duplicate header / shifted cell faults
        ("tcvn_5575_2024", "tables", "bang_23", "table_grid", "table_grid"),
        ("tcvn_5575_2024", "tables", "bang_08", "table_grid", "table_grid"),
        ("tcvn_2737_2023", "tables", "bang_07", "table_grid", "table_grid"),
        ("qcvn_12_2014_bxd", "tables", "bang_01", "table_grid", "table_grid"),
        # 4 KaTeX / numeric / operator corruption faults
        ("tcvn_5575_2024", "tables", "bang_09", "katex_math", "katex_math"),
        ("tcvn_5575_2024", "tables", "bang_g_8", "katex_math", "katex_math"),
        ("tcvn_5575_2024", "tables", "bang_22", "katex_math", "katex_math"),
        ("qcvn_07_2023_bxd", "tables", "bang_p07_04", "katex_math", "katex_math"),
        # 4 Missing diagram / table-cell sketch faults
        ("tcvn_5575_2024", "tables", "bang_07", "missing_sketch", "figure_sketch"),
        ("tcvn_5575_2024", "figures", "hinh_01", "missing_sketch", "figure_sketch"),
        ("tcvn_2737_2023", "figures", "hinh_01", "missing_sketch", "figure_sketch"),
        ("qcvn_07_2023_bxd", "figures", "FIG_1", "missing_sketch", "figure_sketch"),
        # 4 Page mapping mismatch faults (wrong PDF page shown on left)
        (
            "thong_tu_03_2024_tt_bkhdt",
            "templates",
            "mau_01_van_ban_dang_ky_thuc_hien_du_an",
            "page_shift",
            "clause_slice",
        ),
        ("luat_57_2024_qh15", "tables", "bang_01", "page_shift", "clause_slice"),
        ("nghi_dinh_217_2026_nd_cp", "tables", "bang_01", "page_shift", "clause_slice"),
        ("thong_tu_36_2026_tt_bxd", "tables", "bang_01", "page_shift", "clause_slice"),
    ]

    prepared_raw: list[dict[str, Any]] = []
    for slug, tab, item_id, fault_kind, exp_cat in specs:
        bundle = bundles_by_slug[slug]
        item = _find_item(bundle, tab, item_id)
        if item is None:
            # Fallback to first available item in that tab if ID naming differs slightly
            tab_items = (bundle.get("tabs") or {}).get(tab) or []
            if not tab_items:
                raise RuntimeError(
                    f"Calibration spec {slug}:{tab}:{item_id} found empty tab"
                )
            item = tab_items[0]

        resolved = compact_tall_table_preserve_tail(
            resolve_html_media_tokens(
                item.get("html") or "", bundle.get("img_bank") or {}
            )
        )
        pages = list(item.get("primary_pages") or [1])
        total_p = int((bundle.get("meta") or {}).get("primary_pages") or 1)

        if fault_kind == "drop_footnote":
            mut = _mutate_drop_footnote(resolved)
            if not mut:
                # Truncate bottom 35% of HTML content if no explicit footnote tag matched
                cut = max(80, int(len(resolved) * 0.6))
                mut = resolved[:cut]
            resolved = mut
        elif fault_kind == "table_grid":
            mut = _mutate_table_grid(resolved)
            if not mut:
                raise RuntimeError(
                    f"Failed to apply table_grid mutation on {slug}:{item['id']}"
                )
            resolved = mut
        elif fault_kind == "katex_math":
            mut = _mutate_katex_math(resolved)
            if not mut:
                raise RuntimeError(
                    f"Failed to apply katex_math mutation on {slug}:{item['id']}"
                )
            resolved = mut
        elif fault_kind == "missing_sketch":
            mut = _mutate_missing_sketch(resolved)
            if not mut:
                raise RuntimeError(
                    f"Failed to apply missing_sketch mutation on {slug}:{item['id']}"
                )
            resolved = mut
        elif fault_kind == "page_shift":
            shift_p = ((int(pages[0]) + 6) % max(1, total_p)) + 1
            if shift_p in pages and total_p > 2:
                shift_p = ((shift_p + 3) % total_p) + 1
            pages = [shift_p]

        prepared_raw.append(
            {
                "bundle": slug,
                "tab": tab,
                "item_id": str(item["id"]),
                "title": str(item.get("title") or item["id"]),
                "pages": pages,
                "resolved_html": resolved,
                "fault_kind": fault_kind,
                "expected_status": "passed" if fault_kind == "clean" else "flagged",
                "expected_category": exp_cat,
            }
        )

    rng = random.Random(_CALIBRATION_SEED)
    rng.shuffle(prepared_raw)

    card_jobs: list[tuple[str, Path]] = []
    blind_items: list[dict[str, Any]] = []
    secret_answers: dict[str, dict[str, Any]] = {}

    for idx, entry in enumerate(prepared_raw, start=1):
        cid = f"cal_{idx:02d}"
        bundle = bundles_by_slug[entry["bundle"]]
        pages_lbl, pdf_entries = _build_pdf_entries_for_pages(bundle, entry["pages"])
        out_png = cards_dir / f"{cid}.png"
        card_html = build_composite_card_html(
            card_label=f"THẺ KIỂM ĐỊNH #{idx:02d}",
            title=entry["title"],
            pages_label=pages_lbl,
            pdf_page_entries=pdf_entries,
            extracted_html=entry["resolved_html"],
            chips=[f"Ngăn kéo: {entry['tab']}"],
        )
        card_jobs.append((card_html, out_png))
        blind_items.append(
            {
                "card_id": cid,
                "card_png": str(out_png.as_posix()),
                "title": entry["title"],
                "tab": entry["tab"],
                "pages_label": pages_lbl,
            }
        )
        secret_answers[cid] = {
            "card_id": cid,
            "expected_status": entry["expected_status"],
            "expected_category": entry["expected_category"],
            "fault_kind": entry["fault_kind"],
            "origin_bundle": entry["bundle"],
            "origin_item_id": entry["item_id"],
        }

    render_html_cards_via_playwright(card_jobs)
    blind_manifest_path.parent.mkdir(parents=True, exist_ok=True)
    blind_manifest_path.write_text(
        json.dumps(
            {"schema": "okf_v25_blind_calibration_v1", "cards": blind_items},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    secret_key_path.parent.mkdir(parents=True, exist_ok=True)
    secret_key_path.write_text(
        json.dumps(
            {
                "schema": "okf_v25_calibration_secret_v1",
                "seed": _CALIBRATION_SEED,
                "total_cards": len(secret_answers),
                "seeded_faults": sum(
                    1
                    for v in secret_answers.values()
                    if v["expected_status"] == "flagged"
                ),
                "clean_controls": sum(
                    1
                    for v in secret_answers.values()
                    if v["expected_status"] == "passed"
                ),
                "answers": secret_answers,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return {
        "total_cards": len(blind_items),
        "blind_manifest": str(blind_manifest_path),
        "secret_key": str(secret_key_path),
    }
