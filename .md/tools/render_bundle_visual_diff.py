"""Independent Outside-Check Visual Symmetry Auditor & Side-by-Side HTML Diff Viewer.

Generates a standalone HTML inspector at `.md/reports/visual_diff_<slug>.html` showing:
- Independent DOM-to-Markdown symmetry audit (DOCX tables vs GFM pipe tables, broken
  relative links/images across all Markdown files & figure cards, inline Base64 blobs,
  raw DIAGRAM comments, and single-pass lexical KaTeX purity scan).
- Side-by-side split pane: original PDF page PNG renders (left) vs rendered OKF v2.5
  Markdown, 2D tables, KaTeX equations, annexes, templates, and figure cards (right).

Lives under `.md/tools/` to preserve the strict 15/15 script budget in `scripts/` (ADR-0044).
"""

from __future__ import annotations

import argparse
import base64
import csv
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

import pymupdf as fitz
import yaml
from ccba_legal import (
    audit_formula_symbol_consistency,
    can_safely_expand_stacked_table,
    extract_symbol_vocabulary_from_texts,
    iter_raw_math_spans,
    load_bundle_formula_overrides,
    normalize_latex_nfc,
    unfold_two_up_parallel_table,
)
from ccba_legal import (
    scan_docx_table_units_and_dom as _scan_docx_table_units_and_dom,
)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
LEGAL_DOCS_DIR = ROOT_DIR / "legal_docs"
REPORTS_DIR = ROOT_DIR / ".md" / "reports"

_W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_LLM_CHATTER_RE = re.compile(
    r"(?:constructing\s+the\s+latex|final\s+construction|final\s+latex|"
    r"final\s+string\s+is|as\s+requested|delimiters|this\s+image\s+is\s+a\s+diagram|"
    r"text\s+inside\s+the\s+image|there\s+are\s+no\s+equation|"
    r"hình\s+ảnh\s+bạn\s+cung\s+cấp|không\s+chứa\s+công\s+thức|"
    r"không\s+tìm\s+thấy\s+công\s+thức|hình\s+ảnh\s+kỹ\s+thuật|"
    r"hình\s+ảnh\s+minh\s+họa|xin\s+lỗi,\s+hình\s+ảnh|end\s+with)",
    re.IGNORECASE,
)
_BANNED_PLACEHOLDER_RE = re.compile(
    r"\*\(Hình\s+vẽ\s+kỹ\s+thuật\s*[—–-]\s*xem\s+PDF\s+gốc\)\*",
    re.IGNORECASE,
)


def iter_raw_display_math_blocks(content: str) -> list[tuple[int, str]]:
    """Single-pass lexical scanner yielding `(line_no, raw_inner)` for `$$...$$` outside code."""
    blocks: list[tuple[int, str]] = []
    n = len(content)
    i = 0
    line_no = 1
    in_fence: str | None = None

    while i < n:
        ch = content[i]
        # Track fenced code blocks at start of line
        if (i == 0 or content[i - 1] == "\n") and content[i : i + 3] in ("```", "~~~"):
            marker = content[i : i + 3]
            if in_fence is None:
                in_fence = marker
            elif in_fence == marker:
                in_fence = None
            nl = content.find("\n", i)
            if nl == -1:
                break
            line_no += 1
            i = nl + 1
            continue

        if in_fence is not None:
            if ch == "\n":
                line_no += 1
            i += 1
            continue

        # Skip inline code spans outside display math
        if ch == "`":
            tick_end = i
            while tick_end < n and content[tick_end] == "`":
                tick_end += 1
            ticks = content[i:tick_end]
            close_idx = content.find(ticks, tick_end)
            if close_idx != -1 and "\n" not in content[tick_end:close_idx]:
                i = close_idx + len(ticks)
                continue
            i = tick_end
            continue

        # Capture display math $$...$$ raw without stripping inner backticks
        if content[i : i + 2] == "$$":
            start_line = line_no
            close_idx = content.find("$$", i + 2)
            if close_idx == -1:
                blocks.append((start_line, "__UNCLOSED_DISPLAY_MATH__"))
                break
            inner = content[i + 2 : close_idx]
            blocks.append((start_line, inner))
            line_no += inner.count("\n")
            i = close_idx + 2
            continue

        if ch == "\n":
            line_no += 1
        i += 1

    return blocks


def find_bundle_dir(slug: str) -> Path:
    """Locate a bundle directory by slug across legal_docs categories."""
    for cat in ("01_vbpl", "02_qcvn", "03_tcvn", "04_appendices"):
        cand = LEGAL_DOCS_DIR / cat / slug
        if cand.is_dir():
            return cand
    raise FileNotFoundError(f"Bundle '{slug}' not found under legal_docs/")


def _count_docx_tables(docx_path: Path | None) -> int:
    """Count `<w:tbl>` elements in DOCX XML using stdlib zipfile + ElementTree."""
    if not docx_path or not docx_path.is_file():
        return 0
    try:
        with zipfile.ZipFile(docx_path, "r") as zf:
            xml_bytes = zf.read("word/document.xml")
        root = ET.fromstring(xml_bytes)
        body = root.find(f".//{_W_NS}body")
        if body is None:
            return 0
        return sum(1 for ch in body if ch.tag == f"{_W_NS}tbl")
    except (OSError, zipfile.BadZipFile, ET.ParseError):
        return 0


