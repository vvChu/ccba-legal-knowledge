"""Unit tests for OKF v2.5 Stratified Visual Audit Portal builder."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import threading
from http.client import HTTPConnection
from pathlib import Path
from typing import Any

import pymupdf as fitz
import pytest
import yaml

ROOT_DIR = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT_DIR / ".md" / "tools"


def _load_portal_module() -> Any:
    if str(TOOLS_DIR) not in sys.path:
        sys.path.insert(0, str(TOOLS_DIR))
    spec = importlib.util.spec_from_file_location(
        "render_visual_audit_portal", TOOLS_DIR / "render_visual_audit_portal.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_safe_inline_json_escapes_script_and_line_separators() -> None:
    """Ensure COND-001/COND-004 inline JSON escaping neutralizes `</script>`, U+2028, and U+2029."""
    mod = _load_portal_module()
    raw = {"evil": "</script><script>alert(1)</script>", "sep": "a\u2028b\u2029c"}
    encoded = mod.safe_inline_json(raw)
    assert "</script" not in encoded.lower()
    assert "\u2028" not in encoded
    assert "\u2029" not in encoded
    # Valid JS literal that parses cleanly once JS unescapes \/ -> /
    decoded = json.loads(encoded.replace("<\\/", "</"))
    assert decoded["evil"] == raw["evil"]
    assert decoded["sep"] == raw["sep"]


def test_link_or_copy_asset_falls_back_on_permission_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ensure COND-005 cross-platform hardlink PermissionError falls back cleanly to shutil.copy2."""
    mod = _load_portal_module()
    src = tmp_path / "src.png"
    dst = tmp_path / "nested" / "dst.png"
    src.write_bytes(b"\x89PNG\r\n\x1a\nmock")

    def _fail_link(_s: Any, _d: Any) -> None:
        raise PermissionError("hardlink blocked on volume")

    monkeypatch.setattr(os, "link", _fail_link)
    mod.link_or_copy_asset(src, dst)
    assert dst.is_file()
    assert dst.read_bytes() == src.read_bytes()