def run_symmetry_audit(bundle_dir: Path) -> dict[str, Any]:
    """Run independent DOM-to-Markdown visual symmetry & hygiene audit on a bundle."""
    md_files = sorted(
        p
        for p in bundle_dir.rglob("*.md")
        if "sources" not in p.relative_to(bundle_dir).parts
    )
    docx_candidates = (
        sorted((bundle_dir / "sources").glob("*.docx"))
        if (bundle_dir / "sources").is_dir()
        else []
    )
    docx_tables_count = _count_docx_tables(
        docx_candidates[0] if docx_candidates else None
    )

    gfm_tables_count = 0
    broken_links: list[str] = []
    broken_images: list[str] = []
    base64_files: list[str] = []
    flattened_stt_files: list[str] = []
    raw_diagram_comments: list[str] = []
    katex_anomalies: list[str] = []
    missing_unit_notes: list[str] = []
    figure_formula_collisions: list[str] = []
    unexpanded_stacked_tables: list[str] = []
    suspect_ocr_formulas: list[str] = []

    # Load figure_rids from committed figures_catalog.yaml & overrides from formulas_override.yaml
    fig_rids: set[str] = set()
    fig_cat_p = bundle_dir / "figures" / "figures_catalog.yaml"
    if fig_cat_p.is_file():
        try:
            fcat = yaml.safe_load(fig_cat_p.read_text(encoding="utf-8")) or {}
            for fe in (fcat.get("figures") or []) if isinstance(fcat, dict) else []:
                if isinstance(fe, dict):
                    fig_rids.update(str(r) for r in (fe.get("source_rids") or []))
        except (OSError, ValueError, yaml.YAMLError):
            fcat = {}

    overrides = load_bundle_formula_overrides(bundle_dir)
    approved_nfc_latex: set[str] = {
        normalize_latex_nfc(ltx) for _k, (_fid, ltx) in overrides.items() if ltx
    }
    md_texts_map = {
        md_p: md_p.read_text(encoding="utf-8", errors="ignore") for md_p in md_files
    }
    doc_vocab = extract_symbol_vocabulary_from_texts(list(md_texts_map.values()))

    link_re = re.compile(r"(?<!!)\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")
    img_re = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")

    for md_p in md_files:
        rel = md_p.relative_to(bundle_dir).as_posix()
        txt = md_texts_map[md_p]
        from scripts.validate_legal_spoke import LegalSpokeValidator

        masked_txt = LegalSpokeValidator._mask_code_spans_preserving_lines(txt)

        # Count GFM table separators
        gfm_tables_count += len(
            re.findall(r"^\|(?:\s*:?-{3,}:?\s*\|)+\s*$", masked_txt, re.MULTILINE)
        )

        # Flattened STT table heuristic
        has_pipe = bool(re.search(r"^\|.+\|$", masked_txt, re.MULTILINE))
        if not has_pipe and re.search(
            r"^__(?:STT|TT|Số TT)__\s*$", masked_txt, re.MULTILINE
        ):
            flattened_stt_files.append(rel)

        # Inline base64 check
        if "data:image/" in masked_txt:
            base64_files.append(rel)

        # Raw diagram comments, banned text placeholders & raw CSV [Sơ đồ: ...] markers in Markdown
        for m_d in re.finditer(r"<!--\s*DIAGRAM:\s*([^\s>]+)\s*-->", masked_txt):
            raw_diagram_comments.append(f"{rel}: {m_d.group(1)}")
        if _BANNED_PLACEHOLDER_RE.search(masked_txt):
            raw_diagram_comments.append(f"{rel}: banned_diagram_placeholder")
        if re.search(r"(?<!!)\[Sơ\s+đồ:\s*[^\]]+\]", masked_txt):
            raw_diagram_comments.append(f"{rel}: raw_csv_diagram_marker_in_md")

        # Ghost figure-layout sub-caption GFM tables adjacent to figures
        m_lns = masked_txt.splitlines()
        lc = 0
        while lc < len(m_lns):
            if (
                m_lns[lc].startswith("|")
                and lc + 1 < len(m_lns)
                and re.match(r"^\|(?:\s*:?-{3,}:?\s*\|)+\s*$", m_lns[lc + 1].strip())
            ):
                ts = lc
                while lc < len(m_lns) and m_lns[lc].startswith("|"):
                    lc += 1
                non_s = [
                    x
                    for x in m_lns[ts:lc]
                    if not re.match(r"^\|(?:\s*:?-{3,}:?\s*\|)+\s*$", x.strip())
                ]
                g_cells = [
                    c.strip()
                    for x in non_s
                    for c in x.strip().strip("|").split("|")
                    if c.strip()
                ]
                prev_ne = [p.strip() for p in m_lns[max(0, ts - 5) : ts] if p.strip()]
                has_b = any(
                    re.match(
                        r"^(?:#{1,4}\s+|\*\*|<a\s+id=\"bang-)?\s*Bảng\s+",
                        p,
                        re.IGNORECASE,
                    )
                    for p in prev_ne[-2:]
                )
                near_f = "\n".join(
                    m_lns[max(0, ts - 8) : ts] + m_lns[lc : min(len(m_lns), lc + 18)]
                )
                if (
                    not has_b
                    and 1 <= len(non_s) <= 3
                    and g_cells
                    and all(
                        len(c) < 180
                        and re.match(
                            r"^(?:\(?[a-zđĐ\u0430-\u044f\u0410-\u042f]\)|"
                            r"[a-zđĐ\u0430-\u044f\u0410-\u042f]\s*[\.\)\-–—]|"
                            r"[0-9]{1,2}\-[0-9]{1,2}|[0-9]{1,2}\))\s*\S",
                            c,
                            re.IGNORECASE,
                        )
                        for c in g_cells
                    )
                    and (
                        'id="hinh-' in near_f
                        or "![Hình" in near_f
                        or "<strong>Hình " in near_f
                    )
                ):
                    figure_formula_collisions.append(
                        f"{rel}:L{ts + 1}: ghost figure-layout sub-caption table"
                    )
            else:
                lc += 1

        # Check figure-legend inversion above <a id="hinh-..."> & RID collision with figure_rids
        for m_inv in re.finditer(
            r"\*\*(?:CHÚ\s+THÍCH|CHÚ\s+DẪN)\s*:?\*\*[ \t]*\n+(?:\|[^\n]+\|\n)+\s*<a\s+id=\"(hinh-[^\"]+)\">",
            masked_txt,
            re.IGNORECASE,
        ):
            figure_formula_collisions.append(
                f"{rel}: inverted legend table above {m_inv.group(1)}"
            )
        for m_inv_p in re.finditer(
            r"(?:^|\n)\*\*CHÚ\s+DẪN\s*:?[^\n]*\*\*"
            r"(?:(?!(?:\n#{1,6}\s+|\n<a\s+id=|\n<p\s+align=\"center\"><strong>|\n[0-9A-ZĐ]+(?:\.[0-9]+)+\s+))[\s\S]){0,1400}?"
            r"\n+<a\s+id=\"(hinh-[^\"]+)\">",
            masked_txt,
        ):
            figure_formula_collisions.append(
                f"{rel}: inverted plain-text CHÚ DẪN above {m_inv_p.group(1)}"
            )
        for m_inv_fh in re.finditer(
            r"(?:^|\n)\*\*CHÚ\s+DẪN\s*:?\*\*[ \t]*\n+"
            r"(?:(?:- |\* |[0-9A-Za-zĐđ]{1,3}[\)\.\s])\s*[^\n]{1,180}\n+){0,12}"
            r"(?:<a\s+id=\"(?:(?:phu-luc-[a-z0-9]+-)?muc-[0-9]+(?:-[0-9]+)?|bang-bang-phu-luc-[a-z0-9\-]+)\">\s*</a>\s*\n+)?"
            r"(?:#{2,3}\s+[0-9]{1,2}(?:\.[0-9]+)?\s+|###\s+Bảng\s+Phụ\s+lục\b)"
            r"(?:(?!<p\s+align=\"center\"><strong>Hình\s+)[\s\S]){0,900}?"
            r"\n+<a\s+id=\"(hinh-[^\"]+)\">",
            masked_txt,
        ):
            figure_formula_collisions.append(
                f"{rel}: fake promoted heading under CHÚ DẪN above {m_inv_fh.group(1)}"
            )
        for m_fc in re.finditer(
            r"<!--\s*formula_id:\s*\"([^\"]*_RID(\d+))\"\s*-->", masked_txt
        ):
            if f"rId{m_fc.group(2)}" in fig_rids:
                figure_formula_collisions.append(
                    f"{rel}: {m_fc.group(1)} collides with figure rId{m_fc.group(2)}"
                )

        # Unresolved offline suspect marker
        for m_unres in re.finditer(
            r"<!--\s*SUSPECT_OCR_UNRESOLVED:\s*([^\s>]+)\s*-->", masked_txt
        ):
            suspect_ocr_formulas.append(f"{rel}: unresolved_offline:{m_unres.group(1)}")

        # Links & Images existence check
        for target in link_re.findall(masked_txt):
            t_clean = target.strip()
            if not t_clean or t_clean.startswith(
                ("http://", "https://", "mailto:", "#")
            ):
                continue
            if (
                t_clean.endswith((".pdf", ".docx"))
                or "/sources/" in t_clean
                or t_clean.startswith(("./sources/", "sources/"))
            ):
                continue
            if not (md_p.parent / t_clean).exists():
                broken_links.append(f"{rel} -> {t_clean}")

        for img_t in img_re.findall(masked_txt):
            it_clean = img_t.strip()
            if it_clean.startswith(("http://", "https://", "data:image/")):
                continue
            if not (md_p.parent / it_clean).exists():
                broken_images.append(f"{rel} -> {it_clean}")

        # Single-pass left-to-right KaTeX purity + symbol consistency audit
        md_lines = txt.splitlines()
        for kind, ln_no, inner in iter_raw_math_spans(txt):
            s_in = inner.strip()
            if inner == "__UNCLOSED__":
                katex_anomalies.append(f"{rel}:L{ln_no}: Unclosed {kind} math")
            elif "`" in inner:
                katex_anomalies.append(
                    f"{rel}:L{ln_no}: Backtick inside {kind} math ({s_in[:45]})"
                )
            elif kind == "inline" and ("\n" in inner or "\r" in inner):
                katex_anomalies.append(
                    f"{rel}:L{ln_no}: Multiline inline math ({s_in[:45]})"
                )
            elif _LLM_CHATTER_RE.search(s_in):
                katex_anomalies.append(
                    f"{rel}:L{ln_no}: LLM chatter inside {kind} math ({s_in[:45]})"
                )
            elif not s_in or re.search(
                r"^(?:\.{2,}|…|\\dots|\\ldots|\\cdots)$|"
                r"\\(?:arcsin|sqrt)\s*[\(\{]\s*(?:\\dots|\.{2,})\s*[\)\}]|"
                r"\\begin\{cases\}\s*(?:\.{2,}|\\dots)\s*\\end\{cases\}|"
                r"10\s*\\cdot\s*K\s*\\cdot\s*\\sqrt\{P\}\s*\\tag\{1\}",
                s_in,
            ):
                katex_anomalies.append(
                    f"{rel}:L{ln_no}: Placeholder or few-shot leak in {kind} math ({s_in[:45]})"
                )
            elif kind == "display" and re.match(r"^\\dots\s+\\qquad\s*\(", s_in):
                katex_anomalies.append(
                    f"{rel}:L{ln_no}: Orphan dots formula ({s_in[:45]})"
                )
            elif kind == "display" and re.search(
                r"(?:\\le|\\ge|=|\+|\\times|\\cdot)\s*$", s_in
            ):
                katex_anomalies.append(
                    f"{rel}:L{ln_no}: Dangling operator ({s_in[:45]})"
                )
            else:
                gloss = ""
                if kind == "inline" and 1 <= ln_no <= len(md_lines):
                    m_gl = re.search(
                        re.escape(f"${inner}$") + r"\s*(là\s+[^\n|;]{4,80})",
                        md_lines[ln_no - 1],
                    )
                    if m_gl:
                        gloss = m_gl.group(1).strip()
                reasons = audit_formula_symbol_consistency(s_in, gloss, doc_vocab)
                if reasons and normalize_latex_nfc(s_in) not in approved_nfc_latex:
                    suspect_ocr_formulas.append(
                        f"{rel}:L{ln_no}: {','.join(reasons)} ({s_in[:45]})"
                    )

    # DOCX-backed table unit symmetry check
    docx_p = docx_candidates[0] if docx_candidates else None
    units_by_stem: dict[str, str] = {}
    if docx_p and docx_p.is_file() and bundle_dir.parent.name in ("02_qcvn", "03_tcvn"):
        try:
            from docx import Document

            units_by_stem, _ = _scan_docx_table_units_and_dom(
                bundle_dir, Document(str(docx_p))
            )
        except (ImportError, OSError, ValueError):
            units_by_stem = {}

    tbl_cat_by_stem: dict[str, dict[str, Any]] = {}
    tbl_cat_p = bundle_dir / "tables" / "tables_catalog.json"
    if tbl_cat_p.is_file():
        try:
            tc_obj = json.loads(tbl_cat_p.read_text(encoding="utf-8"))
            for te in (tc_obj.get("tables") or []) if isinstance(tc_obj, dict) else []:
                if isinstance(te, dict):
                    st = str(te.get("file_stem") or te.get("table_id") or "")
                    if st:
                        tbl_cat_by_stem[st] = te
        except (OSError, ValueError, json.JSONDecodeError):
            tc_obj = {}

    for stem, exp_unit in sorted(units_by_stem.items()):
        cat_unit = str((tbl_cat_by_stem.get(stem) or {}).get("unit") or "").strip()
        if cat_unit != exp_unit:
            missing_unit_notes.append(
                f"{stem}: missing unit '{exp_unit}' in tables_catalog.json"
            )

    def _audit_decoded_table_str(label: str, val: str) -> None:
        if not val:
            return
        if _BANNED_PLACEHOLDER_RE.search(val):
            raw_diagram_comments.append(f"{label}: banned_diagram_placeholder")
        if "<!-- DIAGRAM:" in val:
            raw_diagram_comments.append(f"{label}: raw_diagram_comment")
        for m_sd in re.finditer(r"(?<!!)\[Sơ\s+đồ:\s*([^\]]+)\]", val):
            sd_rel = m_sd.group(1).strip()
            if (
                not re.fullmatch(
                    r"figures/images/[A-Za-z0-9_.\-]+\.(?:png|svg|jpg|jpeg|webp)",
                    sd_rel,
                    re.IGNORECASE,
                )
                or not (bundle_dir / sd_rel).is_file()
            ):
                raw_diagram_comments.append(
                    f"{label}: invalid_diagram_marker({sd_rel})"
                )
        if "SUSPECT_OCR_UNRESOLVED:" in val:
            suspect_ocr_formulas.append(f"{label}: unresolved_offline")
        for kind, ln_no, inner in iter_raw_math_spans(val):
            s_in = inner.strip()
            if inner == "__UNCLOSED__":
                katex_anomalies.append(f"{label}:L{ln_no}: Unclosed {kind} math")
            elif "`" in inner:
                katex_anomalies.append(f"{label}:L{ln_no}: Backtick in math")
            elif kind == "inline" and ("\n" in inner or "\r" in inner):
                katex_anomalies.append(f"{label}:L{ln_no}: Multiline inline math")
            elif _LLM_CHATTER_RE.search(s_in):
                katex_anomalies.append(f"{label}:L{ln_no}: Chatter in math")
            elif not s_in or re.search(
                r"^(?:\.{2,}|…|\\dots|\\ldots|\\cdots)$|"
                r"\\(?:arcsin|sqrt)\s*[\(\{]\s*(?:\\dots|\.{2,})\s*[\)\}]|"
                r"\\begin\{cases\}\s*(?:\.{2,}|\\dots)\s*\\end\{cases\}|"
                r"10\s*\\cdot\s*K\s*\\cdot\s*\\sqrt\{P\}\s*\\tag\{1\}",
                s_in,
            ):
                katex_anomalies.append(
                    f"{label}:L{ln_no}: Placeholder or few-shot leak in math"
                )
            elif kind == "display" and re.match(r"^\\dots\s+\\qquad\s*\(", s_in):
                katex_anomalies.append(f"{label}:L{ln_no}: Orphan dots formula")
            elif kind == "display" and re.search(
                r"(?:\\le|\\ge|=|\+|\\times|\\cdot)\s*$", s_in
            ):
                katex_anomalies.append(f"{label}:L{ln_no}: Dangling operator")

    def _walk_json_str(obj: Any):
        if isinstance(obj, str):
            yield obj
        elif isinstance(obj, list):
            for x in obj:
                yield from _walk_json_str(x)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if k not in (
                    "csv_path",
                    "json_path",
                    "table_id",
                    "file_stem",
                    "archetype",
                ):
                    yield from _walk_json_str(v)

    if tbl_cat_p.is_file():
        try:
            tc_raw = json.loads(tbl_cat_p.read_text(encoding="utf-8"))
            for lf in _walk_json_str(tc_raw):
                _audit_decoded_table_str("tables/tables_catalog.json", lf)
        except (OSError, ValueError, json.JSONDecodeError):
            tc_raw = {}

    json_dir = bundle_dir / "tables" / "json"
    if json_dir.is_dir():
        for jp in sorted(json_dir.glob("*.json")):
            try:
                for lf in _walk_json_str(json.loads(jp.read_text(encoding="utf-8"))):
                    _audit_decoded_table_str(f"tables/json/{jp.name}", lf)
            except (OSError, ValueError, json.JSONDecodeError):
                continue

    csv_dir = bundle_dir / "tables" / "csv"
    csv_files = sorted(csv_dir.glob("*.csv")) if csv_dir.is_dir() else []
    for cp in csv_files:
        with open(cp, encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.reader(fh))
        for r_i, r_vals in enumerate(rows, 1):
            for c_val in r_vals:
                _audit_decoded_table_str(f"tables/csv/{cp.name}:R{r_i}", c_val)
        if bundle_dir.parent.name in ("02_qcvn", "03_tcvn") and len(rows) >= 2:
            ok_2up, _, _ = unfold_two_up_parallel_table(rows[0], rows[1:])
            if ok_2up:
                unexpanded_stacked_tables.append(f"tables/csv/{cp.name} (2-up)")
                continue
            exempt_rows = set(
                (tbl_cat_by_stem.get(cp.stem) or {}).get("keep_soft_br_rows") or ()
            )
            ok_exp, _exp, _keep_dom = can_safely_expand_stacked_table(
                rows[1:],
                is_uncaptioned_glossary=False,
                dom_tr_checks=None,
                exempt_row_indices=exempt_rows,
            )
            if ok_exp:
                unexpanded_stacked_tables.append(f"tables/csv/{cp.name}")

    csv_count = len(csv_files)
    return {
        "bundle": bundle_dir.name,
        "md_files_scanned": len(md_files),
        "docx_tables_total": docx_tables_count,
        "gfm_tables_rendered": gfm_tables_count,
        "csv_tables_count": csv_count,
        "broken_links": broken_links,
        "broken_images": broken_images,
        "base64_files": base64_files,
        "flattened_stt_files": flattened_stt_files,
        "raw_diagram_comments": raw_diagram_comments,
        "katex_anomalies": katex_anomalies,
        "missing_unit_notes": missing_unit_notes,
        "figure_formula_collisions": figure_formula_collisions,
        "unexpanded_stacked_tables": unexpanded_stacked_tables,
        "suspect_ocr_formulas": suspect_ocr_formulas,
        "all_clean": not any(
            [
                broken_links,
                broken_images,
                base64_files,
                flattened_stt_files,
                raw_diagram_comments,
                katex_anomalies,
                missing_unit_notes,
                figure_formula_collisions,
                unexpanded_stacked_tables,
                suspect_ocr_formulas,
            ]
        ),
    }


def _parse_page_range(spec: str | None, total_pages: int, max_pages: int) -> list[int]:
    """Parse `--pages` like `'25-35,42'` into 1-indexed page numbers."""
    if not spec:
        return list(range(1, min(total_pages, max_pages) + 1))
    pages: list[int] = []
    for part in spec.split(","):
        p = part.strip()
        if "-" in p:
            a, b = p.split("-", 1)
            if a.isdigit() and b.isdigit():
                pages.extend(range(max(1, int(a)), min(total_pages, int(b)) + 1))
        elif p.isdigit():
            val = int(p)
            if 1 <= val <= total_pages:
                pages.append(val)
    return sorted(set(pages))[:max_pages]


def _inline_local_images_for_preview(
    md_text: str,
    base_dir: Path,
    *,
    max_width: int = 860,
    img_bank: dict[str, str] | None = None,
) -> str:
    """Resolve local relative Markdown image paths into deduplicated `IMG_BANK` keys or data URIs."""
    import io

    from PIL import Image

    def _encode(img_p: Path) -> str:
        ext = img_p.suffix.lower().lstrip(".")
        if ext == "svg":
            b64 = base64.b64encode(img_p.read_bytes()).decode("ascii")
            return f"data:image/svg+xml;base64,{b64}"
        try:
            with Image.open(img_p) as im:
                if im.width > max_width:
                    ratio = max_width / im.width
                    im = im.resize(
                        (max_width, max(1, int(im.height * ratio))),
                        Image.Resampling.LANCZOS,
                    )
                if im.mode in ("RGBA", "LA", "P"):
                    bg = Image.new("RGB", im.size, (255, 255, 255))
                    im_rgba = im.convert("RGBA")
                    bg.paste(im_rgba, mask=im_rgba.split()[-1])
                    im = bg
                else:
                    im = im.convert("RGB")
                buf = io.BytesIO()
                im.save(buf, format="PNG", optimize=True)
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                return f"data:image/png;base64,{b64}"
        except (ImportError, OSError, ValueError):
            mime = "jpeg" if ext in ("jpg", "jpeg") else ext
            b64 = base64.b64encode(img_p.read_bytes()).decode("ascii")
            return f"data:image/{mime};base64,{b64}"

    def _resolve_bank_key(rel_path: str) -> str | None:
        if rel_path.startswith(("http://", "https://", "data:")):
            return None
        img_p = (base_dir / rel_path).resolve()
        if not img_p.is_file():
            return "__BROKEN__"
        if img_bank is not None:
            bank_id = f"__IMGKEY__{img_p.name}"
            if bank_id not in img_bank:
                img_bank[bank_id] = _encode(img_p)
            return bank_id
        return _encode(img_p)

    def _rep_md(m: re.Match[str]) -> str:
        alt, rel_path = m.group(1), m.group(2).strip()
        resolved = _resolve_bank_key(rel_path)
        if resolved is None:
            return m.group(0)
        if resolved == "__BROKEN__":
            return f"![BROKEN: {alt} ({rel_path})]({rel_path})"
        return f"![{alt}]({resolved})"

    def _rep_html_img(m: re.Match[str]) -> str:
        pre, rel_path, post = m.group(1), m.group(2).strip(), m.group(3)
        resolved = _resolve_bank_key(rel_path)
        if resolved in (None, "__BROKEN__"):
            return m.group(0)
        return f"{pre}{resolved}{post}"

    out = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", _rep_md, md_text)
    return re.sub(
        r"(<img\b[^>]*\bsrc=[\"'])([^\"']+)([\"'][^>]*>)",
        _rep_html_img,
        out,
        flags=re.IGNORECASE,
    )


def _csv_to_md(csv_path: Path) -> str:
    """Convert a CSV table into GFM Markdown for preview."""
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    if not rows:
        return "_(Empty CSV)_"

    def _esc_cell(c: str) -> str:
        s = re.sub(
            r"(\[[^\]]+\])\(([0-9]{0,2})\)",
            lambda m: f"{m.group(1)} ({m.group(2)})" if m.group(2) else m.group(1),
            c,
        )
        return s.replace("|", "\\|").replace("\n", "<br>")

    width = len(rows[0])
    out = [
        "| " + " | ".join(_esc_cell(c) for c in rows[0]) + " |",
        "| " + " | ".join("---" for _ in range(width)) + " |",
    ]
    for r in rows[1:]:
        padded = r + [""] * (width - len(r))
        out.append(
            "| " + " | ".join(_esc_cell(c) for c in padded[:width]) + " |"
        )
    return "\n".join(out)