def test_multi_file_clause_and_annex_isolation_plus_smoke_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ensure COND-002 slices main `<slug>.md` vs `annexes/*.md` separately and passes Smoke Check."""
    mod = _load_portal_module()
    fake_legal = tmp_path / "legal_docs"
    bundle = fake_legal / "02_qcvn" / "qcvn_test"
    (bundle / "sources").mkdir(parents=True)
    (bundle / "annexes").mkdir(parents=True)
    (bundle / "tables" / "csv").mkdir(parents=True)
    (bundle / "tables" / "json").mkdir(parents=True)
    (bundle / "figures" / "images").mkdir(parents=True)

    # Create 3-page vector PDF
    doc = fitz.open()
    for idx in range(1, 4):
        p = doc.new_page()
        p.insert_text((72, 72), f"Page {idx} content Phu luc A")
    doc.save(str(bundle / "sources" / "qcvn_test.pdf"))
    doc.close()

    (bundle / "metadata.yaml").write_text(
        "pdf_origin: born_digital_vector_pdf\n", encoding="utf-8"
    )
    (bundle / "qcvn_test.md").write_text(
        '# QCVN TEST\n\n<a id="muc-1"></a>\n## 1 Quy dinh chung\nNoi dung chinh $$\n\\begin{aligned}x &= 1\\end{aligned}\n$$\n',
        encoding="utf-8",
    )
    (bundle / "annexes" / "phu_luc_a.md").write_text(
        '<a id="phu-luc-a"></a>\n# PHU LUC A\nDong phu luc A rieng biet ![sk](../figures/images/sk1.png)\n',
        encoding="utf-8",
    )
    # 1x1 PNG asset
    from PIL import Image

    im = Image.new("L", (8, 8), color=200)
    im.save(bundle / "figures" / "images" / "sk1.png", format="PNG")

    (bundle / "clauses.json").write_text(
        json.dumps(
            [
                {
                    "clause_id": "muc-1",
                    "title": "1 Quy dinh chung",
                    "breadcrumb": "QCVN > 1",
                    "source_file": "qcvn_test.md",
                    "line_start": 3,
                    "line_end": 7,
                    "pdf_page_start": 1,
                    "pdf_page_end": 1,
                    "adjacency": {},
                },
                {
                    "clause_id": "phu-luc-a",
                    "title": "PHU LUC A",
                    "breadcrumb": "QCVN > PHU LUC A",
                    "source_file": "annexes/phu_luc_a.md",
                    "line_start": 1,
                    "line_end": 3,
                    "pdf_page_start": 3,
                    "pdf_page_end": 3,
                    "adjacency": {},
                },
            ]
        ),
        encoding="utf-8",
    )
    (bundle / "annexes" / "annexes_catalog.json").write_text(
        json.dumps(
            {
                "annexes": [
                    {
                        "annex_id": "phu_luc_a",
                        "code": "Phụ lục A",
                        "title": "PHU LUC A",
                        "normative_status": "quy_dinh",
                        "rel_path": "annexes/phu_luc_a.md",
                        "pdf_page_start": 3,
                        "pdf_page_end": 3,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    (bundle / "tables" / "csv" / "bang_01.csv").write_text(
        "Cot 1,Cot 2\n[Sơ đồ: figures/images/sk1.png],100\n", encoding="utf-8"
    )
    (bundle / "tables" / "json" / "bang_01.json").write_text(
        json.dumps({"table_id": "bang_01", "unit": "MPa"}), encoding="utf-8"
    )
    (bundle / "tables" / "tables_catalog.json").write_text(
        json.dumps(
            {
                "tables": [
                    {
                        "table_id": "bang_01",
                        "title": "Bang 1",
                        "rows_count": 1,
                        "columns_count": 2,
                        "csv_path": "tables/csv/bang_01.csv",
                        "json_path": "tables/json/bang_01.json",
                        "pdf_page_start": 2,
                        "pdf_page_end": 2,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    (bundle / "figures" / "figures_catalog.yaml").write_text(
        yaml.safe_dump(
            {
                "figures": [
                    {
                        "figure_id": "MEDIA_sk1",
                        "slug": "sk1",
                        "role": "table_cell_sketch",
                        "title": "Sketch 1",
                        "image_relpath": "figures/images/sk1.png",
                        "parent_table_id": "bang_01",
                        "referenced_in": ["annexes/phu_luc_a.md"],
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr(mod, "LEGAL_DOCS_DIR", fake_legal)
    sample = {
        "rel_dir": "02_qcvn/qcvn_test",
        "slug": "qcvn_test",
        "group_short": "G3",
        "group_title": "Group 3",
        "rationale": "Test",
    }
    portal_out = tmp_path / "portal"
    summary = mod.build_single_bundle_portal_page(sample, portal_out, [sample], dpi=72)
    (portal_out / "index.html").write_text("<html></html>", encoding="utf-8")

    assert summary["clauses_count"] == 2
    assert summary["tables_count"] == 1
    assert summary["figures_count"] == 1
    assert mod.verify_portal_output(portal_out, ["qcvn_test"]) == []

    rendered_html = (portal_out / "qcvn_test.html").read_text(encoding="utf-8")
    assert "Dong phu luc A rieng biet" in rendered_html
    assert "__CCBA_IMG_0__" in rendered_html
    assert "data:image/png;base64," in rendered_html
    assert "pages/qcvn_test/" not in rendered_html
    assert "assets/qcvn_test/" not in rendered_html


def test_portal_index_embeds_spa_inspector_and_loopback_server_security(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify index.html SPA click interactivity in IDE Preview and strict 127.0.0.1 server security."""
    mod = _load_portal_module()
    fake_legal = tmp_path / "legal_docs"
    bundle = fake_legal / "02_qcvn" / "qcvn_test"
    (bundle / "sources").mkdir(parents=True)

    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Trang 1 noi dung cong thuc")
    doc.save(str(bundle / "sources" / "qcvn_test.pdf"))
    doc.close()

    (bundle / "metadata.yaml").write_text(
        "pdf_origin: born_digital_vector_pdf\n", encoding="utf-8"
    )
    (bundle / "qcvn_test.md").write_text(
        '# QCVN\n\n<a id="muc-1"></a>\n## 1 Quy dinh\nCong thuc $$x = 1$$\n',
        encoding="utf-8",
    )
    (bundle / "clauses.json").write_text(
        json.dumps(
            [
                {
                    "clause_id": "muc-1",
                    "title": "1 Quy dinh",
                    "breadcrumb": "QCVN > 1",
                    "source_file": "qcvn_test.md",
                    "line_start": 3,
                    "line_end": 5,
                    "pdf_page_start": 1,
                    "pdf_page_end": 1,
                    "adjacency": {},
                }
            ]
        ),
        encoding="utf-8",
    )

    sample = {
        "rel_dir": "02_qcvn/qcvn_test",
        "slug": "qcvn_test",
        "group_short": "G3",
        "group_title": "Group 3",
        "rationale": "Test SPA",
    }
    monkeypatch.setattr(mod, "LEGAL_DOCS_DIR", fake_legal)
    monkeypatch.setattr(mod, "STRATIFIED_SAMPLES", (sample,))

    portal_out = tmp_path / "portal"
    res = mod.build_stratified_portal(portal_dir=portal_out, dpi=72, verify=True)
    assert res["smoke_errors"] == []

    index_html = (portal_out / "index.html").read_text(encoding="utf-8")
    assert 'data-slug="qcvn_test"' in index_html
    assert '<button type="button" class="open-btn" data-slug="qcvn_test">' in index_html
    assert (
        '<button type="button" class="bundle-link" data-slug="qcvn_test">' in index_html
    )
    assert '<a class="open-btn"' not in index_html
    assert '<a class="bundle-link"' not in index_html
    assert "window.CCBA_mountBundleInspector" in index_html
    assert 'id="ideNavModal"' in index_html
    assert 'closedby="any"' in index_html
    assert 'id="importJsonBtn"' in index_html
    assert "innerHTML" not in index_html

    # Must refuse non-loopback 0.0.0.0 binding
    with pytest.raises(ValueError, match="127.0.0.1"):
        mod.create_portal_http_server(portal_out, host="0.0.0.0", port=0)

    (tmp_path / "secret.html").write_text("secret", encoding="utf-8")
    srv = mod.create_portal_http_server(portal_out, host="127.0.0.1", port=0)
    host, port = srv.server_address[:2]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        conn = HTTPConnection(str(host), int(port), timeout=5)
        # Valid IDE srcdoc request (Origin: null) succeeds with strict headers & non-wildcard CORS
        conn.request("GET", "/qcvn_test.html", headers={"Origin": "null"})
        resp = conn.getresponse()
        body = resp.read()
        assert resp.status == 200
        assert b"CCBA_BUNDLE_AUDIT" in body
        assert resp.getheader("X-Content-Type-Options") == "nosniff"
        assert resp.getheader("X-Frame-Options") == "SAMEORIGIN"
        assert resp.getheader("Cache-Control") == "no-store"
        assert resp.getheader("Access-Control-Allow-Origin") == "null"

        # Untrusted external Origin rejected (no wildcard *)
        conn.request("GET", "/index.html", headers={"Origin": "https://evil.example"})
        resp_evil = conn.getresponse()
        resp_evil.read()
        assert resp_evil.status == 403
        assert resp_evil.getheader("Access-Control-Allow-Origin") is None

        # Path traversal & nested non-HTML paths rejected with 403
        for bad_path in ("/../secret.html", "/%2e%2e/secret.html", "/pages/x.png"):
            conn.request("GET", bad_path)
            resp_bad = conn.getresponse()
            resp_bad.read()
            assert resp_bad.status == 403

        # State-changing POST rejected with 405
        conn.request("POST", "/index.html")
        resp_post = conn.getresponse()
        resp_post.read()
        assert resp_post.status == 405
        conn.close()
    finally:
        srv.shutdown()
        srv.server_close()