_OFFLINE_LATEX_CMD_MAP: dict[str, str] = {
    "le": "≤",
    "leq": "≤",
    "ge": "≥",
    "geq": "≥",
    "ne": "≠",
    "neq": "≠",
    "approx": "≈",
    "sim": "∼",
    "simeq": "≃",
    "equiv": "≡",
    "propto": "∝",
    "pm": "±",
    "mp": "∓",
    "times": "×",
    "cdot": "·",
    "div": "÷",
    "sum": "∑",
    "prod": "∏",
    "int": "∫",
    "partial": "∂",
    "nabla": "∇",
    "infty": "∞",
    "perp": "⊥",
    "parallel": "∥",
    "angle": "∠",
    "circ": "°",
    "degree": "°",
    "to": "→",
    "rightarrow": "→",
    "leftarrow": "←",
    "Rightarrow": "⇒",
    "Leftrightarrow": "⇔",
    "forall": "∀",
    "exists": "∃",
    "in": "∈",
    "notin": "∉",
    "subset": "⊂",
    "subseteq": "⊆",
    "cup": "∪",
    "cap": "∩",
    "dots": "…",
    "ldots": "…",
    "cdots": "⋯",
    "alpha": "α",
    "beta": "β",
    "gamma": "γ",
    "delta": "δ",
    "epsilon": "ε",
    "varepsilon": "ε",
    "zeta": "ζ",
    "eta": "η",
    "theta": "θ",
    "vartheta": "ϑ",
    "iota": "ι",
    "kappa": "κ",
    "lambda": "λ",
    "mu": "μ",
    "nu": "ν",
    "xi": "ξ",
    "pi": "π",
    "varpi": "ϖ",
    "rho": "ρ",
    "varrho": "ϱ",
    "sigma": "σ",
    "varsigma": "ς",
    "tau": "τ",
    "upsilon": "υ",
    "varphi": "φ",
    "phi": "φ",
    "chi": "χ",
    "psi": "ψ",
    "omega": "ω",
    "Gamma": "Γ",
    "Delta": "Δ",
    "Theta": "Θ",
    "Lambda": "Λ",
    "Xi": "Ξ",
    "Pi": "Π",
    "Sigma": "Σ",
    "Upsilon": "Υ",
    "Phi": "Φ",
    "Psi": "Ψ",
    "Omega": "Ω",
    "ell": "ℓ",
    "qquad": "  ",
    "quad": " ",
    "arcsin": "arcsin",
    "arccos": "arccos",
    "arctan": "arctan",
    "sinh": "sinh",
    "cosh": "cosh",
    "tanh": "tanh",
    "sin": "sin",
    "cos": "cos",
    "tan": "tan",
    "cot": "cot",
    "min": "min",
    "max": "max",
    "sup": "sup",
    "inf": "inf",
    "lim": "lim",
    "ln": "ln",
    "lg": "lg",
    "log": "log",
    "exp": "exp",
    "vert": "|",
}


def _consume_balanced(
    src: str, pos: int, open_ch: str = "{", close_ch: str = "}"
) -> tuple[str, int]:
    """Consume a balanced `{...}` or `[...]` group starting at `pos` (returns `(inner, next_pos)`)."""
    n = len(src)
    while pos < n and src[pos] == " ":
        pos += 1
    if pos >= n or src[pos] != open_ch:
        return "", pos
    depth = 1
    k = pos + 1
    while k < n and depth > 0:
        if src[k] == "\\" and k + 1 < n:
            k += 2
            continue
        if src[k] == open_ch:
            depth += 1
        elif src[k] == close_ch:
            depth -= 1
            if depth == 0:
                return src[pos + 1 : k], k + 1
        k += 1
    return src[pos + 1 :], n


def _consume_atom(src: str, pos: int) -> tuple[str, int]:
    """Consume one LaTeX script atom (`{...}`, `\\cmd`, or single char) for `_` / `^`."""
    n = len(src)
    while pos < n and src[pos] == " ":
        pos += 1
    if pos >= n:
        return "", pos
    if src[pos] == "{":
        return _consume_balanced(src, pos, "{", "}")
    if src[pos] == "\\":
        k = pos + 1
        while k < n and src[k].isalpha():
            k += 1
        if k == pos + 1 and k < n:
            k += 1
        return src[pos:k], k
    return src[pos], pos + 1


_MAX_LATEX_AST_DEPTH = 24


def _render_latex_ast(src: str, depth: int = 0) -> str:
    """Recursive balanced-brace zero-CDN HTML math renderer with bounded depth ceiling."""
    if depth >= _MAX_LATEX_AST_DEPTH:
        return f'<span class="m-txt">{html.escape(src)}</span>'
    out: list[str] = []
    n = len(src)
    i = 0
    while i < n:
        ch = src[i]
        if src.startswith("{,}", i):
            out.append(",")
            i += 3
            continue
        if ch == "\\":
            if i + 1 >= n:
                i += 1
                continue
            nxt = src[i + 1]
            if nxt == "\\":
                out.append("<br>")
                i += 2
                continue
            if nxt in (",", ";", " ", ":"):
                out.append(" ")
                i += 2
                continue
            if nxt == "!":
                i += 2
                continue
            if nxt in ("{", "}", "%", "$", "&", "_", "#"):
                out.append(html.escape(nxt))
                i += 2
                continue
            k = i + 1
            while k < n and src[k].isalpha():
                k += 1
            cmd = src[i + 1 : k]
            i = k
            if cmd in ("left", "right", "bigl", "bigr", "Bigl", "Bigr", "big", "Big"):
                while i < n and src[i] == " ":
                    i += 1
                if i < n:
                    if src[i] == ".":
                        i += 1
                    elif src[i : i + 2] in (r"\{", r"\}", r"\|"):
                        out.append(
                            "{"
                            if src[i + 1] == "{"
                            else ("}" if src[i + 1] == "}" else "‖")
                        )
                        i += 2
                    elif src[i : i + 5] == r"\vert":
                        out.append("|")
                        i += 5
                    elif src[i] in "()[]|":
                        out.append(html.escape(src[i]))
                        i += 1
                continue
            if cmd in ("begin", "end"):
                env_name, i = _consume_balanced(src, i)
                if cmd == "begin" and env_name.rstrip("*") == "array":
                    _, i = _consume_balanced(src, i)
                if cmd == "begin" and env_name.rstrip("*") == "cases":
                    end_tok = f"\\end{{{env_name}}}"
                    end_pos = src.find(end_tok, i)
                    if end_pos != -1:
                        inner_cases = src[i:end_pos]
                        out.append(
                            f'<span class="m-cases"><span class="m-brace">{{</span>'
                            f'<span class="m-cbody">{_render_latex_ast(inner_cases, depth + 1)}</span></span>'
                        )
                        i = end_pos + len(end_tok)
                continue
            if cmd in ("frac", "dfrac", "tfrac"):
                num_s, i = _consume_balanced(src, i)
                den_s, i = _consume_balanced(src, i)
                out.append(
                    f'<span class="m-frac"><span class="m-num">{_render_latex_ast(num_s, depth + 1)}</span>'
                    f'<span class="m-den">{_render_latex_ast(den_s, depth + 1)}</span></span>'
                )
                continue
            if cmd == "sqrt":
                deg_s = ""
                while i < n and src[i] == " ":
                    i += 1
                if i < n and src[i] == "[":
                    deg_s, i = _consume_balanced(src, i, "[", "]")
                rad_s, i = _consume_balanced(src, i)
                deg_html = (
                    f"<sup>{_render_latex_ast(deg_s, depth + 1)}</sup>" if deg_s else ""
                )
                out.append(
                    f'<span class="m-sqrt">{deg_html}'
                    '<svg class="m-rad-svg" viewBox="0 0 14 28" preserveAspectRatio="none" aria-hidden="true">'
                    '<path d="M1 17 L4.5 15 L8 26 L13 1.2 L14 1.2" fill="none" stroke="currentColor" '
                    'stroke-width="2.2" vector-effect="non-scaling-stroke"/></svg>'
                    f'<span class="m-rad">{_render_latex_ast(rad_s, depth + 1)}</span></span>'
                )
                continue
            if cmd in ("bar", "overline"):
                arg_s, i = _consume_balanced(src, i)
                out.append(
                    f'<span class="m-bar">{_render_latex_ast(arg_s, depth + 1)}</span>'
                )
                continue
            if cmd in ("hat", "widehat"):
                arg_s, i = _consume_balanced(src, i)
                out.append(f"{_render_latex_ast(arg_s, depth + 1)}&#770;")
                continue
            if cmd in ("tilde", "widetilde"):
                arg_s, i = _consume_balanced(src, i)
                out.append(f"{_render_latex_ast(arg_s, depth + 1)}&#771;")
                continue
            if cmd == "dot":
                arg_s, i = _consume_balanced(src, i)
                out.append(f"{_render_latex_ast(arg_s, depth + 1)}&#775;")
                continue
            if cmd == "ddot":
                arg_s, i = _consume_balanced(src, i)
                out.append(f"{_render_latex_ast(arg_s, depth + 1)}&#776;")
                continue
            if cmd in ("text", "mathrm", "textrm", "operatorname"):
                arg_s, i = _consume_balanced(src, i)
                out.append(f'<span class="m-txt">{html.escape(arg_s)}</span>')
                continue
            if cmd in ("mathbf", "boldsymbol", "bm"):
                arg_s, i = _consume_balanced(src, i)
                out.append(f"<strong>{_render_latex_ast(arg_s, depth + 1)}</strong>")
                continue
            if cmd == "mathcal":
                arg_s, i = _consume_balanced(src, i)
                out.append(f"<em>{_render_latex_ast(arg_s, depth + 1)}</em>")
                continue
            if cmd == "tag":
                arg_s, i = _consume_balanced(src, i)
                out.append(
                    f'  <span class="m-txt">({_render_latex_ast(arg_s, depth + 1)})</span>'
                )
                continue
            if cmd in _OFFLINE_LATEX_CMD_MAP:
                out.append(_OFFLINE_LATEX_CMD_MAP[cmd])
                continue
            out.append(html.escape(cmd))
            continue
        if ch in ("_", "^"):
            atom_s, i = _consume_atom(src, i + 1)
            tag_name = "sub" if ch == "_" else "sup"
            out.append(
                f"<{tag_name}>{_render_latex_ast(atom_s, depth + 1)}</{tag_name}>"
            )
            continue
        if ch == "{":
            grp_s, i = _consume_balanced(src, i)
            out.append(_render_latex_ast(grp_s, depth + 1))
            continue
        if ch == "&":
            out.append(" ")
            i += 1
            continue
        if ch == "\n":
            out.append(" ")
            i += 1
            continue
        out.append(html.escape(ch))
        i += 1
    return "".join(out)


def _format_offline_math_html(latex: str) -> str:
    """Zero-CDN recursive balanced-brace LaTeX-to-HTML math renderer."""
    return _render_latex_ast(latex.strip())


def _upgrade_emdash_thead_colspan(html_str: str) -> str:
    """Upgrade single-row Em-dash `Parent — Child` table headers into grouped 2-row colspan theads."""
    tbl_re = re.compile(r"<table>\s*<thead>\s*<tr>([\s\S]*?)</tr>\s*</thead>", re.IGNORECASE)
    th_re = re.compile(r"<th([^>]*)>([\s\S]*?)</th>", re.IGNORECASE)

    def _split_emdash(cell_html: str) -> tuple[str, str] | None:
        if " — " not in cell_html:
            return None
        left, right = cell_html.split(" — ", 1)
        if left.strip() and right.strip():
            return left.strip(), right.strip()
        return None

    def _rewrite_table(m: re.Match[str]) -> str:
        cells = [(attrs, inner.strip()) for attrs, inner in th_re.findall(m.group(1))]
        if not cells:
            return m.group(0)
        tbl_tag = '<table class="wide-tbl">' if len(cells) >= 12 else "<table>"
        parsed = [_split_emdash(inner) for _, inner in cells]
        has_group = False
        i = 0
        while i < len(parsed):
            if parsed[i] is not None:
                j = i + 1
                while j < len(parsed) and parsed[j] is not None and parsed[j][0] == parsed[i][0]:
                    j += 1
                if j - i >= 2:
                    has_group = True
                    break
                i = j
            else:
                i += 1
        if not has_group:
            return tbl_tag + m.group(0)[len("<table>") :]

        row1: list[str] = []
        row2: list[str] = []
        i = 0
        while i < len(cells):
            attrs, inner = cells[i]
            p = parsed[i]
            if p is not None:
                j = i + 1
                while j < len(parsed) and parsed[j] is not None and parsed[j][0] == p[0]:
                    j += 1
                if j - i >= 2:
                    row1.append(f'<th colspan="{j - i}" style="text-align:center">{p[0]}</th>')
                    for k in range(i, j):
                        sub = parsed[k][1] if parsed[k] is not None else cells[k][1]
                        row2.append(f'<th{cells[k][0]}>{sub}</th>')
                    i = j
                    continue
            row1.append(f'<th rowspan="2"{attrs}>{inner}</th>')
            i += 1
        return (
            f"{tbl_tag}\n<thead>\n<tr>{''.join(row1)}</tr>\n"
            f"<tr>{''.join(row2)}</tr>\n</thead>"
        )

    return tbl_re.sub(_rewrite_table, html_str)


def _render_md_to_html_offline(md_text: str) -> str:
    """Render GFM Markdown (tables, headings, images, lists) to HTML offline via markdown-it-py.

    Protects `$$...$$` display math and `$...$` inline math so underscores (`f_{yd}`) are never
    mangled into `<em>` tags, renders clean offline HTML math fallback, and supports live KaTeX upgrade.
    """
    from markdown_it import MarkdownIt

    body = re.sub(r"\A---\n[\s\S]*?\n---\n?", "", md_text)
    placeholders: dict[str, str] = {}

    def _stash_display(m: re.Match[str]) -> str:
        raw_ltx = m.group(1).strip()
        key = f"MATHDISPLAYPLACEHOLDER{len(placeholders)}END"
        placeholders[key] = (
            f'<div class="math-display" data-latex="{html.escape(raw_ltx, quote=True)}">'
            f"{_format_offline_math_html(raw_ltx)}</div>"
        )
        return f"\n\n{key}\n\n"

    def _stash_inline(m: re.Match[str]) -> str:
        raw_ltx = m.group(1)
        key = f"MATHINLINEPLACEHOLDER{len(placeholders)}END"
        placeholders[key] = (
            f'<span class="math-inline" data-latex="{html.escape(raw_ltx, quote=True)}">'
            f"{_format_offline_math_html(raw_ltx)}</span>"
        )
        return key

    protected = re.sub(r"\$\$([\s\S]+?)\$\$", _stash_display, body)
    protected = re.sub(r"(?<!\\)\$([^$\n]+?)(?<!\\)\$", _stash_inline, protected)

    protected = re.sub(
        r"<\s*/?\s*(?:script|iframe|object|embed|meta|link|style)\b[^>]*>",
        "",
        protected,
        flags=re.IGNORECASE,
    )
    protected = re.sub(
        r"\bon[a-z]{2,20}\s*=", "data-blocked=", protected, flags=re.IGNORECASE
    )
    md_engine = MarkdownIt("commonmark", {"html": True, "breaks": False}).enable(
        ["table", "strikethrough"]
    )
    rendered = md_engine.render(protected)

    for key, snippet in placeholders.items():
        rendered = rendered.replace(f"<p>{key}</p>", snippet).replace(key, snippet)
    rendered = _upgrade_emdash_thead_colspan(rendered)
    return rendered


def _norm_match_str(text: str) -> str:
    """Normalize Vietnamese/Latin text for robust PDF-to-Markdown page anchoring."""
    return " ".join(re.sub(r"[^\w\sÀ-ỹĐđ.]", " ", text.lower()).split())


def _is_toc_pdf_page(raw_page_text: str, page_idx: int = 0) -> bool:
    """Detect front-matter Table of Contents pages without falsely flagging fill-in forms or STT tables."""
    # TOC only lives in front matter (pages 1..10); never flag rear appendix/form pages
    if page_idx >= 10:
        return False
    lines = [ln.strip() for ln in raw_page_text.splitlines() if ln.strip()]
    if not lines:
        return False
    if "mục lục" in " ".join(lines[:4]).lower():
        return True
    # Dot leaders ending with a page number (never matches form fill-in blanks "Họ tên: ........")
    dot_toc = sum(
        1 for ln in lines if re.search(r"(?:\.{4,}|(?:\.\s){3,})\s*\d{1,3}\s*$", ln)
    )
    if dot_toc >= 4:
        return True
    # Front-matter list of >= 4 different "Phụ lục X ..." lines (e.g. TCVN 5575 p.3)
    anx_lines = sum(
        1
        for ln in lines
        if re.match(r"^phụ\s+lục\s+[ivxlcdm0-9a-z]+\b", ln, re.IGNORECASE)
    )
    if anx_lines >= 4:
        return True
    # Front-matter list of >= 6 numbered TOC clauses (e.g. TCVN 5575 p.2)
    sec_lines = sum(
        1
        for ln in lines
        if re.match(r"^(?:\d+(?:\.\d+)+|\d+\s+[A-ZÀ-ỸĐ])\s+\S", ln) and len(ln) <= 110
    )
    return sec_lines >= 6