def test_playwright_ide_preview_full_button_simulation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Simulate strict IDE Preview (sandbox=allow-scripts + aggressive <a> preload blocker) end-to-end."""
    playwright_sync = pytest.importorskip("playwright.sync_api")
    mod = _load_portal_module()

    fake_legal = tmp_path / "legal_docs"
    bundle = fake_legal / "02_qcvn" / "qcvn_test"
    (bundle / "sources").mkdir(parents=True)

    doc = fitz.open()
    page_pdf = doc.new_page()
    page_pdf.insert_text((72, 72), "Trang 1 noi dung kiem dinh")
    doc.save(str(bundle / "sources" / "qcvn_test.pdf"))
    doc.close()

    (bundle / "metadata.yaml").write_text(
        "pdf_origin: born_digital_vector_pdf\n", encoding="utf-8"
    )
    (bundle / "qcvn_test.md").write_text(
        '# QCVN\n\n<a id="muc-1"></a>\n## 1 Quy dinh\nCong thuc $$x = 1$$\n',
        encoding="utf-8",
    )
    (bundle / "clauses.json").write_text(
        json.dumps(
            [
                {
                    "clause_id": "muc-1",
                    "title": "1 Quy dinh",
                    "breadcrumb": "QCVN > 1",
                    "source_file": "qcvn_test.md",
                    "line_start": 3,
                    "line_end": 5,
                    "pdf_page_start": 1,
                    "pdf_page_end": 1,
                    "adjacency": {},
                }
            ]
        ),
        encoding="utf-8",
    )

    sample = {
        "rel_dir": "02_qcvn/qcvn_test",
        "slug": "qcvn_test",
        "group_short": "G3",
        "group_title": "Group 3",
        "rationale": "Playwright E2E",
    }
    monkeypatch.setattr(mod, "LEGAL_DOCS_DIR", fake_legal)
    monkeypatch.setattr(mod, "STRATIFIED_SAMPLES", (sample,))

    portal_out = tmp_path / "portal"
    res = mod.build_stratified_portal(portal_dir=portal_out, dpi=72, verify=True)
    assert res["smoke_errors"] == []

    raw_index = (portal_out / "index.html").read_text(encoding="utf-8")
    # Inject hostile IDE Preview preload that swallows ALL clicks on any <a> element in capture phase
    ide_preload = (
        "<script>"
        'window.addEventListener("click", (e) => {'
        '  const a = e.target && e.target.closest ? e.target.closest("a") : null;'
        "  if (a) { e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation(); }"
        "}, true);"
        "</script>"
    )
    sandboxed_srcdoc = raw_index.replace("<head>", "<head>" + ide_preload, 1)

    with playwright_sync.sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page_errors: list[str] = []
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        page.set_content(
            '<iframe id="ideFrame" sandbox="allow-scripts" style="width:100%;height:900px;border:0"></iframe>'
        )
        page.eval_on_selector(
            "#ideFrame", "(el, html) => { el.srcdoc = html; }", sandboxed_srcdoc
        )
        f = page.frame_locator("#ideFrame")
        f.locator("button.open-btn[data-slug='qcvn_test']").wait_for()

        # 1. Click "Mở đối soát ->" button inside hostile IDE Preview sandbox
        f.locator("button.open-btn[data-slug='qcvn_test']").click()
        assert f.locator("#inspectorView").is_visible()
        assert not f.locator("#portalDashboardView").is_visible()
        assert f.locator("#itemList .item-row").count() == 1
        assert f.locator("#pdfScroll img").count() == 1

        # 2. Grade Pass, then Flag with note, toggle Raw Markdown, Export & Copy inside Inspector
        f.locator("#passBtn").click()
        assert "1 Đạt | 0 Lỗi" in f.locator("#verdictCounter").inner_text()
        f.locator("#defectNote").fill("Loi cong thuc")
        f.locator("#flagBtn").click()
        assert "0 Đạt | 1 Lỗi" in f.locator("#verdictCounter").inner_text()

        f.locator("#toggleRawBtn").click()
        assert f.locator("pre.raw-md").is_visible()
        f.locator("#toggleRawBtn").click()

        f.locator("#exportJsonBtn").click()
        assert f.locator("#exportModal").is_visible()
        assert '"flagged_count": 1' in f.locator("#exportTextarea").input_value()
        f.locator("#copyExportBtn").click()
        assert "Đã copy" in f.locator("#copyExportTip").inner_text()
        f.locator("#closeExportBtn").click()
        assert not f.locator("#exportModal").is_visible()

        # 3. Verify prominent blue Back button styling & click "⬅ Quay lại Trang chính (10 mẫu)"
        assert "Quay lại Trang chính" in f.locator("#navBackLink").inner_text()
        back_bg = f.locator("#navBackLink").evaluate(
            "el => getComputedStyle(el).backgroundColor"
        )
        assert back_bg == "rgb(29, 78, 216)"
        f.locator("#navBackLink").click()
        assert f.locator("#portalDashboardView").is_visible()
        assert not f.locator("#inspectorView").is_visible()
        assert "0 ✅ | 1 🚩" in f.locator("#prog-qcvn_test").inner_text()

        # 4. Click "<slug>.html" bundle-link button -> re-opens inspector with saved verdict
        f.locator("button.bundle-link[data-slug='qcvn_test']").click()
        assert f.locator("#inspectorView").is_visible()
        assert "0 Đạt | 1 Lỗi" in f.locator("#verdictCounter").inner_text()
        f.locator("#navBackLink").click()

        # 5. Test all 4 top toolbar buttons on index.html
        f.locator("#exportAllJson").click()
        assert f.locator("#portalModal").is_visible()
        assert '"flagged_total": 1' in f.locator("#portalTextarea").input_value()
        f.locator("#copyPortalBtn").click()
        assert "Đã copy" in f.locator("#copyPortalTip").inner_text()
        f.locator("#closePortalBtn").click()

        f.locator("#exportAllMd").click()
        assert f.locator("#portalModal").is_visible()
        assert "muc-1" in f.locator("#portalTextarea").input_value()
        f.locator("#closePortalBtn").click()

        import_json = tmp_path / "imported_punchlist.json"
        import_json.write_text(
            json.dumps(
                {
                    "bundle": "qcvn_test",
                    "verdicts": {
                        "clause::muc-1": {"status": "passed"},
                        "clause::muc-2": {"status": "passed"},
                    },
                }
            ),
            encoding="utf-8",
        )
        with page.expect_file_chooser() as fc_info:
            f.locator("#importJsonBtn").click()
        fc_info.value.set_files(str(import_json))
        page.wait_for_timeout(150)
        assert "2 ✅ | 0 🚩" in f.locator("#prog-qcvn_test").inner_text()
        assert "Đã gộp 2 mục" in f.locator("#portalToast").inner_text()

        f.locator("#openBrowserHelpBtn").click()
        assert f.locator("#ideNavModal").is_visible()
        f.locator("#ideCopyPathBtn").click()
        playwright_sync.expect(f.locator("#ideCopyPathTip")).to_contain_text("Đã copy")
        f.locator("#ideCopyUrlBtn").click()
        playwright_sync.expect(f.locator("#ideCopyUrlTip")).to_contain_text("Đã copy")
        f.locator("#ideCloseNavBtn").click()
        assert not f.locator("#ideNavModal").is_visible()

        assert page_errors == []
        browser.close()


def test_non_destructive_ai_punchlist_merge_preserves_human_and_legacy_verdicts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify 1-click AI punchlist injection escapes XSS and never overwrites human/legacy verdicts (c1..c4)."""
    playwright_sync = pytest.importorskip("playwright.sync_api")
    mod = _load_portal_module()

    fake_legal = tmp_path / "legal_docs"
    bundle = fake_legal / "02_qcvn" / "qcvn_merge"
    (bundle / "sources").mkdir(parents=True)

    doc = fitz.open()
    page_pdf = doc.new_page()
    page_pdf.insert_text((72, 72), "Trang 1 Muc 1 Muc 2 Muc 3")
    doc.save(str(bundle / "sources" / "qcvn_merge.pdf"))
    doc.close()

    (bundle / "metadata.yaml").write_text(
        "pdf_origin: born_digital_vector_pdf\n", encoding="utf-8"
    )
    (bundle / "qcvn_merge.md").write_text(
        '# QCVN\n\n<a id="muc-1"></a>\n## 1 Muc 1\nCong thuc $$x_1 = 1$$\n\n'
        '<a id="muc-2"></a>\n## 2 Muc 2\nCong thuc $$x_2 = 2$$\n\n'
        '<a id="muc-3"></a>\n## 3 Muc 3\nCong thuc $$x_3 = 3$$\n',
        encoding="utf-8",
    )
    (bundle / "clauses.json").write_text(
        json.dumps(
            [
                {
                    "clause_id": f"muc-{i}",
                    "title": f"{i} Muc {i}",
                    "breadcrumb": f"QCVN > {i}",
                    "source_file": "qcvn_merge.md",
                    "line_start": 3 + (i - 1) * 4,
                    "line_end": 5 + (i - 1) * 4,
                    "pdf_page_start": 1,
                    "pdf_page_end": 1,
                    "adjacency": {},
                }
                for i in (1, 2, 3)
            ]
        ),
        encoding="utf-8",
    )

    sample = {
        "rel_dir": "02_qcvn/qcvn_merge",
        "slug": "qcvn_merge",
        "group_short": "G3",
        "group_title": "Group 3",
        "rationale": "Merge E2E",
    }
    monkeypatch.setattr(mod, "LEGAL_DOCS_DIR", fake_legal)
    monkeypatch.setattr(mod, "STRATIFIED_SAMPLES", (sample,))

    portal_out = tmp_path / "portal"
    res = mod.build_stratified_portal(portal_dir=portal_out, dpi=72, verify=True)
    assert res["smoke_errors"] == []

    ai_pl_path = tmp_path / "auto_audit_punchlist_v25.json"
    ai_pl_path.write_text(
        json.dumps(
            {
                "schema": "okf_v25_visual_audit_punchlist_v1",
                "bundles": {
                    "qcvn_merge": {
                        "clause::muc-1": {
                            "uid": "clause::muc-1",
                            "item_id": "muc-1",
                            "status": "flagged",
                            "category": "dropped_text",
                            "note": "</script><img src=x onerror=alert(1)> AI flag muc 1",
                            "reviewer": "ai_1to1",
                        },
                        "clause::muc-2": {
                            "uid": "clause::muc-2",
                            "item_id": "muc-2",
                            "status": "flagged",
                            "category": "katex_math",
                            "note": "AI flag muc 2",
                            "reviewer": "ai_1to1",
                        },
                        "clause::muc-3": {
                            "uid": "clause::muc-3",
                            "item_id": "muc-3",
                            "status": "passed",
                            "note": "AI pass muc 3",
                            "reviewer": "ai_1to1",
                        },
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    smoke_errs = mod.retemplate_existing_portal(
        portal_out, auto_punchlist_path=ai_pl_path
    )
    assert smoke_errs == []
    assert (portal_out / "index.html").stat().st_size < mod.MAX_IDE_INDEX_HTML_BYTES

    # Verify calibration secret sentinel detection in verify_portal_output (c3)
    idx_html = (portal_out / "index.html").read_text(encoding="utf-8")
    assert "</script><img" not in idx_html.lower()

    with playwright_sync.sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page_errors: list[str] = []
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        page.set_content(
            '<iframe id="ideFrame" sandbox="allow-scripts" style="width:100%;height:900px;border:0"></iframe>'
        )
        page.eval_on_selector(
            "#ideFrame", "(el, html) => { el.srcdoc = html; }", idx_html
        )
        f = page.frame_locator("#ideFrame")
        f.locator("#applyAllAiBtn").wait_for()
        assert f.locator("#applyAllAiBtn").is_visible()

        # Seed 1 legacy human verdict WITHOUT `reviewer` field (muc-1 = passed)
        # and 1 explicit human verdict (muc-2 = passed) via import + manual click
        legacy_import = tmp_path / "legacy_human.json"
        legacy_import.write_text(
            json.dumps(
                {
                    "bundle": "qcvn_merge",
                    "verdicts": {
                        "clause::muc-1": {
                            "uid": "clause::muc-1",
                            "status": "passed",
                            "note": "Legacy human pass without reviewer field",
                        }
                    },
                }
            ),
            encoding="utf-8",
        )
        with page.expect_file_chooser() as fc_info:
            f.locator("#importJsonBtn").click()
        fc_info.value.set_files(str(legacy_import))
        playwright_sync.expect(f.locator("#prog-qcvn_merge")).to_contain_text(
            "1 ✅ | 0 🚩"
        )

        # Click 1-click AI punchlist merge -> muc-1 MUST stay human passed (preserved=1),
        # muc-2 becomes AI flagged, muc-3 becomes AI passed -> total 2 ✅ | 1 🚩!
        f.locator("#applyAllAiBtn").click()
        playwright_sync.expect(f.locator("#prog-qcvn_merge")).to_contain_text(
            "2 ✅ | 1 🚩"
        )
        playwright_sync.expect(f.locator("#portalToast")).to_contain_text(
            "bảo toàn 1 mục chấm tay"
        )

        # Open bundle inspector and override AI-flagged muc-2 to human passed, then re-click AI merge
        f.locator("button.open-btn[data-slug='qcvn_merge']").click()
        f.locator("#itemList .item-row", has_text="muc-2").click()
        f.locator("#passBtn").click()
        playwright_sync.expect(f.locator("#verdictCounter")).to_contain_text(
            "3 Đạt | 0 Lỗi"
        )

        # Re-applying AI inside inspector MUST preserve both muc-1 (legacy human) and muc-2 (fresh human)
        f.locator("#applyAiAuditBtn").click()
        playwright_sync.expect(f.locator("#verdictCounter")).to_contain_text(
            "3 Đạt | 0 Lỗi"
        )
        playwright_sync.expect(f.locator("#toastMsg")).to_contain_text(
            "bảo toàn 2 mục chấm tay"
        )

        assert page_errors == []
        browser.close()