def _find_matching_pdf_pages(
    group: str,
    name: str,
    raw_md: str,
    pdf_raw_texts: list[str],
    pdf_norm_texts: list[str],
    toc_flags: list[bool],
    *,
    max_span: int = 5,
) -> list[int]:
    """Deterministically map an extracted OKF document to its exact 1-indexed PDF page(s)."""
    total = len(pdf_norm_texts)
    if total == 0:
        return []

    if group == "Primary Body":
        return list(range(1, min(total, 4) + 1))

    body_no_fm = re.sub(r"\A---\n[\s\S]*?\n---\n?", "", raw_md)
    h1_m = re.search(r"^#{1,3}\s+(.+)$", body_no_fm, re.MULTILINE)
    h1_raw = h1_m.group(1).strip() if h1_m else ""

    # Ordered heading patterns: strict standalone-line heading FIRST, then looser fallback
    heading_patterns: list[re.Pattern[str]] = []
    prefer_last_hit = False

    if group.startswith("Templates"):
        m_form = re.search(
            r"mẫu\s+số\s+0*([0-9]+[a-z]?)", h1_raw, re.IGNORECASE
        ) or re.search(r"mau_0*([0-9]+[a-z]?)", name, re.IGNORECASE)
        if m_form:
            num = m_form.group(1)
            # Standalone form heading line ("Mẫu số 03") — never matches inline "theo Mẫu số 03"
            heading_patterns.append(
                re.compile(
                    rf"^\s*mẫu\s+số\s+0*{re.escape(num)}\s*$",
                    re.IGNORECASE | re.MULTILINE,
                )
            )
            heading_patterns.append(
                re.compile(
                    rf"^\s*mẫu\s+số\s+0*{re.escape(num)}\b[^\n]{{0,20}}$",
                    re.IGNORECASE | re.MULTILINE,
                )
            )
            prefer_last_hit = True  # Skip the leading directory table of Mẫu số 01..13

    elif group.startswith("Annexes"):
        m_anx = re.search(
            r"phụ\s+lục\s+([ivxlcdm]+|[a-z0-9]+)\b", h1_raw, re.IGNORECASE
        )
        if m_anx:
            code = m_anx.group(1)
            heading_patterns.append(
                re.compile(
                    rf"^\s*phụ\s+lục\s+{re.escape(code)}\s*(?:\([^)]*\))?\s*$",
                    re.IGNORECASE | re.MULTILINE,
                )
            )
            heading_patterns.append(
                re.compile(
                    rf"^\s*phụ\s+lục\s+{re.escape(code)}\b(?![^\n]*\d{{2,3}}\s*$)",
                    re.IGNORECASE | re.MULTILINE,
                )
            )

    elif group.startswith("Tables"):
        m_tbl = re.match(r"bang_([a-z0-9]+(?:_[a-z0-9]+)?)\.csv$", name, re.IGNORECASE)
        if m_tbl:
            tok = m_tbl.group(1)
            if tok.startswith("pl_"):
                pl_code = tok[3:]
                heading_patterns.append(
                    re.compile(
                        rf"^\s*phụ\s+lục\s+{re.escape(pl_code)}\s*$",
                        re.IGNORECASE | re.MULTILINE,
                    )
                )
            else:
                parts = [p.lstrip("0") or "0" for p in tok.split("_")]
                dotted = r"\.".join(re.escape(p) for p in parts)
                heading_patterns.append(
                    re.compile(
                        rf"^\s*bảng\s+0*{dotted}\b", re.IGNORECASE | re.MULTILINE
                    )
                )

    elif group.startswith("Figure"):
        m_fig = re.search(
            r"hình\s+0*([a-z0-9]+(?:\.[a-z0-9]+)?)", raw_md, re.IGNORECASE
        )
        if m_fig:
            fig_code = re.escape(m_fig.group(1))
            heading_patterns.append(
                re.compile(
                    rf"^\s*hình\s+0*{fig_code}\s*[-–—]", re.IGNORECASE | re.MULTILINE
                )
            )
            heading_patterns.append(
                re.compile(rf"^\s*hình\s+0*{fig_code}\b", re.IGNORECASE | re.MULTILINE)
            )

    phrase_needles: list[str] = []
    if h1_raw:
        title_tail = re.sub(
            r"^(?:phụ\s+lục\s+\S+|mẫu\s+số\s+\S+)\s*[-–—:]*\s*",
            "",
            h1_raw,
            flags=re.IGNORECASE,
        )
        t_words = _norm_match_str(title_tail).split()
        if len(t_words) >= 4:
            phrase_needles.append(" ".join(t_words[:5]))

    best_pages: list[int] = []
    for pat in heading_patterns:
        hits = [
            i + 1
            for i, ptxt in enumerate(pdf_raw_texts)
            if not toc_flags[i] and pat.search(ptxt)
        ]
        # For templates, ignore pages that list >= 4 different "Mẫu số" lines (directory table)
        if group.startswith("Templates") and len(hits) > 1:
            non_dir = [
                p
                for p in hits
                if len(
                    re.findall(
                        r"^\s*mẫu\s+số\s+\d+",
                        pdf_raw_texts[p - 1],
                        re.IGNORECASE | re.MULTILINE,
                    )
                )
                < 4
            ]
            if non_dir:
                hits = non_dir
        if len(hits) > 1 and phrase_needles:
            refined = [
                p
                for p in hits
                if any(nd in pdf_norm_texts[p - 1] for nd in phrase_needles)
            ]
            if refined:
                hits = refined
        if hits:
            best_pages = [hits[-1]] if (prefer_last_hit and len(hits) > 1) else hits
            break

    if not best_pages and phrase_needles:
        for nd in phrase_needles:
            hits = [
                i + 1
                for i, ntxt in enumerate(pdf_norm_texts)
                if not toc_flags[i] and nd in ntxt
            ]
            if hits:
                best_pages = hits
                break

    if not best_pages:
        return []

    start_p = best_pages[0]
    if group.startswith(("Tables", "Figure")):
        return sorted(set(best_pages[:2]))

    # Compute EXACT full end page up to the next section boundary (zero arbitrary truncation!)
    end_p = min(total, start_p + max_span - 1)
    boundary_re = (
        re.compile(
            r"^\s*(?:mẫu\s+số\s+\d+|phụ\s+lục\s+(?:[ivxlcdm]+|[a-z0-9]+))\s*$",
            re.IGNORECASE | re.MULTILINE,
        )
        if group.startswith("Templates")
        else re.compile(
            r"^\s*(?:phụ\s+lục\s+(?:[ivxlcdm]+|[a-z0-9]+)\s*(?:\([^)]*\))?|thư\s+mục\s+tài\s+liệu\s+tham\s+khảo)\s*$",
            re.IGNORECASE | re.MULTILINE,
        )
    )
    for pno in range(start_p + 1, end_p + 1):
        m_b = boundary_re.search(pdf_raw_texts[pno - 1])
        if m_b:
            # If the next annex/form starts MID-PAGE (>= 80 non-whitespace chars before it), include this shared page!
            before_chars = len(
                re.sub(r"\s+", "", pdf_raw_texts[pno - 1][: m_b.start()])
            )
            end_p = pno if before_chars >= 80 else (pno - 1)
            break
    return list(range(start_p, max(start_p, end_p) + 1))


def render_side_by_side_html(
    bundle_dir: Path,
    output_html: Path,
    *,
    pages_spec: str | None = None,
    max_pages: int = 120,
    dpi: int = 96,
) -> dict[str, Any]:
    """Generate standalone side-by-side HTML Visual Diff Inspector with 100% full 1:1 Doc-to-PDF ranges."""
    audit = run_symmetry_audit(bundle_dir)

    # 1. Inspect original PDF text across all pages for 1:1 document-to-page anchoring
    pdf_candidates = [
        bundle_dir / "sources" / f"{bundle_dir.name}.pdf",
        *(
            sorted(
                p
                for p in (bundle_dir / "sources").glob("*.pdf")
                if not p.name.endswith("_raw_scan.pdf")
            )
            if (bundle_dir / "sources").is_dir()
            else []
        ),
    ]
    pdf_path = next((p for p in pdf_candidates if p.is_file()), None)
    pdf_raw_texts: list[str] = []
    pdf_norm_texts: list[str] = []
    toc_flags: list[bool] = []
    total_pdf_pages = 0
    if pdf_path:
        with fitz.open(str(pdf_path)) as pdf_doc:
            total_pdf_pages = len(pdf_doc)
            for p_idx, page in enumerate(pdf_doc):
                ptxt = page.get_text("text") or ""
                pdf_raw_texts.append(ptxt)
                pdf_norm_texts.append(_norm_match_str(ptxt))
                toc_flags.append(_is_toc_pdf_page(ptxt, p_idx))

    # 2. Collect extracted OKF v2.5 documents & auto-map each to its COMPLETE [start..end] PDF page range
    docs_data: list[dict[str, Any]] = []
    img_bank: dict[str, str] = {}
    needed_pages: set[int] = set()

    def _add_doc(
        group: str,
        name: str,
        raw_md: str,
        img_base: Path | None,
        *,
        required: bool = True,
    ) -> None:
        matched = _find_matching_pdf_pages(
            group, name, raw_md, pdf_raw_texts, pdf_norm_texts, toc_flags, max_span=30
        )
        # Never truncate a document's PDF page range! Either include its FULL range or skip optional extras
        projected = needed_pages | set(matched)
        if not required and len(projected) > max_pages:
            return
        html_md = (
            _inline_local_images_for_preview(raw_md, img_base, img_bank=img_bank)
            if img_base
            else raw_md
        )
        docs_data.append(
            {
                "group": group,
                "name": name,
                "pages": matched,
                "html": _render_md_to_html_offline(html_md),
                "md": raw_md,
            }
        )
        needed_pages.update(matched)

    if (bundle_dir / "annexes").is_dir():
        for af in sorted((bundle_dir / "annexes").glob("*.md")):
            _add_doc(
                "Annexes (annexes/)",
                af.name,
                af.read_text(encoding="utf-8"),
                af.parent,
                required=True,
            )
    if (bundle_dir / "templates").is_dir():
        for tf in sorted((bundle_dir / "templates").rglob("*.md")):
            rel = tf.relative_to(bundle_dir / "templates").as_posix()
            _add_doc(
                "Templates (templates/)",
                rel,
                tf.read_text(encoding="utf-8"),
                tf.parent,
                required=True,
            )
    if (bundle_dir / "tables" / "csv").is_dir():
        for cf in sorted((bundle_dir / "tables" / "csv").glob("*.csv"))[:25]:
            raw_md = f"### `{cf.name}`\n\n" + _csv_to_md(cf)
            _add_doc(
                "Tables 2D (tables/csv/)",
                cf.name,
                raw_md,
                None,
                required=(total_pdf_pages <= 60),
            )
    if (bundle_dir / "figures" / "cards").is_dir():
        for card in sorted((bundle_dir / "figures" / "cards").glob("*.md"))[:20]:
            _add_doc(
                "Figure Cards (figures/cards/)",
                card.name,
                card.read_text(encoding="utf-8"),
                card.parent,
                required=(total_pdf_pages <= 60),
            )
    main_md = bundle_dir / f"{bundle_dir.name}.md"
    if main_md.is_file():
        raw_main = main_md.read_text(encoding="utf-8")
        # For Primary Body preview, keep first 25 KB (covers ~pages 1-5) so right pane matches left PDF pages 1-5!
        cap_bytes = 25000 if total_pdf_pages > 60 else 120000
        preview_main = raw_main[:cap_bytes] + (
            "\n\n*(... phần đầu thân văn bản khớp với trang PDF bên trái ...)*"
            if len(raw_main) > cap_bytes
            else ""
        )
        _add_doc(
            "Primary Body", main_md.name, preview_main, main_md.parent, required=False
        )

    # Include any explicitly requested `--pages`
    if pages_spec and total_pdf_pages:
        for pno in _parse_page_range(pages_spec, total_pdf_pages, max_pages):
            needed_pages.add(pno)
    if not needed_pages and total_pdf_pages:
        needed_pages.update(range(1, min(total_pdf_pages, 12) + 1))

    # 3. Render all needed PDF pages via Adaptive Lossless Indexed-PNG Budget Ladder (< 18.5 MB total HTML!)
    meta_p = bundle_dir / "metadata.yaml"
    pdf_origin_label = "unknown"
    if meta_p.is_file():
        try:
            pdf_origin_label = str(
                (yaml.safe_load(meta_p.read_text(encoding="utf-8")) or {}).get(
                    "pdf_origin"
                )
                or "unknown"
            )
        except (OSError, ValueError, yaml.YAMLError):
            pdf_origin_label = "unknown"
    audit["pdf_origin"] = pdf_origin_label

    safe_json_docs_est = len(json.dumps(docs_data, ensure_ascii=False))
    safe_json_imgs_est = len(json.dumps(img_bank, ensure_ascii=False))
    pdf_budget_bytes = max(
        4_500_000, 18_300_000 - safe_json_docs_est - safe_json_imgs_est
    )

    pdf_pages_data: list[dict[str, Any]] = []
    chosen_dpi = 180
    chosen_colors = 16
    if pdf_path and needed_pages:
        import io as _io

        from PIL import Image as _Image

        sorted_pnos = sorted(needed_pages)
        ladder = [(180, 16), (180, 8), (180, 4), (156, 4), (136, 4), (112, 4)]

        def _render_quantized_png_b64(page_obj: Any, r_dpi: int, n_colors: int) -> str:
            pix = page_obj.get_pixmap(dpi=r_dpi, colorspace=fitz.csGRAY, alpha=False)
            im = _Image.frombytes("L", (pix.width, pix.height), pix.samples)
            q = im.quantize(
                colors=n_colors,
                method=_Image.Quantize.FASTOCTREE,
                dither=_Image.Dither.NONE,
            )
            buf = _io.BytesIO()
            q.save(buf, format="PNG", optimize=True)
            return base64.b64encode(buf.getvalue()).decode("ascii")

        with fitz.open(str(pdf_path)) as pdf_doc:
            valid_pnos = [p for p in sorted_pnos if 1 <= p <= len(pdf_doc)]
            if valid_pnos:
                step = max(1, len(valid_pnos) // 12)
                sample_pnos = valid_pnos[::step]
                for cand_dpi, cand_colors in ladder:
                    chosen_dpi, chosen_colors = cand_dpi, cand_colors
                    sample_b = sum(
                        len(
                            _render_quantized_png_b64(
                                pdf_doc[p - 1], cand_dpi, cand_colors
                            )
                        )
                        for p in sample_pnos
                    )
                    proj_bytes = (sample_b / len(sample_pnos)) * len(valid_pnos)
                    if proj_bytes <= pdf_budget_bytes * 0.96:
                        break

                for r_idx, (cand_dpi, cand_colors) in enumerate(ladder):
                    if (cand_dpi, cand_colors) != (
                        chosen_dpi,
                        chosen_colors,
                    ) and r_idx < ladder.index((chosen_dpi, chosen_colors)):
                        continue
                    chosen_dpi, chosen_colors = cand_dpi, cand_colors
                    trial_pages: list[dict[str, Any]] = []
                    acc_bytes = 0
                    exceeded = False
                    for pno in valid_pnos:
                        b64 = _render_quantized_png_b64(
                            pdf_doc[pno - 1], cand_dpi, cand_colors
                        )
                        if acc_bytes + len(b64) + 64 > pdf_budget_bytes:
                            if r_idx < len(ladder) - 1:
                                exceeded = True
                            else:
                                audit["pdf_pages_budget_capped"] = True
                            break
                        acc_bytes += len(b64) + 64
                        trial_pages.append(
                            {
                                "page": pno,
                                "total": len(pdf_doc),
                                "mime": "image/png",
                                "b64": b64,
                            }
                        )
                    if not exceeded:
                        pdf_pages_data = trial_pages
                        break

    embedded_set = {p["page"] for p in pdf_pages_data}
    for d in docs_data:
        d["pages"] = [p for p in d["pages"] if p in embedded_set]

    safe_json_docs = json.dumps(docs_data, ensure_ascii=False).replace("</", "<\\/")
    safe_json_pages = json.dumps(pdf_pages_data, ensure_ascii=False).replace(
        "</", "<\\/"
    )
    safe_json_imgs = json.dumps(img_bank, ensure_ascii=False).replace("</", "<\\/")
    safe_audit_json = json.dumps(audit, ensure_ascii=False, indent=2)

    badge_cls = "ok" if audit["all_clean"] else "fail"
    badge_txt = "100% CLEAN" if audit["all_clean"] else "ANOMALIES DETECTED"

    html_doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline';" />
<title>OKF v2.5 Visual Diff Inspector — {html.escape(bundle_dir.name)}</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #e2e8f0; }}
  header {{ padding: 12px 20px; background: #1e293b; border-bottom: 1px solid #334155; display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between; }}
  .badge {{ padding: 4px 10px; border-radius: 999px; font-weight: 700; font-size: 12px; }}
  .badge.ok {{ background: #14532d; color: #86efac; }}
  .badge.fail {{ background: #7f1d1d; color: #fca5a5; }}
  .kpis {{ display: flex; flex-wrap: wrap; gap: 8px; font-size: 12px; }}
  .kpi {{ background: #0f172a; padding: 4px 10px; border-radius: 6px; border: 1px solid #334155; }}
  .toolbar {{ padding: 10px 20px; background: #1e293b; border-bottom: 1px solid #334155; display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }}
  select, button {{ background: #0f172a; color: #e2e8f0; border: 1px solid #475569; padding: 6px 10px; border-radius: 6px; cursor: pointer; }}
  button.active {{ background: #2563eb; border-color: #60a5fa; color: #ffffff; }}
  .split {{ display: grid; grid-template-columns: 1fr 1fr; height: calc(100vh - 115px); }}
  .pane {{ overflow-y: auto; padding: 16px; border-right: 1px solid #334155; }}
  .pane.right {{ background: #ffffff; color: #0f172a; line-height: 1.5; font-size: 14px; }}
  .pdf-page {{ margin-bottom: 18px; text-align: center; }}
  .pdf-page img {{ max-width: 100%; border: 1px solid #475569; box-shadow: 0 4px 14px rgba(0,0,0,0.4); }}
  .pdf-label {{ font-size: 12px; color: #94a3b8; margin-bottom: 6px; }}
  .md-body h1, .md-body h2, .md-body h3 {{ color: #0f172a; margin-top: 14px; margin-bottom: 8px; }}
  .md-body h1 {{ font-size: 18px; border-bottom: 2px solid #e2e8f0; padding-bottom: 6px; }}
  .md-body table {{ border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 12.5px; color: #0f172a; }}
  .md-body th, .md-body td {{ border: 1px solid #94a3b8; padding: 6px 8px; vertical-align: top; text-align: left; }}
  .md-body th {{ background: #e2e8f0; font-weight: 700; color: #0f172a; }}
  .md-body tr:nth-child(even) td {{ background: #f8fafc; }}
  .md-body img {{ max-width: 100%; height: auto; border: 1px solid #cbd5e1; border-radius: 4px; }}
  .md-body td img {{ max-height: 96px; width: auto; display: block; margin: 2px auto; border: none; background: #ffffff; }}
  .md-body blockquote {{ border-left: 4px solid #3b82f6; margin: 8px 0; padding: 6px 12px; background: #eff6ff; color: #1e293b; }}
  .md-body pre.raw-md {{ white-space: pre-wrap; background: #f8fafc; color: #0f172a; border: 1px solid #cbd5e1; padding: 12px; border-radius: 6px; font-size: 12.5px; }}
  .math-display {{ margin: 10px 0; padding: 8px 12px; background: #f8fafc; border-left: 3px solid #6366f1; border-radius: 4px; text-align: center; font-family: "Cambria Math", "Times New Roman", serif; color: #1e1b4b; overflow-x: auto; font-size: 15px; }}
  .math-inline {{ background: #f1f5f9; color: #1e1b4b; padding: 1px 4px; border-radius: 3px; font-family: "Cambria Math", "Times New Roman", serif; }}
  .m-frac {{ display: inline-flex; flex-direction: column; vertical-align: middle; text-align: center; margin: 0 2px; font-size: 0.92em; }}
  .m-num {{ border-bottom: 1px solid #1e1b4b; padding: 0 3px; }}
  .m-den {{ padding: 0 3px; }}
  .m-sqrt {{ display: inline-flex; align-items: stretch; vertical-align: middle; margin: 0 1px; }}
  .m-rad-svg {{ width: 0.72em; flex-shrink: 0; align-self: stretch; color: #0f172a; }}
  .m-rad {{ border-top: 1.8px solid #0f172a; padding: 2px 3px 0 2px; display: inline-block; }}
  .m-cases {{ display: inline-flex; align-items: center; vertical-align: middle; gap: 4px; text-align: left; }}
  .m-brace {{ font-size: 2.1em; font-weight: 300; line-height: 1; }}
  .m-cbody {{ display: inline-block; text-align: left; }}
  .m-txt {{ font-family: system-ui, sans-serif; font-style: normal; }}
  .m-bar {{ text-decoration: overline; }}
  .sync-pill {{ background: #1e3a8a; color: #bfdbfe; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }}
  details.audit {{ background: #0f172a; padding: 8px 20px; border-bottom: 1px solid #334155; font-size: 12px; }}
  details.audit pre {{ white-space: pre-wrap; margin: 6px 0; color: #cbd5e1; }}
</style>
</head>
<body>
<header>
  <div><strong>OKF v2.5 Visual Diff Inspector:</strong> <code>{html.escape(bundle_dir.name)}</code> <span class="badge {badge_cls}">{badge_txt}</span> <span class="sync-pill" title="Hạng nguồn gốc PDF theo ADR-0046">PDF Origin: {html.escape(pdf_origin_label)} ({chosen_dpi} DPI PNG-{chosen_colors}g)</span></div>
  <div class="kpis">
    <span class="kpi">DOCX Tables: <b>{audit["docx_tables_total"]}</b></span>
    <span class="kpi">GFM Tables: <b>{audit["gfm_tables_rendered"]}</b></span>
    <span class="kpi">CSV Tables: <b>{audit["csv_tables_count"]}</b></span>
    <span class="kpi">Broken Links: <b>{len(audit["broken_links"])}</b></span>
    <span class="kpi">Broken Imgs: <b>{len(audit["broken_images"])}</b></span>
    <span class="kpi">Base64: <b>{len(audit["base64_files"])}</b></span>
    <span class="kpi">KaTeX Issues: <b>{len(audit["katex_anomalies"])}</b></span>
    <span class="kpi">Suspect OCR: <b>{len(audit["suspect_ocr_formulas"])}</b></span>
    <span class="kpi">Missing Units: <b>{len(audit["missing_unit_notes"])}</b></span>
    <span class="kpi">Stacked Tbls: <b>{len(audit["unexpanded_stacked_tables"])}</b></span>
    <span class="kpi">Fig Collisions: <b>{len(audit["figure_formula_collisions"])}</b></span>
    <span class="kpi">Raw Diagrams: <b>{len(audit["raw_diagram_comments"])}</b></span>
  </div>
</header>
<details class="audit">
  <summary>Xem chi tiết Báo cáo Kiểm toán Đối xứng DOM (JSON)</summary>
  <pre>{html.escape(safe_audit_json)}</pre>
</details>
<div class="toolbar">
  <label>Tài liệu bóc tách (Cột phải):</label>
  <select id="docSelect"></select>
  <button id="toggleRawBtn" type="button">Xem Raw Markdown</button>
  <span id="syncBadge" class="sync-pill">Đang khớp PDF...</span>
  <button id="toggleSyncBtn" type="button" class="active">Chỉ hiện trang PDF khớp</button>
  <label style="margin-left:auto">Nhảy trang PDF:</label>
  <select id="pageSelect"></select>
</div>
<div class="split">
  <div class="pane left" id="pdfPane"></div>
  <div class="pane right"><div class="md-body" id="mdPane"></div></div>
</div>
<script>
const DOCS = {safe_json_docs};
const PAGES = {safe_json_pages};
const IMG_BANK = {safe_json_imgs};
const PAGES_BY_NUM = Object.fromEntries(PAGES.map(p => [p.page, p]));

const pdfPane = document.getElementById("pdfPane");
const pageSelect = document.getElementById("pageSelect");
const docSelect = document.getElementById("docSelect");
const mdPane = document.getElementById("mdPane");
const toggleRawBtn = document.getElementById("toggleRawBtn");
const toggleSyncBtn = document.getElementById("toggleSyncBtn");
const syncBadge = document.getElementById("syncBadge");

let showRaw = false;
let filterMatchedOnly = true;

function formatPageSpan(pages) {{
  if (!pages || !pages.length) return "chưa ánh xạ";
  if (pages.length === 1) return "tr. " + pages[0];
  return "tr. " + pages[0] + "–" + pages[pages.length - 1];
}}

function renderPdfPages(pageNums) {{
  const list = (pageNums && pageNums.length) ? pageNums : PAGES.map(p => p.page);
  pdfPane.innerHTML = "";
  pageSelect.innerHTML = "";
  list.forEach(pno => {{
    const p = PAGES_BY_NUM[pno];
    if (!p) return;
    const opt = document.createElement("option");
    opt.value = "pdf-p-" + p.page;
    opt.textContent = "Trang " + p.page + " / " + p.total;
    pageSelect.appendChild(opt);

    const div = document.createElement("div");
    div.className = "pdf-page";
    div.id = "pdf-p-" + p.page;
    div.innerHTML = `<div class="pdf-label">Bản gốc PDF (${{p.origin || "{html.escape(pdf_origin_label)}"}}, {chosen_dpi} DPI Lossless PNG) — Trang ${{p.page}} / ${{p.total}}</div><img src="data:${{p.mime || 'image/png'}};base64,${{p.b64}}" />`;
    pdfPane.appendChild(div);
  }});
  pdfPane.scrollTop = 0;
}}

pageSelect.addEventListener("change", () => {{
  const el = document.getElementById(pageSelect.value);
  if (el) pdfPane.scrollTo({{ top: Math.max(0, el.offsetTop - pdfPane.offsetTop - 8), behavior: "smooth" }});
}});

DOCS.forEach((d, idx) => {{
  const opt = document.createElement("option");
  opt.value = String(idx);
  const pgTag = d.pages && d.pages.length ? ` [PDF ${{formatPageSpan(d.pages)}}]` : "";
  opt.textContent = `[${{d.group}}] ${{d.name}}${{pgTag}}`;
  docSelect.appendChild(opt);
}});

function renderDoc(idx) {{
  const item = DOCS[idx];
  if (!item) return;
  const matched = item.pages || [];
  if (matched.length) {{
    syncBadge.textContent = "Khớp 1:1 PDF: " + formatPageSpan(matched);
    renderPdfPages(filterMatchedOnly ? matched : null);
    if (!filterMatchedOnly) {{
      const firstEl = document.getElementById("pdf-p-" + matched[0]);
      if (firstEl) {{
        pageSelect.value = "pdf-p-" + matched[0];
        pdfPane.scrollTo({{ top: Math.max(0, firstEl.offsetTop - pdfPane.offsetTop - 8), behavior: "auto" }});
      }}
    }}
  }} else {{
    syncBadge.textContent = "Chưa có trang PDF khớp";
    renderPdfPages(null);
  }}

  if (showRaw) {{
    mdPane.innerHTML = '<pre class="raw-md">' + item.md.replace(/&/g, "&amp;").replace(/</g, "&lt;") + "</pre>";
    return;
  }}
  mdPane.innerHTML = item.html;
  mdPane.querySelectorAll("img[src^='__IMGKEY__']").forEach(img => {{
    const k = img.getAttribute("src");
    if (IMG_BANK[k]) img.setAttribute("src", IMG_BANK[k]);
  }});
  mdPane.parentElement.scrollTop = 0;
}}

toggleRawBtn.addEventListener("click", () => {{
  showRaw = !showRaw;
  toggleRawBtn.classList.toggle("active", showRaw);
  toggleRawBtn.textContent = showRaw ? "Xem Bảng Render HTML" : "Xem Raw Markdown";
  renderDoc(Number(docSelect.value));
}});
toggleSyncBtn.addEventListener("click", () => {{
  filterMatchedOnly = !filterMatchedOnly;
  toggleSyncBtn.classList.toggle("active", filterMatchedOnly);
  toggleSyncBtn.textContent = filterMatchedOnly ? "Chỉ hiện trang PDF khớp" : "Hiện tất cả trang PDF";
  renderDoc(Number(docSelect.value));
}});
docSelect.addEventListener("change", () => renderDoc(Number(docSelect.value)));
window.addEventListener("load", () => {{ if (DOCS.length > 0 && !showRaw) renderDoc(Number(docSelect.value || 0)); }});
if (DOCS.length > 0) renderDoc(0);
</script>
</body>
</html>
"""
    output_html.parent.mkdir(parents=True, exist_ok=True)
    output_html.write_text(html_doc, encoding="utf-8")
    return audit


def main() -> int:
    parser = argparse.ArgumentParser(
        description="OKF v2.5 Visual Symmetry Auditor & Side-by-Side HTML Diff Viewer"
    )
    parser.add_argument(
        "--bundle",
        "-b",
        required=True,
        help="Target bundle slug (e.g. nghi_dinh_212_2026_nd_cp)",
    )
    parser.add_argument(
        "--pages", default=None, help="Optional 1-indexed PDF page spec (e.g. 25-35,42)"
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=220,
        help="Max PDF pages to embed (default: 220)",
    )
    parser.add_argument(
        "--output", "-o", type=Path, default=None, help="Output HTML path"
    )
    parser.add_argument(
        "--audit-only",
        action="store_true",
        help="Print JSON symmetry audit without rendering HTML",
    )
    args = parser.parse_args()

    bundle_dir = find_bundle_dir(args.bundle)
    if args.audit_only:
        audit = run_symmetry_audit(bundle_dir)
        print(json.dumps(audit, ensure_ascii=False, indent=2))
        return 0 if audit["all_clean"] else 1

    out_path = args.output or (REPORTS_DIR / f"visual_diff_{bundle_dir.name}.html")
    audit = render_side_by_side_html(
        bundle_dir, out_path, pages_spec=args.pages, max_pages=args.max_pages
    )
    print(f"[VISUAL-DIFF] Bundle: {bundle_dir.name} | Clean: {audit['all_clean']}")
    print(
        f"[VISUAL-DIFF] DOCX tables={audit['docx_tables_total']}, GFM={audit['gfm_tables_rendered']}, CSV={audit['csv_tables_count']}"
    )
    print(
        f"[VISUAL-DIFF] BrokenLinks={len(audit['broken_links'])}, BrokenImgs={len(audit['broken_images'])}, "
        f"Base64={len(audit['base64_files'])}, FlattenedSTT={len(audit['flattened_stt_files'])}, "
        f"RawDiagrams={len(audit['raw_diagram_comments'])}, KaTeXIssues={len(audit['katex_anomalies'])}, "
        f"MissingUnits={len(audit['missing_unit_notes'])}, FigCollisions={len(audit['figure_formula_collisions'])}, "
        f"StackedTbls={len(audit['unexpanded_stacked_tables'])}, SuspectOCR={len(audit['suspect_ocr_formulas'])}"
    )
    print(f"[VISUAL-DIFF] HTML Report: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
