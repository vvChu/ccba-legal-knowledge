"""CSP-locked 100% self-contained HTML/CSS/JS templates for OKF v2.5 Visual Audit Portal.

Works identically inside Antigravity/VS Code built-in HTML `Preview` (`srcdoc` /
`vscode-webview://`), standalone Chromium/Firefox `file://`, and `http://127.0.0.1:8765`
by:
1. Resolving all PDF pages and deduplicated figure assets from inline `data:image/...`
   banks (`0` external image requests, `0` `innerHTML`, `0` `eval`, `0` `alert/confirm/prompt`).
2. Mounting an embedded Single-Page Application (SPA) Bundle Inspector right inside
   `index.html` so clicking any `<slug>.html` or `Mở đối soát →` in Antigravity IDE's
   sandboxed `Preview` tab opens immediately in 0ms (with automatic background full-bundle
   upgrade over `http://127.0.0.1:8765` when reachable, plus offline `FileReader` and
   `Ctrl+P` path copy helpers).
"""

from __future__ import annotations

import html
from typing import Any

# Security note: 'unsafe-inline' in style-src/script-src is required so each single-file
# HTML artifact works offline over file:// and inside Antigravity/VS Code srcdoc Preview
# without external asset dependencies or server-side nonce injection.
CSP_CONTENT = (
    "default-src 'none'; img-src data: 'self' file:; "
    "style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
    "connect-src 'self' http://127.0.0.1:8765 http://localhost:8765; "
    "object-src 'none'; base-uri 'none'; form-action 'none';"
)

SHARED_MODAL_AND_A11Y_CSS = """
  [hidden] { display: none !important; }
  .sr-only {
    position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
    overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0;
  }
  .copy-wrap { position: relative; display: inline-flex; align-items: center; gap: 6px; }
  .copy-tip {
    font-size: 11.5px; font-weight: 700; color: #86efac; opacity: 0;
    transition: opacity 0.15s ease; pointer-events: none; white-space: nowrap;
  }
  .copy-tip.visible { opacity: 1; }
  .copy-tip.failed { color: #fca5a5; opacity: 1; }
  @media (prefers-reduced-motion: reduce) {
    .copy-tip { transition: none; }
  }
  dialog:modal { overscroll-behavior: contain; }
  dialog::backdrop {
    overflow: hidden; overscroll-behavior: contain;
    background: rgba(2, 6, 23, 0.75); backdrop-filter: blur(2px);
  }
  dialog.export-modal, dialog.ide-nav-modal {
    width: min(760px, 92vw); max-block-size: calc(100vh - 80px); overflow-y: auto;
    margin: 40px auto auto; background: #1e293b; color: #e2e8f0;
    border: 1px solid #60a5fa; border-radius: 10px; padding: 18px;
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.65);
  }
  dialog.export-modal[open], dialog.ide-nav-modal[open] {
    position: fixed; inset-block-start: 40px; inset-inline: 0; margin: 0 auto; z-index: 9999;
  }
  dialog.ide-nav-modal { width: min(640px, 92vw); }
  dialog h1.dlg-title { margin: 0 0 8px 0; font-size: 16.5px; color: #f8fafc; }
  dialog p.dlg-desc { margin: 0 0 14px 0; font-size: 13px; color: #cbd5e1; line-height: 1.5; }
  dialog.export-modal textarea {
    width: 100%; height: 280px; margin: 10px 0;
    font-family: ui-monospace, monospace; font-size: 12px;
    background: #0f172a; color: #e2e8f0;
  }
  .ide-action-stack { display: flex; flex-direction: column; gap: 10px; margin-bottom: 14px; }
  .ide-action-card {
    background: #0f172a; border: 1px solid #334155; border-radius: 8px;
    padding: 10px 12px; display: flex; flex-wrap: wrap; gap: 8px;
    align-items: center; justify-content: space-between;
  }
  .ide-action-card code {
    font-family: ui-monospace, monospace; font-size: 12px; color: #93c5fd;
    word-break: break-all;
  }
  button.ai-btn, .toolbar button.ai-portal-btn {
    background: #065f46; color: #ecfdf5; border: 1px solid #34d399; font-weight: 700;
  }
  button.ai-btn:hover, .toolbar button.ai-portal-btn:hover {
    background: #047857; border-color: #6ee7b7;
  }
  .meta-chip.ai-origin { background: #ecfdf5; border-color: #10b981; color: #065f46; }
  .meta-chip.human-origin { background: #eff6ff; border-color: #3b82f6; color: #1e40af; }
"""

BUNDLE_INSPECTOR_CSS = (
    """
  :root {
    --bg: #0f172a; --surface: #1e293b; --border: #334155;
    --text: #e2e8f0; --muted: #94a3b8; --accent: #3b82f6;
    --accent-bright: #60a5fa; --ok-bg: #14532d; --ok-fg: #86efac;
    --warn-bg: #78350f; --warn-fg: #fde68a; --err-bg: #7f1d1d; --err-fg: #fca5a5;
  }
  * { box-sizing: border-box; }
  .inspector-root {
    background: var(--bg); color: var(--text); height: 100vh;
    display: flex; flex-direction: column; overflow: hidden;
  }
  .inspector-root[hidden] { display: none; }
  .inspector-header {
    padding: 8px 16px; background: var(--surface); border-bottom: 1px solid var(--border);
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
  }
  .brand { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .badge { padding: 3px 9px; border-radius: 999px; font-weight: 700; font-size: 11.5px; }
  .badge.ok { background: var(--ok-bg); color: var(--ok-fg); }
  .badge.warn { background: var(--warn-bg); color: var(--warn-fg); }
  .badge.fail { background: var(--err-bg); color: var(--err-fg); }
  .pill { background: #1e3a8a; color: #bfdbfe; padding: 3px 9px; border-radius: 999px; font-size: 11.5px; font-weight: 600; }
  .pill.lite { background: #78350f; color: #fde68a; }
  .actions { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
  .inspector-root button, .inspector-root select, .inspector-root input[type="search"],
  .inspector-root input[type="text"], dialog button, dialog textarea {
    background: var(--bg); color: var(--text); border: 1px solid #475569;
    padding: 5px 9px; border-radius: 6px; font-size: 12.5px; min-block-size: 28px;
  }
  button { cursor: pointer; }
  button:hover { border-color: var(--accent-bright); }
  .inspector-root button.nav-back {
    background: #1d4ed8; color: #ffffff; border: 1.5px solid #93c5fd;
    font-weight: 700; font-size: 13px; padding: 6px 13px; border-radius: 6px;
    display: inline-flex; align-items: center; gap: 6px;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.45);
  }
  .inspector-root button.nav-back:hover {
    background: #2563eb; border-color: #ffffff;
  }
  .inspector-root button.nav-back:active {
    transform: translateY(1px);
  }
  button.active { background: #2563eb; border-color: var(--accent-bright); color: #fff; font-weight: 600; }
  button.pass-btn.selected { background: #15803d; border-color: #4ade80; color: #fff; }
  button.flag-btn.selected { background: #b91c1c; border-color: #f87171; color: #fff; }
  .tablist { display: flex; overflow-x: auto; background: var(--surface); border-bottom: 1px solid var(--border); padding: 0 12px; gap: 4px; scrollbar-width: thin; }
  .tablist [role="tab"] { position: relative; flex: none; background: transparent; border: none; border-radius: 0; padding: 9px 12px; color: var(--muted); font-size: 13px; cursor: pointer; }
  .tablist [role="tab"][aria-selected="true"] { color: #ffffff; }
  .tablist [role="tab"][aria-selected="true"]::after { content: ""; position: absolute; inset: auto 0 0; border-block-end: 3px solid var(--accent-bright); }
  .workspace { display: grid; grid-template-columns: minmax(340px, 46%) 1fr; flex: 1; min-height: 0; }
  .left-pane { display: flex; flex-direction: column; min-height: 0; border-right: 1px solid var(--border); background: #0b1120; }
  .pdf-toolbar { padding: 7px 12px; background: var(--surface); border-bottom: 1px solid var(--border); display: flex; gap: 8px; align-items: center; flex-wrap: wrap; font-size: 12px; }
  .pdf-scroll { flex: 1; overflow-y: auto; padding: 14px; text-align: center; }
  .pdf-card { margin-bottom: 18px; }
  .pdf-label { font-size: 12px; color: var(--muted); margin-bottom: 6px; font-weight: 600; }
  .pdf-card img { max-width: 100%; height: auto; border: 1px solid #475569; background: #fff; box-shadow: 0 4px 14px rgba(0,0,0,0.45); transform-origin: top center; }
  .right-pane { display: grid; grid-template-columns: 270px 1fr; min-height: 0; background: #f8fafc; color: #0f172a; }
  .item-sidebar { display: flex; flex-direction: column; min-height: 0; background: #0f172a; color: var(--text); border-right: 1px solid var(--border); }
  .sidebar-filter { padding: 8px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 6px; }
  .sidebar-filter input { width: 100%; }
  .item-list { flex: 1; overflow-y: auto; padding: 6px; display: flex; flex-direction: column; gap: 4px; }
  .item-row { text-align: left; width: 100%; padding: 7px 9px; border-radius: 6px; border: 1px solid transparent; background: #1e293b; color: var(--text); display: flex; flex-direction: column; gap: 3px; }
  .item-row.current { border-color: var(--accent-bright); background: #1e3a8a; }
  .item-row-top { display: flex; justify-content: space-between; gap: 6px; font-size: 11.5px; font-weight: 700; color: #93c5fd; }
  .item-row-title { font-size: 12px; color: #f1f5f9; overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }
  .content-col { display: flex; flex-direction: column; min-height: 0; background: #ffffff; }
  .verdict-bar { padding: 8px 14px; background: #f1f5f9; border-bottom: 1px solid #cbd5e1; display: flex; gap: 8px; align-items: center; flex-wrap: wrap; font-size: 12.5px; color: #0f172a; }
  .verdict-bar select, .verdict-bar input[type="text"] { background: #ffffff; color: #0f172a; border-color: #94a3b8; }
  .verdict-bar input[type="text"] { flex: 1; min-width: 170px; }
  .content-scroll { flex: 1; overflow-y: auto; padding: 16px 20px; line-height: 1.55; font-size: 14px; }
  .meta-box { margin-bottom: 14px; padding: 10px 12px; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 12.5px; }
  .meta-grid { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 6px; }
  .meta-chip { background: #e2e8f0; color: #0f172a; padding: 2px 8px; border-radius: 5px; font-weight: 600; font-size: 11.5px; }
  details.payload-drawer { margin-top: 6px; }
  details.payload-drawer summary { cursor: pointer; font-weight: 600; color: #1d4ed8; }
  pre.json-view, pre.raw-md { white-space: pre-wrap; word-break: break-word; background: #0f172a; color: #e2e8f0; padding: 10px 12px; border-radius: 6px; font-size: 12px; max-height: 300px; overflow: auto; }
  pre.raw-md { background: #f8fafc; color: #0f172a; border: 1px solid #cbd5e1; max-height: none; }
  .table-wrapper { overflow: auto; max-inline-size: 100%; max-block-size: 72vh; border: 1px solid #cbd5e1; border-radius: 6px; margin: 10px 0; }
  .md-body table { border-collapse: separate; border-spacing: 0; width: 100%; font-size: 12.5px; color: #0f172a; }
  .md-body thead { position: sticky; inset-block-start: 0; z-index: 2; }
  .md-body th, .md-body td { border-right: 1px solid #cbd5e1; border-bottom: 1px solid #cbd5e1; padding: 6px 8px; vertical-align: top; text-align: left; }
  .md-body th { background: #e2e8f0; font-weight: 700; color: #0f172a; }
  .md-body tr:nth-child(even) td { background: #f8fafc; }
  .md-body img { max-width: 100%; height: auto; border: 1px solid #cbd5e1; border-radius: 4px; background: #fff; }
  .md-body td img { max-height: 120px; width: auto; display: block; margin: 4px auto; }
  .math-display { margin: 10px 0; padding: 8px 12px; background: #f8fafc; border-left: 3px solid #6366f1; border-radius: 4px; text-align: center; font-family: "Cambria Math", "Times New Roman", serif; color: #1e1b4b; overflow-x: auto; font-size: 15px; }
  .math-inline { background: #f1f5f9; color: #1e1b4b; padding: 1px 4px; border-radius: 3px; font-family: "Cambria Math", "Times New Roman", serif; }
  .m-frac { display: inline-flex; flex-direction: column; vertical-align: middle; text-align: center; margin: 0 2px; font-size: 0.92em; }
  .m-num { border-bottom: 1px solid #1e1b4b; padding: 0 3px; }
  .m-den { padding: 0 3px; }
  .m-sqrt { display: inline-flex; flex-wrap: nowrap; align-items: stretch; vertical-align: middle; margin: 0 1px; white-space: nowrap; }
  .m-rad-svg { width: 0.72em; flex-shrink: 0; align-self: stretch; color: #0f172a; }
  .m-rad { border-top: 2.2px solid #0f172a; padding: 4px 5px 0 3px; display: inline-block; white-space: nowrap; }
  .m-cases { display: inline-flex; align-items: center; vertical-align: middle; gap: 4px; text-align: left; }
  .m-brace { font-size: 2.1em; font-weight: 300; line-height: 1; }
  .m-cbody { display: inline-block; text-align: left; }
  .m-txt { font-family: system-ui, sans-serif; font-style: normal; }
  .m-bar { text-decoration: overline; }
  .toast { font-size: 12px; color: #86efac; font-weight: 600; }
  .lite-callout {
    padding: 16px; border: 1px solid #93c5fd; background: #eff6ff; color: #0f172a;
    border-radius: 8px; display: flex; flex-direction: column; gap: 10px;
  }
  .lite-callout h3 { margin: 0; font-size: 15px; color: #1e3a8a; }
  .lite-callout p { margin: 0; font-size: 13px; line-height: 1.5; }
  .lite-callout-btns { display: flex; flex-wrap: wrap; gap: 8px; }
"""
    + SHARED_MODAL_AND_A11Y_CSS
)

SHARED_HELPERS_JS = """
(function() {
  "use strict";
  const LOCAL_BRIDGE_ORIGIN = "http://127.0.0.1:8765";
  let isFramedWindow = false;
  try {
    isFramedWindow = window.self !== window.top;
  } catch (_e) {
    isFramedWindow = true;
  }
  const IS_IDE_WEBVIEW = isFramedWindow || (
    window.location.protocol !== "file:" &&
    window.location.protocol !== "http:" &&
    window.location.protocol !== "https:"
  );

  // In-memory fallback map so strict opaque sandboxes (about:srcdoc without allow-same-origin)
  // preserve verdicts and JSON imports across bundle switches even when localStorage throws SecurityError.
  const memoryStorageMap = new Map();

  function storageGetJson(key) {
    try {
      const raw = window.localStorage.getItem(key);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && typeof parsed === "object") {
          memoryStorageMap.set(key, parsed);
          return parsed;
        }
      }
    } catch (_e) {
      /* opaque sandbox blocks localStorage; use memoryStorageMap */
    }
    const mem = memoryStorageMap.get(key);
    return mem ? JSON.parse(JSON.stringify(mem)) : {};
  }

  function storageSetJson(key, obj) {
    const cleanCopy = JSON.parse(JSON.stringify(obj || {}));
    memoryStorageMap.set(key, cleanCopy);
    try {
      window.localStorage.setItem(key, JSON.stringify(cleanCopy));
      return true;
    } catch (_e) {
      return false;
    }
  }

  function safeOpenModal(dlg) {
    if (!dlg) return;
    try {
      if (typeof dlg.showModal === "function" && !dlg.open) {
        dlg.showModal();
        return;
      }
    } catch (_e) {
      /* fallback for restricted webviews */
    }
    dlg.setAttribute("open", "");
  }

  function safeCloseModal(dlg) {
    if (!dlg) return;
    try {
      if (typeof dlg.close === "function" && dlg.open) {
        dlg.close();
        return;
      }
    } catch (_e) {
      /* fallback */
    }
    dlg.removeAttribute("open");
  }

  // Light-dismiss fallback for browsers/webviews lacking HTMLDialogElement.prototype.closedBy
  function installDialogLightDismissFallback() {
    if ("closedBy" in HTMLDialogElement.prototype) return;
    const outside = (ev, dlg) => {
      const r = dlg.getBoundingClientRect();
      return ev.clientX < r.left || ev.clientX > r.right || ev.clientY < r.top || ev.clientY > r.bottom;
    };
    for (const dlg of document.querySelectorAll('dialog[closedby="any"]')) {
      if (dlg.dataset.ldBound === "1") continue;
      dlg.dataset.ldBound = "1";
      let pressedOutside = false;
      dlg.addEventListener("pointerdown", (ev) => {
        pressedOutside = ev.target === dlg && outside(ev, dlg);
      });
      dlg.addEventListener("pointerup", (ev) => {
        if (pressedOutside && ev.target === dlg && outside(ev, dlg)) safeCloseModal(dlg);
        pressedOutside = false;
      });
    }
  }

  let lastAnnouncedCopyMsg = "";
  const copyTimers = new WeakMap();

  function legacyCopyText(text) {
    const prevFocus = document.activeElement;
    const field = document.createElement("textarea");
    field.value = text;
    field.setAttribute("readonly", "");
    field.style.cssText = "position:fixed;inset-block-start:0;opacity:0";
    document.body.appendChild(field);
    field.select();
    try {
      return document.execCommand("copy");
    } catch (_e) {
      return false;
    } finally {
      field.remove();
      if (prevFocus && typeof prevFocus.focus === "function") {
        prevFocus.focus({ preventScroll: true });
      }
    }
  }

  async function copyWithStatus(text, btn, tipEl, okLabel) {
    if (!text) return false;
    let ok = false;
    try {
      if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
        await navigator.clipboard.writeText(text);
        ok = true;
      } else {
        ok = legacyCopyText(text);
      }
    } catch (_e) {
      ok = legacyCopyText(text);
    }
    if (btn && tipEl) {
      window.clearTimeout(copyTimers.get(btn));
      tipEl.classList.remove("visible", "failed");
      let msg = ok ? (okLabel || "✅ Đã copy!") : "Không copy được";
      if (msg === lastAnnouncedCopyMsg) msg += "\\u00A0";
      lastAnnouncedCopyMsg = msg;
      tipEl.textContent = "";
      window.requestAnimationFrame(() => {
        tipEl.textContent = msg;
        tipEl.classList.add(ok ? "visible" : "failed");
      });
      copyTimers.set(btn, window.setTimeout(() => {
        tipEl.classList.remove("visible", "failed");
        tipEl.textContent = "";
      }, 2400));
    }
    return ok;
  }

  function extractInlineBundlePayload(htmlText) {
    const marker = "<" + "script>window." + "CCBA_BUNDLE_AUDIT = ";
    const start = htmlText.indexOf(marker);
    if (start === -1) return null;
    const jsonStart = start + marker.length;
    const endMarker = ";</" + "script>";
    const jsonEnd = htmlText.indexOf(endMarker, jsonStart);
    if (jsonEnd === -1) return null;
    return JSON.parse(htmlText.slice(jsonStart, jsonEnd));
  }

  async function fetchBundleFromLocalBridge(slug, timeoutMs) {
    if (!/^[a-z0-9_]+$/.test(String(slug || ""))) return null;
    const ctrl = new AbortController();
    const tid = window.setTimeout(() => ctrl.abort(), timeoutMs || 1500);
    try {
      const resp = await window.fetch(LOCAL_BRIDGE_ORIGIN + "/" + slug + ".html", {
        method: "GET",
        signal: ctrl.signal,
        cache: "no-store"
      });
      if (!resp.ok) return null;
      const htmlText = await resp.text();
      return extractInlineBundlePayload(htmlText);
    } catch (_e) {
      return null;
    } finally {
      window.clearTimeout(tid);
    }
  }

  let pendingFileLoadCallback = null;

  function promptLoadFullHtmlFile(expectedSlug, onLoaded) {
    const input = document.getElementById("fullHtmlFileInput");
    if (!input) return;
    pendingFileLoadCallback = { expectedSlug: expectedSlug || "", onLoaded: onLoaded };
    input.value = "";
    input.click();
  }

  function bindGlobalIdeNavDialog() {
    installDialogLightDismissFallback();
    const fileInput = document.getElementById("fullHtmlFileInput");
    if (fileInput && fileInput.dataset.bound !== "1") {
      fileInput.dataset.bound = "1";
      fileInput.addEventListener("change", (ev) => {
        const file = ev.target.files && ev.target.files[0];
        if (!file || !pendingFileLoadCallback) return;
        const cb = pendingFileLoadCallback;
        const reader = new FileReader();
        reader.addEventListener("load", () => {
          try {
            const parsed = extractInlineBundlePayload(String(reader.result || ""));
            if (parsed && parsed.meta && parsed.meta.slug) {
              const dlg = document.getElementById("ideNavModal");
              safeCloseModal(dlg);
              cb.onLoaded(parsed);
            }
          } catch (_err) {
            /* invalid file ignored */
          }
        });
        reader.readAsText(file, "utf-8");
      });
    }
    const closeBtn = document.getElementById("ideCloseNavBtn");
    if (closeBtn && closeBtn.dataset.bound !== "1") {
      closeBtn.dataset.bound = "1";
      closeBtn.addEventListener("click", () => {
        safeCloseModal(document.getElementById("ideNavModal"));
      });
    }
  }

  function openIdeNavHelpModal(targetFilename, opts) {
    bindGlobalIdeNavDialog();
    const dlg = document.getElementById("ideNavModal");
    if (!dlg) return;
    const relPath = ".md/reports/visual_audit_v25/" + targetFilename;
    const localUrl = LOCAL_BRIDGE_ORIGIN + "/" + targetFilename;
    const titleEl = document.getElementById("ideNavTitle");
    const descEl = document.getElementById("ideNavDesc");
    const pathCode = document.getElementById("ideTargetRelPath");
    const urlCode = document.getElementById("ideTargetUrl");
    const loadCard = document.getElementById("ideLoadFileCard");
    const loadBtn = document.getElementById("ideLoadHtmlBtn");
    const copyPathBtn = document.getElementById("ideCopyPathBtn");
    const copyPathTip = document.getElementById("ideCopyPathTip");
    const copyUrlBtn = document.getElementById("ideCopyUrlBtn");
    const copyUrlTip = document.getElementById("ideCopyUrlTip");

    if (titleEl) {
      titleEl.textContent = (opts && opts.title) || ("Mở đầy đủ tệp " + targetFilename);
    }
    if (descEl) {
      descEl.textContent = (opts && opts.description) || (
        "Tab Preview của IDE chạy trong khung sandbox cô lập nên chặn chuyển trang trực tiếp giữa các tệp .html. Chọn 1 trong các cách dưới đây:"
      );
    }
    if (pathCode) pathCode.textContent = relPath;
    if (urlCode) urlCode.textContent = localUrl;

    if (loadCard && loadBtn) {
      const canLoadInPlace = Boolean(opts && typeof opts.onBundleLoaded === "function" && targetFilename !== "index.html");
      loadCard.hidden = !canLoadInPlace;
      loadBtn.onclick = canLoadInPlace
        ? () => promptLoadFullHtmlFile(targetFilename.replace(/\\.html$/, ""), opts.onBundleLoaded)
        : null;
    }
    if (copyPathBtn) {
      copyPathBtn.onclick = () => copyWithStatus(relPath, copyPathBtn, copyPathTip, "✅ Đã copy! Bấm Ctrl+P rồi dán");
    }
    if (copyUrlBtn) {
      copyUrlBtn.onclick = () => copyWithStatus(localUrl, copyUrlBtn, copyUrlTip, "✅ Đã copy URL!");
    }
    safeOpenModal(dlg);
  }

  function normalizeVerdictEntry(uid, slug, raw) {
    if (!raw || typeof raw !== "object") return null;
    if (raw.status !== "passed" && raw.status !== "flagged") return null;
    const pages = Array.isArray(raw.primary_pages)
      ? raw.primary_pages.map((n) => Number(n)).filter((n) => Number.isInteger(n) && n > 0)
      : [];
    const reviewer = typeof raw.reviewer === "string" && raw.reviewer.trim()
      ? raw.reviewer.trim()
      : "human";
    const entry = {
      uid: String(raw.uid || uid),
      bundle: String(raw.bundle || slug || ""),
      tab: String(raw.tab || "tables"),
      item_id: String(raw.item_id || uid),
      title: String(raw.title || ""),
      primary_pages: pages,
      source_file: String(raw.source_file || ""),
      status: raw.status,
      category: raw.status === "flagged" ? String(raw.category || "other") : "",
      note: String(raw.note || ""),
      reviewer: reviewer,
      updated_at: typeof raw.updated_at === "string" && raw.updated_at ? raw.updated_at : new Date().toISOString()
    };
    if (typeof raw.confidence === "number" && Number.isFinite(raw.confidence)) {
      entry.confidence = raw.confidence;
    }
    return entry;
  }

  function isHumanVerdict(entry) {
    return Boolean(entry && (!entry.reviewer || entry.reviewer !== "ai_1to1"));
  }

  function mergeVerdictMapNonDestructive(slug, existingMap, incomingMap) {
    const out = {};
    if (existingMap && typeof existingMap === "object") {
      for (const [uid, raw] of Object.entries(existingMap)) {
        const norm = normalizeVerdictEntry(uid, slug, raw);
        if (norm) out[uid] = norm;
      }
    }
    let addedOrUpdated = 0;
    let preservedHuman = 0;
    if (incomingMap && typeof incomingMap === "object") {
      for (const [uid, raw] of Object.entries(incomingMap)) {
        const inc = normalizeVerdictEntry(uid, slug, raw);
        if (!inc) continue;
        if (inc.reviewer === "ai_1to1" && isHumanVerdict(out[uid])) {
          preservedHuman += 1;
          continue;
        }
        out[uid] = inc;
        addedOrUpdated += 1;
      }
    }
    return { merged: out, addedOrUpdated: addedOrUpdated, preservedHuman: preservedHuman };
  }

  window.CCBA_AUDIT_HELPERS = {
    IS_IDE_WEBVIEW: IS_IDE_WEBVIEW,
    LOCAL_BRIDGE_ORIGIN: LOCAL_BRIDGE_ORIGIN,
    storageGetJson: storageGetJson,
    storageSetJson: storageSetJson,
    safeOpenModal: safeOpenModal,
    safeCloseModal: safeCloseModal,
    installDialogLightDismissFallback: installDialogLightDismissFallback,
    copyWithStatus: copyWithStatus,
    extractInlineBundlePayload: extractInlineBundlePayload,
    fetchBundleFromLocalBridge: fetchBundleFromLocalBridge,
    promptLoadFullHtmlFile: promptLoadFullHtmlFile,
    openIdeNavHelpModal: openIdeNavHelpModal,
    normalizeVerdictEntry: normalizeVerdictEntry,
    isHumanVerdict: isHumanVerdict,
    mergeVerdictMapNonDestructive: mergeVerdictMapNonDestructive
  };
})();
"""

BUNDLE_INSPECTOR_JS = """
(function() {
  "use strict";
  const HELPERS = window.CCBA_AUDIT_HELPERS;
  const ALLOWED_TAGS = new Set([
    "P","H1","H2","H3","H4","H5","H6","DIV","SPAN","STRONG","EM","B","I",
    "CODE","PRE","BLOCKQUOTE","UL","OL","LI","TABLE","THEAD","TBODY","TR",
    "TH","TD","CAPTION","SUB","SUP","BR","HR","A","IMG","DETAILS","SUMMARY"
  ]);
  const ALLOWED_ATTRS = new Set(["class","id","src","alt","title","colspan","rowspan","href"]);

  let activeAbort = null;

  window.CCBA_mountBundleInspector = function(bundleData, mountOpts) {
    if (!bundleData || !bundleData.meta) return;
    if (activeAbort) activeAbort.abort();
    activeAbort = new AbortController();
    const sig = activeAbort.signal;
    const opts = mountOpts || {};

    let DATA = bundleData;
    let IMG_BANK = DATA.img_bank || {};
    let PDF_PRIMARY = DATA.pdf_primary || {};
    let PDF_RAW_SCAN = DATA.pdf_raw_scan || {};
    let STORAGE_KEY = "ccba_okf_v25_audit::" + DATA.meta.slug;

    let state = {
      tab: opts.initialTab || "hotspots",
      index: 0,
      query: "",
      statusFilter: "all",
      showRaw: false,
      syncPdfOnly: true,
      pdfTrack: "primary",
      zoomPct: 100,
      verdicts: loadVerdicts()
    };

    function syncDataRefs(nextData) {
      DATA = nextData;
      IMG_BANK = DATA.img_bank || {};
      PDF_PRIMARY = DATA.pdf_primary || {};
      PDF_RAW_SCAN = DATA.pdf_raw_scan || {};
      STORAGE_KEY = "ccba_okf_v25_audit::" + DATA.meta.slug;
      state.verdicts = loadVerdicts();
      syncHeaderBadges();
    }

    function syncHeaderBadges() {
      const switcher = document.getElementById("bundleSwitcher");
      if (switcher && switcher.value !== DATA.meta.slug) {
        switcher.value = DATA.meta.slug;
      }
      const cleanBadge = document.getElementById("auditCleanBadge");
      if (cleanBadge) {
        const allClean = Boolean(DATA.meta.symmetry_audit && DATA.meta.symmetry_audit.all_clean);
        cleanBadge.className = "badge " + (allClean ? "ok" : "warn");
        cleanBadge.textContent = allClean ? "DOM AUDIT CLEAN" : "CHECK HOTSPOTS";
      }
      const liteBadge = document.getElementById("liteModeBadge");
      const loadFullBtn = document.getElementById("loadFullBundleBtn");
      const isLite = Boolean(DATA.meta.is_embedded_lite);
      if (liteBadge) liteBadge.hidden = !isLite;
      if (loadFullBtn) loadFullBtn.hidden = !isLite;

      const applyAiBtn = document.getElementById("applyAiAuditBtn");
      if (applyAiBtn) {
        const aiMap = DATA.auto_punchlist && typeof DATA.auto_punchlist === "object" ? DATA.auto_punchlist : {};
        const aiVals = Object.values(aiMap);
        if (aiVals.length > 0) {
          const aiFlags = aiVals.filter((v) => v && v.status === "flagged").length;
          applyAiBtn.hidden = false;
          applyAiBtn.textContent = "🤖 Nạp Kết quả AI (" + aiVals.length + " mục | " + aiFlags + " 🚩)";
        } else {
          applyAiBtn.hidden = true;
        }
      }

      const trackBtn = document.getElementById("toggleTrackBtn");
      if (trackBtn) {
        const hasScan = Number(DATA.meta.raw_scan_pages || 0) > 0 && Object.keys(PDF_RAW_SCAN).length > 0;
        trackBtn.hidden = !hasScan;
        if (!hasScan) state.pdfTrack = "primary";
        trackBtn.classList.toggle("active", state.pdfTrack === "raw_scan");
        trackBtn.textContent = state.pdfTrack === "raw_scan"
          ? "Đang xem: Raw Scan Công báo"
          : "Đổi sang: Raw Scan Công báo";
      }
    }

    function loadVerdicts() {
      return HELPERS.storageGetJson(STORAGE_KEY);
    }

    function saveVerdicts(msg) {
      const persisted = HELPERS.storageSetJson(STORAGE_KEY, state.verdicts);
      if (persisted) {
        showToast(msg || "Đã lưu trạng thái duyệt");
      } else {
        showToast((msg || "Đã ghi nhận trong phiên") + " (dùng Export Punchlist để lưu file)");
      }
      updateSummaryCounters();
      if (typeof opts.onVerdictsChanged === "function") opts.onVerdictsChanged(DATA.meta.slug);
    }

    function showToast(text) {
      const el = document.getElementById("toastMsg");
      if (!el) return;
      el.textContent = text;
      if (typeof document.ariaNotify === "function") {
        try { document.ariaNotify(text); } catch (_e) { /* progressive enhancement */ }
      }
      window.setTimeout(() => { if (el.textContent === text) el.textContent = ""; }, 4000);
    }

    function resolveMediaUrl(val) {
      const trimmed = String(val || "").trim();
      if (!trimmed) return "";
      if (Object.prototype.hasOwnProperty.call(IMG_BANK, trimmed)) {
        return IMG_BANK[trimmed];
      }
      if (trimmed.startsWith("data:image/") || trimmed.startsWith("#")) return trimmed;
      if (!/^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(trimmed) && !trimmed.startsWith("//")) return trimmed;
      return "";
    }

    function sanitizeNode(node, doc) {
      if (node.nodeType === Node.TEXT_NODE) {
        return doc.createTextNode(node.textContent || "");
      }
      if (node.nodeType !== Node.ELEMENT_NODE) return null;
      const tag = node.tagName.toUpperCase();
      if (!ALLOWED_TAGS.has(tag)) {
        if (tag === "SCRIPT" || tag === "STYLE" || tag === "IFRAME" || tag === "OBJECT") return null;
        const frag = doc.createDocumentFragment();
        for (const ch of Array.from(node.childNodes)) {
          const cleanCh = sanitizeNode(ch, doc);
          if (cleanCh) frag.appendChild(cleanCh);
        }
        return frag;
      }
      const cleanEl = doc.createElement(tag.toLowerCase());
      for (const attr of Array.from(node.attributes)) {
        const name = attr.name.toLowerCase();
        if (!ALLOWED_ATTRS.has(name) || name.startsWith("on")) continue;
        if (name === "src" || name === "href") {
          const resolved = resolveMediaUrl(attr.value);
          if (!resolved) continue;
          cleanEl.setAttribute(name, resolved);
          continue;
        }
        cleanEl.setAttribute(name, attr.value);
      }
      if (tag === "IMG") cleanEl.setAttribute("loading", "lazy");
      for (const ch of Array.from(node.childNodes)) {
        const cleanCh = sanitizeNode(ch, doc);
        if (cleanCh) cleanEl.appendChild(cleanCh);
      }
      if (tag === "TABLE") {
        const wrap = doc.createElement("div");
        wrap.className = "table-wrapper";
        wrap.tabIndex = 0;
        wrap.setAttribute("role", "region");
        wrap.setAttribute("aria-label", "Bảng dữ liệu 2D");
        wrap.appendChild(cleanEl);
        return wrap;
      }
      return cleanEl;
    }

    function renderSanitizedHtml(targetEl, htmlStr) {
      const parsed = new DOMParser().parseFromString(String(htmlStr || ""), "text/html");
      const frag = document.createDocumentFragment();
      for (const ch of Array.from(parsed.body.childNodes)) {
        const clean = sanitizeNode(ch, document);
        if (clean) frag.appendChild(clean);
      }
      targetEl.replaceChildren(frag);
    }

    function getItemsForTab(tabKey) {
      return (DATA.tabs && DATA.tabs[tabKey]) || [];
    }

    function getDisplayCountForTab(tabKey) {
      const loaded = getItemsForTab(tabKey).length;
      if (loaded > 0 || !DATA.meta.is_embedded_lite) return String(loaded);
      const fullCounts = DATA.meta.full_counts || {};
      const total = Number(fullCounts[tabKey] || 0);
      return total > 0 ? ("0/" + total) : "0";
    }

    function getFilteredItems() {
      const items = getItemsForTab(state.tab);
      const q = state.query.trim().toLowerCase();
      return items.filter((it) => {
        const v = state.verdicts[it.uid];
        if (state.statusFilter === "flagged" && (!v || v.status !== "flagged")) return false;
        if (state.statusFilter === "passed" && (!v || v.status !== "passed")) return false;
        if (state.statusFilter === "unreviewed" && v && v.status) return false;
        if (!q) return true;
        const hay = (it.id + " " + it.title + " " + (it.subtitle || "") + " " + (it.search_text || "")).toLowerCase();
        return hay.includes(q);
      });
    }

    function updateSummaryCounters() {
      const entries = Object.values(state.verdicts);
      const passed = entries.filter((x) => x.status === "passed").length;
      const flagged = entries.filter((x) => x.status === "flagged").length;
      const pill = document.getElementById("verdictCounter");
      if (pill) pill.textContent = "Đã duyệt: " + passed + " Đạt | " + flagged + " Lỗi 🚩";
    }

    async function tryUpgradeToFullBundle(interactiveIfOffline) {
      if (!DATA.meta.is_embedded_lite) return true;
      const slug = DATA.meta.slug;
      const fullData = await HELPERS.fetchBundleFromLocalBridge(slug, 1500);
      if (fullData && fullData.meta && fullData.meta.slug === slug) {
        if (typeof opts.onFullBundleHydrated === "function") opts.onFullBundleHydrated(slug, fullData);
        syncDataRefs(fullData);
        refreshAll();
        showToast("✅ Đã nạp đầy đủ 100% trang PDF & 6 ngăn kéo của " + slug);
        return true;
      }
      if (!interactiveIfOffline) {
        showToast("⚡ Đã mở Điểm nóng nhúng sẵn của " + slug);
      }
      if (interactiveIfOffline) {
        HELPERS.openIdeNavHelpModal(slug + ".html", {
          title: "Nạp đầy đủ 100% ngăn kéo & trang PDF — " + slug + ".html",
          description: "Cổng index.html nhúng sẵn toàn bộ Điểm nóng + trang PDF khớp của 10 mẫu để mở tức thì trong IDE Preview. Để duyệt toàn bộ 100% mục của " + slug + ".html:",
          onBundleLoaded: (loadedData) => {
            if (typeof opts.onFullBundleHydrated === "function") {
              opts.onFullBundleHydrated(loadedData.meta.slug, loadedData);
            }
            syncDataRefs(loadedData);
            refreshAll();
            showToast("✅ Đã nạp đầy đủ tệp " + loadedData.meta.slug + ".html!");
          }
        });
      }
      return false;
    }

    function renderTabs() {
      const tabDefs = [
        ["hotspots", "🔥 Điểm nóng"],
        ["clauses", "📜 Điều/Mục"],
        ["tables", "📊 Bảng 2D"],
        ["figures", "🖼️ Hình & Sơ đồ"],
        ["templates", "📋 Biểu mẫu"],
        ["annexes", "📑 Phụ lục & VBHN"]
      ];
      const bar = document.getElementById("tabBar");
      const frag = document.createDocumentFragment();
      for (const [key, label] of tabDefs) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.setAttribute("role", "tab");
        btn.setAttribute("aria-selected", key === state.tab ? "true" : "false");
        btn.textContent = label + " (" + getDisplayCountForTab(key) + ")";
        btn.addEventListener("click", () => {
          state.tab = key;
          state.index = 0;
          btn.scrollIntoView({ block: "nearest", inline: "nearest" });
          refreshAll();
          if (DATA.meta.is_embedded_lite && key !== "hotspots" && getItemsForTab(key).length === 0) {
            void tryUpgradeToFullBundle(false);
          }
        });
        frag.appendChild(btn);
      }
      bar.replaceChildren(frag);
    }

    function renderSidebar(filtered) {
      const listEl = document.getElementById("itemList");
      const frag = document.createDocumentFragment();
      if (!filtered.length) {
        const empty = document.createElement("div");
        empty.style.padding = "12px";
        empty.style.fontSize = "12.5px";
        empty.style.color = "#94a3b8";
        empty.textContent = DATA.meta.is_embedded_lite && state.tab !== "hotspots"
          ? "Chế độ mở nhanh nhúng sẵn tab 🔥 Điểm nóng. Xem hướng dẫn bên phải để nạp đầy đủ 100% mục."
          : "Không có mục nào khớp bộ lọc hiện tại.";
        listEl.replaceChildren(empty);
        return;
      }
      if (state.index >= filtered.length) state.index = 0;
      filtered.forEach((it, idx) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "item-row" + (idx === state.index ? " current" : "");
        const top = document.createElement("div");
        top.className = "item-row-top";
        const idSpan = document.createElement("span");
        const v = state.verdicts[it.uid];
        const mark = v ? (v.status === "passed" ? "✅ " : (v.status === "flagged" ? "🚩 " : "")) : "";
        idSpan.textContent = mark + it.badge;
        const pgSpan = document.createElement("span");
        const pages = it.primary_pages || [];
        pgSpan.textContent = pages.length ? ("tr." + pages[0] + (pages.length > 1 ? "-" + pages[pages.length - 1] : "")) : "—";
        top.append(idSpan, pgSpan);
        const titleDiv = document.createElement("div");
        titleDiv.className = "item-row-title";
        titleDiv.textContent = it.title;
        btn.append(top, titleDiv);
        btn.addEventListener("click", () => {
          state.index = idx;
          refreshMainAndPdf(filtered);
          renderSidebar(filtered);
        });
        frag.appendChild(btn);
      });
      listEl.replaceChildren(frag);
    }

    function renderPdfPane(currentItem) {
      const pdfScroll = document.getElementById("pdfScroll");
      const pageSelect = document.getElementById("pageSelect");
      const syncNote = document.getElementById("pdfSyncNote");
      const isScan = state.pdfTrack === "raw_scan" && DATA.meta.raw_scan_pages > 0 && Object.keys(PDF_RAW_SCAN).length > 0;
      const totalPages = isScan ? DATA.meta.raw_scan_pages : DATA.meta.primary_pages;
      const pageBank = isScan ? PDF_RAW_SCAN : PDF_PRIMARY;

      if (totalPages === 0) {
        const msg = document.createElement("div");
        msg.style.padding = "24px";
        msg.textContent = "Bundle không có tệp PDF cục bộ để hiển thị.";
        pdfScroll.replaceChildren(msg);
        return;
      }

      let matched = [];
      if (currentItem) {
        matched = isScan ? (currentItem.raw_scan_pages || []) : (currentItem.primary_pages || []);
      }
      const availableBankPages = Object.keys(pageBank).map((k) => Number(k)).filter((n) => n > 0).sort((a, b) => a - b);
      const pagesToRender = (state.syncPdfOnly && matched.length)
        ? matched
        : (DATA.meta.is_embedded_lite ? availableBankPages : Array.from({ length: totalPages }, (_, i) => i + 1));

      if (syncNote) {
        const dpiTxt = isScan ? DATA.meta.raw_scan_dpi_info : DATA.meta.primary_dpi_info;
        const modeTxt = isScan
          ? ("Raw Scan " + dpiTxt + " (" + (currentItem && currentItem.raw_scan_mode === "interpolated" ? "nội suy ±1 tr." : "khớp trang") + ")")
          : ("PDF Chuẩn (" + DATA.meta.pdf_origin + ", " + dpiTxt + ")");
        syncNote.textContent = matched.length
          ? (modeTxt + " — Trang " + matched[0] + (matched.length > 1 ? ".." + matched[matched.length - 1] : "") + " / " + totalPages)
          : (modeTxt + " — " + pagesToRender.length + " / " + totalPages + " trang");
      }

      const optFrag = document.createDocumentFragment();
      for (const pno of pagesToRender) {
        const opt = document.createElement("option");
        opt.value = String(pno);
        opt.textContent = "Trang " + pno + " / " + totalPages;
        optFrag.appendChild(opt);
      }
      pageSelect.replaceChildren(optFrag);

      const frag = document.createDocumentFragment();
      for (const pno of pagesToRender) {
        const dataUri = pageBank[String(pno)];
        const card = document.createElement("div");
        card.className = "pdf-card";
        card.id = "pdf-page-" + pno;
        const lbl = document.createElement("div");
        lbl.className = "pdf-label";
        lbl.textContent = (isScan ? "[RAW SCAN CÔNG BÁO] " : "[PDF CHUẨN] ") + "Trang " + pno + " / " + totalPages;
        card.appendChild(lbl);
        if (dataUri) {
          const img = document.createElement("img");
          img.loading = "lazy";
          img.src = dataUri;
          img.alt = "PDF trang " + pno;
          img.style.width = state.zoomPct + "%";
          img.style.maxWidth = state.zoomPct > 100 ? "none" : "100%";
          card.appendChild(img);
        } else {
          const miss = document.createElement("div");
          miss.textContent = "(Trang " + pno + " nằm trong tệp đầy đủ " + DATA.meta.slug + ".html)";
          card.appendChild(miss);
        }
        frag.appendChild(card);
      }
      pdfScroll.replaceChildren(frag);
      pdfScroll.scrollTop = 0;
    }

    function buildLiteUpgradeCallout() {
      const slug = DATA.meta.slug;
      const relPath = ".md/reports/visual_audit_v25/" + slug + ".html";
      const box = document.createElement("div");
      box.className = "lite-callout";
      const h3 = document.createElement("h3");
      h3.textContent = "Đang ở Chế độ Mở Nhanh Điểm Nóng trong IDE Preview (" + slug + ")";
      const p = document.createElement("p");
      p.textContent = "Tab 🔥 Điểm nóng đã nhúng sẵn đầy đủ nội dung và trang PDF khớp ngay trong index.html. Để duyệt toàn bộ 100% mục của ngăn kéo này (" + ((DATA.meta.full_counts && DATA.meta.full_counts[state.tab]) || 0) + " mục), hãy chọn:";
      const btnRow = document.createElement("div");
      btnRow.className = "lite-callout-btns";

      const copyWrap = document.createElement("span");
      copyWrap.className = "copy-wrap";
      const copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "active";
      copyBtn.textContent = "📋 Copy đường dẫn mở nhanh Ctrl+P (" + slug + ".html)";
      const copyTip = document.createElement("span");
      copyTip.className = "copy-tip";
      copyTip.setAttribute("role", "status");
      copyBtn.addEventListener("click", () => {
        void HELPERS.copyWithStatus(relPath, copyBtn, copyTip, "✅ Đã copy! Bấm Ctrl+P rồi dán");
      });
      copyWrap.append(copyBtn, copyTip);

      const loadFileBtn = document.createElement("button");
      loadFileBtn.type = "button";
      loadFileBtn.textContent = "📂 Chọn nạp tệp " + slug + ".html ngay trong tab này";
      loadFileBtn.addEventListener("click", () => {
        HELPERS.promptLoadFullHtmlFile(slug, (loadedData) => {
          if (typeof opts.onFullBundleHydrated === "function") {
            opts.onFullBundleHydrated(loadedData.meta.slug, loadedData);
          }
          syncDataRefs(loadedData);
          refreshAll();
          showToast("✅ Đã nạp đầy đủ tệp " + loadedData.meta.slug + ".html!");
        });
      });

      const backHotspotsBtn = document.createElement("button");
      backHotspotsBtn.type = "button";
      backHotspotsBtn.textContent = "🔥 Quay lại Điểm nóng nhúng sẵn";
      backHotspotsBtn.addEventListener("click", () => {
        state.tab = "hotspots";
        state.index = 0;
        refreshAll();
      });

      btnRow.append(copyWrap, loadFileBtn, backHotspotsBtn);
      box.append(h3, p, btnRow);
      return box;
    }

    function renderContentPane(item) {
      const contentEl = document.getElementById("contentScroll");
      const passBtn = document.getElementById("passBtn");
      const flagBtn = document.getElementById("flagBtn");
      const catSelect = document.getElementById("defectCategory");
      const noteInput = document.getElementById("defectNote");

      if (!item) {
        if (DATA.meta.is_embedded_lite && state.tab !== "hotspots") {
          contentEl.replaceChildren(buildLiteUpgradeCallout());
          return;
        }
        const empty = document.createElement("div");
        empty.textContent = "Chọn một mục bên trái để bắt đầu đối soát.";
        contentEl.replaceChildren(empty);
        return;
      }

      const curV = state.verdicts[item.uid] || {};
      passBtn.classList.toggle("selected", curV.status === "passed");
      flagBtn.classList.toggle("selected", curV.status === "flagged");
      catSelect.value = curV.category || "katex_math";
      noteInput.value = curV.note || "";

      const frag = document.createDocumentFragment();
      const metaBox = document.createElement("div");
      metaBox.className = "meta-box";
      const chips = document.createElement("div");
      chips.className = "meta-grid";
      if (curV.status === "passed" || curV.status === "flagged") {
        const originChip = document.createElement("span");
        const isAi = curV.reviewer === "ai_1to1";
        originChip.className = "meta-chip " + (isAi ? "ai-origin" : "human-origin");
        originChip.textContent = isAi ? "🤖 Nguồn chấm: AI 1:1" : "👤 Nguồn chấm: Người duyệt";
        chips.appendChild(originChip);
      }
      for (const c of (item.chips || [])) {
        const sp = document.createElement("span");
        sp.className = "meta-chip";
        sp.textContent = c;
        chips.appendChild(sp);
      }
      metaBox.appendChild(chips);
      if (item.subtitle) {
        const sub = document.createElement("div");
        sub.style.color = "#334155";
        sub.style.marginBottom = "4px";
        sub.textContent = item.subtitle;
        metaBox.appendChild(sub);
      }
      const drawer = document.createElement("details");
      drawer.className = "payload-drawer";
      const sum = document.createElement("summary");
      sum.textContent = "Xem Agent Payload / Metadata JSON (MCP ccba-legal-rag)";
      const pre = document.createElement("pre");
      pre.className = "json-view";
      pre.textContent = JSON.stringify(item.payload || {}, null, 2);
      drawer.append(sum, pre);
      metaBox.appendChild(drawer);
      frag.appendChild(metaBox);

      const bodyWrap = document.createElement("div");
      bodyWrap.className = "md-body";
      if (state.showRaw) {
        const rawPre = document.createElement("pre");
        rawPre.className = "raw-md";
        rawPre.textContent = item.raw_md || "";
        bodyWrap.appendChild(rawPre);
      } else {
        renderSanitizedHtml(bodyWrap, item.html || "");
      }
      frag.appendChild(bodyWrap);
      contentEl.replaceChildren(frag);
      contentEl.scrollTop = 0;
    }

    function refreshMainAndPdf(filtered) {
      const current = filtered[state.index] || null;
      renderContentPane(current);
      renderPdfPane(current);
    }

    function refreshAll() {
      syncHeaderBadges();
      renderTabs();
      const filtered = getFilteredItems();
      renderSidebar(filtered);
      refreshMainAndPdf(filtered);
      updateSummaryCounters();
    }

    function recordCurrentVerdict(status) {
      const filtered = getFilteredItems();
      const item = filtered[state.index];
      if (!item) return;
      const cat = document.getElementById("defectCategory").value;
      const note = document.getElementById("defectNote").value.trim();
      state.verdicts[item.uid] = {
        uid: item.uid,
        bundle: DATA.meta.slug,
        tab: item.source_tab || state.tab,
        item_id: item.id,
        title: item.title,
        primary_pages: item.primary_pages || [],
        source_file: (item.payload && (item.payload.source_file || item.payload.rel_path || item.payload.csv_path || item.payload.image_relpath)) || "",
        status: status,
        category: status === "flagged" ? cat : "",
        note: note,
        reviewer: "human",
        updated_at: new Date().toISOString()
      };
      saveVerdicts(status === "passed" ? "Đã chấm ✅ Đạt" : "Đã gắn cờ 🚩 Báo lỗi");
      renderSidebar(filtered);
      renderContentPane(item);
    }

    function openExportDialog(filename, content, mime) {
      if (!HELPERS.IS_IDE_WEBVIEW) {
        try {
          const blob = new Blob([content], { type: mime });
          const url = URL.createObjectURL(blob);
          const a = document.createElement("a");
          a.href = url;
          a.download = filename;
          document.body.appendChild(a);
          a.click();
          a.remove();
          window.setTimeout(() => URL.revokeObjectURL(url), 1000);
        } catch (_e) {
          /* fallback to dialog */
        }
      }
      const dlg = document.getElementById("exportModal");
      const titleEl = document.getElementById("exportModalTitle");
      const area = document.getElementById("exportTextarea");
      if (dlg && area && titleEl) {
        titleEl.textContent = "Biên bản Punchlist: " + filename + " (Bấm Copy để gửi vào chat hoặc lưu file)";
        area.value = content;
        HELPERS.safeOpenModal(dlg);
      }
    }

    function exportBundlePunchlist(fmt) {
      const all = Object.values(state.verdicts);
      const flagged = all.filter((v) => v.status === "flagged");
      if (fmt === "json") {
        const payload = {
          schema: "okf_v25_visual_punchlist_v1",
          bundle: DATA.meta.slug,
          exported_at: new Date().toISOString(),
          total_reviewed: all.length,
          flagged_count: flagged.length,
          verdicts: state.verdicts
        };
        openExportDialog("punchlist_" + DATA.meta.slug + ".json", JSON.stringify(payload, null, 2), "application/json");
        return;
      }
      const lines = [
        "# Biên Bản Kiểm Định Mắt Thường OKF v2.5 — `" + DATA.meta.slug + "`",
        "",
        "- Tổng số mục đã duyệt: **" + all.length + "** (`" + flagged.length + "` mục gắn cờ 🚩)",
        ""
      ];
      for (const f of flagged) {
        lines.push("## 🚩 `" + f.item_id + "` — " + f.title);
        lines.push("- **Phân loại lỗi**: `" + (f.category || "other") + "`");
        lines.push("- **Tệp nguồn**: `" + (f.source_file || "N/A") + "` | **Trang PDF**: `" + (f.primary_pages || []).join(",") + "`");
        lines.push("- **Ghi chú**: " + (f.note || "_(Không ghi chú)_"));
        lines.push("");
      }
      openExportDialog("punchlist_" + DATA.meta.slug + ".md", lines.join("\\n"), "text/markdown;charset=utf-8");
    }

    document.getElementById("searchBox").addEventListener("input", (e) => {
      state.query = e.target.value || "";
      state.index = 0;
      const filtered = getFilteredItems();
      renderSidebar(filtered);
      refreshMainAndPdf(filtered);
    }, { signal: sig });

    document.getElementById("statusFilter").addEventListener("change", (e) => {
      state.statusFilter = e.target.value;
      state.index = 0;
      const filtered = getFilteredItems();
      renderSidebar(filtered);
      refreshMainAndPdf(filtered);
    }, { signal: sig });

    document.getElementById("toggleRawBtn").addEventListener("click", (e) => {
      state.showRaw = !state.showRaw;
      e.currentTarget.classList.toggle("active", state.showRaw);
      const filtered = getFilteredItems();
      renderContentPane(filtered[state.index] || null);
    }, { signal: sig });

    const loadFullBtn = document.getElementById("loadFullBundleBtn");
    if (loadFullBtn) {
      loadFullBtn.addEventListener("click", () => {
        void tryUpgradeToFullBundle(true);
      }, { signal: sig });
    }

    const applyAiBtn = document.getElementById("applyAiAuditBtn");
    if (applyAiBtn) {
      applyAiBtn.addEventListener("click", () => {
        const aiMap = DATA.auto_punchlist && typeof DATA.auto_punchlist === "object" ? DATA.auto_punchlist : {};
        const res = HELPERS.mergeVerdictMapNonDestructive(DATA.meta.slug, state.verdicts, aiMap);
        state.verdicts = res.merged;
        saveVerdicts(
          "✅ Đã gộp " + res.addedOrUpdated + " mục AI (bảo toàn " + res.preservedHuman + " mục chấm tay)"
        );
        refreshAll();
      }, { signal: sig });
    }

    document.getElementById("toggleSyncBtn").addEventListener("click", (e) => {
      state.syncPdfOnly = !state.syncPdfOnly;
      e.currentTarget.classList.toggle("active", state.syncPdfOnly);
      e.currentTarget.textContent = state.syncPdfOnly ? "Chỉ trang PDF khớp" : "Toàn bộ trang PDF";
      const filtered = getFilteredItems();
      renderPdfPane(filtered[state.index] || null);
    }, { signal: sig });

    const trackBtn = document.getElementById("toggleTrackBtn");
    if (trackBtn) {
      trackBtn.addEventListener("click", () => {
        state.pdfTrack = state.pdfTrack === "primary" ? "raw_scan" : "primary";
        trackBtn.classList.toggle("active", state.pdfTrack === "raw_scan");
        trackBtn.textContent = state.pdfTrack === "raw_scan" ? "Đang xem: Raw Scan Công báo" : "Đổi sang: Raw Scan Công báo";
        const filtered = getFilteredItems();
        renderPdfPane(filtered[state.index] || null);
      }, { signal: sig });
    }

    document.getElementById("zoomSelect").addEventListener("change", (e) => {
      state.zoomPct = Number(e.target.value) || 100;
      const filtered = getFilteredItems();
      renderPdfPane(filtered[state.index] || null);
    }, { signal: sig });

    document.getElementById("pageSelect").addEventListener("change", (e) => {
      const target = document.getElementById("pdf-page-" + e.target.value);
      if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
    }, { signal: sig });

    document.getElementById("passBtn").addEventListener("click", () => recordCurrentVerdict("passed"), { signal: sig });
    document.getElementById("flagBtn").addEventListener("click", () => recordCurrentVerdict("flagged"), { signal: sig });
    document.getElementById("defectNote").addEventListener("change", () => {
      const filtered = getFilteredItems();
      const item = filtered[state.index];
      if (item && state.verdicts[item.uid]) recordCurrentVerdict(state.verdicts[item.uid].status);
    }, { signal: sig });

    document.getElementById("exportJsonBtn").addEventListener("click", () => exportBundlePunchlist("json"), { signal: sig });
    document.getElementById("exportMdBtn").addEventListener("click", () => exportBundlePunchlist("md"), { signal: sig });
    document.getElementById("copyExportBtn").addEventListener("click", (ev) => {
      const area = document.getElementById("exportTextarea");
      const tip = document.getElementById("copyExportTip");
      if (!area) return;
      void HELPERS.copyWithStatus(area.value, ev.currentTarget, tip, "✅ Đã copy Punchlist!");
    }, { signal: sig });

    document.getElementById("closeExportBtn").addEventListener("click", () => {
      HELPERS.safeCloseModal(document.getElementById("exportModal"));
    }, { signal: sig });

    const navBack = document.getElementById("navBackLink");
    function triggerBackToPortal() {
      if (typeof opts.onBackToPortal === "function") {
        opts.onBackToPortal();
        return;
      }
      if (HELPERS.IS_IDE_WEBVIEW) {
        HELPERS.openIdeNavHelpModal("index.html", {
          title: "Mở Cổng Tổng Hợp 10 Mẫu Phân Tầng (index.html)",
          description: "Trong IDE Preview, bấm Copy đường dẫn dưới đây rồi nhấn Ctrl+P → Ctrl+V → Enter để mở index.html (từ index.html bạn có thể bấm mở cả 10 mẫu ngay trong 1 tab):"
        });
        return;
      }
      window.location.href = "index.html";
    }
    if (navBack) {
      navBack.addEventListener("click", triggerBackToPortal, { signal: sig });
    }
    window.addEventListener("keydown", (ev) => {
      const inspRoot = document.getElementById("inspectorView");
      if (!inspRoot || inspRoot.hidden) return;
      if (ev.altKey && ev.key === "ArrowLeft") {
        ev.preventDefault();
        triggerBackToPortal();
      }
    }, { signal: sig });

    document.getElementById("bundleSwitcher").addEventListener("change", async (e) => {
      const targetSlug = e.target.value;
      if (!targetSlug || targetSlug === DATA.meta.slug) return;
      if (typeof opts.onSwitchBundle === "function") {
        opts.onSwitchBundle(targetSlug);
        return;
      }
      if (HELPERS.IS_IDE_WEBVIEW) {
        const currentSlug = DATA.meta.slug;
        showToast("Đang nạp " + targetSlug + ".html...");
        const remoteData = await HELPERS.fetchBundleFromLocalBridge(targetSlug, 1800);
        if (remoteData && remoteData.meta) {
          syncDataRefs(remoteData);
          state.tab = "hotspots";
          state.index = 0;
          refreshAll();
          showToast("✅ Đã chuyển sang " + targetSlug);
          return;
        }
        e.target.value = currentSlug;
        HELPERS.openIdeNavHelpModal(targetSlug + ".html", {
          title: "Chuyển sang văn bản mẫu " + targetSlug + ".html",
          onBundleLoaded: (loadedData) => {
            syncDataRefs(loadedData);
            state.tab = "hotspots";
            state.index = 0;
            refreshAll();
            showToast("✅ Đã nạp " + loadedData.meta.slug + ".html!");
          }
        });
        return;
      }
      window.location.href = targetSlug + ".html";
    }, { signal: sig });

    HELPERS.installDialogLightDismissFallback();
    refreshAll();
    if (DATA.meta.is_embedded_lite) {
      void tryUpgradeToFullBundle(false);
    }
  };

  if (window.CCBA_BUNDLE_AUDIT) {
    window.CCBA_mountBundleInspector(window.CCBA_BUNDLE_AUDIT, {});
  }
})();
"""


def _render_ide_nav_modal_html() -> str:
    """Render shared accessible `<dialog closedby="any">` + `.sr-only` HTML file input."""
    return """<input id="fullHtmlFileInput" class="sr-only" type="file" accept=".html,text/html" />
<dialog id="ideNavModal" class="ide-nav-modal" closedby="any" aria-labelledby="ideNavTitle">
  <h1 id="ideNavTitle" class="dlg-title">Mở tệp đối soát đầy đủ</h1>
  <p id="ideNavDesc" class="dlg-desc"></p>
  <div class="ide-action-stack">
    <div id="ideLoadFileCard" class="ide-action-card">
      <div>
        <strong>Cách 1 — Nạp trực tiếp vào tab Preview hiện tại</strong>
        <div style="font-size:12px;color:#94a3b8;">Chọn tệp <code>.html</code> trong thư mục <code>.md/reports/visual_audit_v25/</code></div>
      </div>
      <button id="ideLoadHtmlBtn" class="active" type="button">📂 Chọn nạp tệp .html</button>
    </div>
    <div class="ide-action-card">
      <div>
        <strong>Cách 2 — Mở nhanh trong IDE (Ctrl+P)</strong>
        <div><code id="ideTargetRelPath">.md/reports/visual_audit_v25/index.html</code></div>
      </div>
      <span class="copy-wrap">
        <button id="ideCopyPathBtn" type="button">📋 Copy đường dẫn Ctrl+P</button>
        <span id="ideCopyPathTip" class="copy-tip" role="status"></span>
      </span>
    </div>
    <div class="ide-action-card">
      <div>
        <strong>Cách 3 — Mở toàn bộ 10 mẫu trên Chrome / Edge</strong>
        <div><code id="ideTargetUrl">http://127.0.0.1:8765/index.html</code></div>
      </div>
      <span class="copy-wrap">
        <button id="ideCopyUrlBtn" type="button">📋 Copy URL trình duyệt</button>
        <span id="ideCopyUrlTip" class="copy-tip" role="status"></span>
      </span>
    </div>
  </div>
  <div style="display:flex;justify-content:flex-end;">
    <button id="ideCloseNavBtn" type="button">Đóng</button>
  </div>
</dialog>"""


def _render_inspector_shell_html(
    bundle_slug: str,
    all_samples: list[dict[str, Any]],
    *,
    has_raw_scan: bool,
    all_clean: bool,
    hidden: bool = False,
) -> str:
    """Render the shared Bundle Inspector DOM shell used by `<slug>.html` and `index.html`."""
    badge_cls = "ok" if all_clean else "warn"
    badge_txt = "DOM AUDIT CLEAN" if all_clean else "CHECK HOTSPOTS"
    options_html = "".join(
        f'<option value="{html.escape(s["slug"])}"'
        f"{' selected' if s['slug'] == bundle_slug else ''}>"
        f"{html.escape(s['group_short'])} — {html.escape(s['slug'])}</option>"
        for s in all_samples
    )
    hidden_attr = " hidden" if hidden else ""
    scan_hidden = "" if has_raw_scan else " hidden"
    return f"""<div id="inspectorView" class="inspector-root"{hidden_attr}>
<header class="inspector-header">
  <div class="brand">
    <button id="navBackLink" class="nav-back" type="button" title="Quay lại màn hình chính danh sách 10 tài liệu mẫu (Alt + ←)">⬅ Quay lại Trang chính (10 mẫu)</button>
    <select id="bundleSwitcher" aria-label="Chuyển nhanh văn bản mẫu">{options_html}</select>
    <span id="auditCleanBadge" class="badge {badge_cls}">{badge_txt}</span>
    <span id="liteModeBadge" class="pill lite" hidden>Mở nhanh Điểm nóng</span>
    <span id="verdictCounter" class="pill">Đã duyệt: 0 Đạt | 0 Lỗi 🚩</span>
    <span id="toastMsg" class="toast" role="status" aria-live="polite"></span>
  </div>
  <div class="actions">
    <button id="applyAiAuditBtn" class="ai-btn" type="button" hidden>🤖 Nạp Kết quả AI Rà soát 1-1</button>
    <button id="loadFullBundleBtn" type="button" hidden>📂 Nạp đủ 100% trang &amp; mục</button>
    <button id="toggleRawBtn" type="button">Xem Raw Markdown</button>
    <button id="exportJsonBtn" type="button">Export Punchlist (.json)</button>
    <button id="exportMdBtn" type="button">Export Punchlist (.md)</button>
  </div>
</header>
<div id="tabBar" class="tablist" role="tablist" aria-label="Ngăn kéo dữ liệu tri thức OKF v2.5"></div>
<div class="workspace">
  <section class="left-pane" aria-label="Khung đối chiếu PDF gốc">
    <div class="pdf-toolbar">
      <button id="toggleSyncBtn" type="button" class="active">Chỉ trang PDF khớp</button>
      <button id="toggleTrackBtn" type="button"{scan_hidden}>Đổi sang: Raw Scan Công báo</button>
      <label>Thu phóng:
        <select id="zoomSelect">
          <option value="100">100%</option>
          <option value="130">130%</option>
          <option value="165">165%</option>
        </select>
      </label>
      <select id="pageSelect" aria-label="Nhảy tới trang PDF"></select>
      <span id="pdfSyncNote" style="color:#93c5fd;font-weight:600;"></span>
    </div>
    <div id="pdfScroll" class="pdf-scroll"></div>
  </section>
  <section class="right-pane" aria-label="Khung dữ liệu tri thức đã bóc tách">
    <aside class="item-sidebar">
      <div class="sidebar-filter">
        <input id="searchBox" type="search" placeholder="Tìm mã mục, bảng, hình, từ khóa..." />
        <select id="statusFilter" aria-label="Lọc theo trạng thái chấm">
          <option value="all">Tất cả trạng thái</option>
          <option value="unreviewed">Chưa chấm</option>
          <option value="flagged">🚩 Đã gắn cờ lỗi</option>
          <option value="passed">✅ Đã chấm đạt</option>
        </select>
      </div>
      <div id="itemList" class="item-list"></div>
    </aside>
    <main class="content-col">
      <div class="verdict-bar">
        <button id="passBtn" class="pass-btn" type="button">✅ Đạt (Pass)</button>
        <button id="flagBtn" class="flag-btn" type="button">🚩 Báo lỗi (Flag)</button>
        <select id="defectCategory" aria-label="Phân loại lỗi mắt thường">
          <option value="katex_math">Gãy ký hiệu / công thức KaTeX</option>
          <option value="table_grid">Trượt cột / gộp ô / mất đơn vị Bảng 2D</option>
          <option value="dropped_text">Rớt chữ / rớt chú thích quy phạm</option>
          <option value="clause_slice">Sai ranh giới Điều/Mục hoặc lệch trang PDF</option>
          <option value="figure_sketch">Lỗi ảnh sơ đồ / phác họa ô bảng</option>
          <option value="template_form">Lỗi biểu mẫu / frontmatter</option>
          <option value="source_defect">Bản gốc PDF/Scan mờ (bất khả kháng)</option>
          <option value="other">Khác</option>
        </select>
        <input id="defectNote" type="text" placeholder="Ghi chú chi tiết lỗi mắt thường phát hiện..." />
      </div>
      <div id="contentScroll" class="content-scroll"></div>
    </main>
  </section>
</div>
<dialog id="exportModal" class="export-modal" closedby="any" aria-labelledby="exportModalTitle">
  <h1 id="exportModalTitle" class="dlg-title">Biên bản Punchlist</h1>
  <textarea id="exportTextarea" readonly></textarea>
  <div style="display:flex;gap:8px;justify-content:flex-end;align-items:center;">
    <span class="copy-wrap">
      <button id="copyExportBtn" class="active" type="button">📋 Copy vào Clipboard</button>
      <span id="copyExportTip" class="copy-tip" role="status"></span>
    </span>
    <button id="closeExportBtn" type="button">Đóng</button>
  </div>
</dialog>
</div>"""


def build_bundle_inspector_html(
    bundle_slug: str,
    safe_inline_payload: str,
    all_samples: list[dict[str, Any]],
    has_raw_scan: bool,
    all_clean: bool,
) -> str:
    """Assemble the 100% self-contained HTML document for a single bundle inspector."""
    shell_html = _render_inspector_shell_html(
        bundle_slug,
        all_samples,
        has_raw_scan=has_raw_scan,
        all_clean=all_clean,
        hidden=False,
    )
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<meta http-equiv="Content-Security-Policy" content="{CSP_CONTENT}" />
<title>OKF v2.5 Visual Audit — {html.escape(bundle_slug)}</title>
<style>
  body {{ margin: 0; font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #e2e8f0; }}
{BUNDLE_INSPECTOR_CSS}
</style>
</head>
<body>
{shell_html}
{_render_ide_nav_modal_html()}
<script>{SHARED_HELPERS_JS}</script>
<script>window.CCBA_BUNDLE_AUDIT = {safe_inline_payload};</script>
<script>{BUNDLE_INSPECTOR_JS}</script>
</body>
</html>
"""


PORTAL_INDEX_JS = """
(function() {
  "use strict";
  const PORTAL = window.CCBA_PORTAL_INDEX;
  const HELPERS = window.CCBA_AUDIT_HELPERS;
  const EMBEDDED = PORTAL.embedded_bundles || {};
  const hydratedCache = {};

  function showPortalToast(text) {
    const el = document.getElementById("portalToast");
    if (!el) return;
    el.textContent = text;
    if (typeof document.ariaNotify === "function") {
      try { document.ariaNotify(text); } catch (_e) { /* progressive enhancement */ }
    }
    window.setTimeout(() => { if (el.textContent === text) el.textContent = ""; }, 4200);
  }

  function readAllVerdicts() {
    const merged = {};
    for (const b of PORTAL.bundles) {
      const map = HELPERS.storageGetJson("ccba_okf_v25_audit::" + b.slug);
      if (map && Object.keys(map).length > 0) merged[b.slug] = map;
    }
    return merged;
  }

  function refreshProgressBadges() {
    const merged = readAllVerdicts();
    let totalPass = 0;
    let totalFlag = 0;
    for (const b of PORTAL.bundles) {
      const map = merged[b.slug] || {};
      const vals = Object.values(map);
      const p = vals.filter((v) => v.status === "passed").length;
      const f = vals.filter((v) => v.status === "flagged").length;
      totalPass += p;
      totalFlag += f;
      const cell = document.getElementById("prog-" + b.slug);
      if (cell) cell.textContent = p + " ✅ | " + f + " 🚩";
    }
    const hdr = document.getElementById("globalStats");
    if (hdr) {
      const prefix = HELPERS.IS_IDE_WEBVIEW
        ? "Chế độ IDE Preview (Bấm vào bất kỳ mẫu nào bên dưới để mở đối soát trực tiếp ngay trong cửa sổ này) — "
        : "";
      hdr.textContent = prefix + "Tổng tiến độ đã chấm: " + totalPass + " mục Đạt ✅ | " + totalFlag + " mục Báo lỗi 🚩";
    }
  }

  function openBundleInPortal(slug) {
    const dash = document.getElementById("portalDashboardView");
    const insp = document.getElementById("inspectorView");
    const bundleData = hydratedCache[slug] || EMBEDDED[slug];
    if (!bundleData || !dash || !insp || typeof window.CCBA_mountBundleInspector !== "function") {
      HELPERS.openIdeNavHelpModal(slug + ".html", {});
      return;
    }
    dash.hidden = true;
    insp.hidden = false;
    window.scrollTo(0, 0);
    window.CCBA_mountBundleInspector(bundleData, {
      onBackToPortal: () => {
        insp.hidden = true;
        dash.hidden = false;
        refreshProgressBadges();
      },
      onSwitchBundle: (nextSlug) => {
        openBundleInPortal(nextSlug);
      },
      onVerdictsChanged: () => {
        refreshProgressBadges();
      },
      onFullBundleHydrated: (hydratedSlug, fullData) => {
        hydratedCache[hydratedSlug] = fullData;
      }
    });
  }

  for (const btn of document.querySelectorAll("button.bundle-link[data-slug], button.open-btn[data-slug]")) {
    btn.addEventListener("click", (ev) => {
      const slug = btn.getAttribute("data-slug");
      if (!slug) return;
      if (HELPERS.IS_IDE_WEBVIEW || ev.altKey) {
        openBundleInPortal(slug);
        return;
      }
      if (ev.ctrlKey || ev.metaKey) {
        window.open(slug + ".html", "_blank", "noopener");
        return;
      }
      window.location.href = slug + ".html";
    });
    btn.addEventListener("auxclick", (ev) => {
      if (ev.button !== 1 || HELPERS.IS_IDE_WEBVIEW) return;
      const slug = btn.getAttribute("data-slug");
      if (slug) window.open(slug + ".html", "_blank", "noopener");
    });
  }

  function showExportModal(name, text, mime) {
    if (!HELPERS.IS_IDE_WEBVIEW) {
      try {
        const blob = new Blob([text], { type: mime });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = name;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch (_e) {
        /* handled by dialog */
      }
    }
    const dlg = document.getElementById("portalModal");
    const area = document.getElementById("portalTextarea");
    const titleEl = document.getElementById("portalModalTitle");
    if (dlg && area) {
      if (titleEl) titleEl.textContent = "Biên bản Tổng hợp Punchlist — " + name;
      area.value = text;
      HELPERS.safeOpenModal(dlg);
    }
  }

  document.getElementById("exportAllJson").addEventListener("click", () => {
    const merged = readAllVerdicts();
    const flagged = [];
    for (const [slug, map] of Object.entries(merged)) {
      for (const v of Object.values(map)) {
        if (v.status === "flagged") flagged.push(Object.assign({ bundle: slug }, v));
      }
    }
    const out = {
      schema: "okf_v25_visual_audit_punchlist_v1",
      exported_at: new Date().toISOString(),
      flagged_total: flagged.length,
      flagged_items: flagged,
      bundles: merged
    };
    showExportModal("visual_audit_punchlist_v25.json", JSON.stringify(out, null, 2), "application/json");
  });

  document.getElementById("exportAllMd").addEventListener("click", () => {
    const merged = readAllVerdicts();
    const lines = ["# Biên Bản Tổng Hợp Kiểm Định Mắt Thường OKF v2.5 (4 Nhóm Mẫu Phân Tầng)", ""];
    let count = 0;
    for (const [slug, map] of Object.entries(merged)) {
      const flagged = Object.values(map).filter((v) => v.status === "flagged");
      if (!flagged.length) continue;
      lines.push("## `" + slug + "` (" + flagged.length + " mục gắn cờ 🚩)", "");
      for (const f of flagged) {
        count += 1;
        lines.push("- **[" + (f.category || "other") + "]** `" + f.item_id + "` (" + f.title + ") — Tệp: `" + (f.source_file || "N/A") + "`, Trang PDF: `" + (f.primary_pages || []).join(",") + "` → " + (f.note || "_(Không ghi chú)_"));
      }
      lines.push("");
    }
    if (count === 0) lines.push("_(Chưa có mục nào bị gắn cờ 🚩 Báo lỗi)_");
    showExportModal("visual_audit_punchlist_v25.md", lines.join("\\n"), "text/markdown;charset=utf-8");
  });

  document.getElementById("copyPortalBtn").addEventListener("click", (ev) => {
    const area = document.getElementById("portalTextarea");
    const tip = document.getElementById("copyPortalTip");
    if (!area) return;
    void HELPERS.copyWithStatus(area.value, ev.currentTarget, tip, "✅ Đã copy vào Clipboard!");
  });

  document.getElementById("closePortalBtn").addEventListener("click", () => {
    HELPERS.safeCloseModal(document.getElementById("portalModal"));
  });

  const applyAllAiBtn = document.getElementById("applyAllAiBtn");
  const autoPlBundles = PORTAL.auto_punchlist && typeof PORTAL.auto_punchlist === "object"
    ? PORTAL.auto_punchlist.bundles
    : null;
  if (applyAllAiBtn && autoPlBundles && typeof autoPlBundles === "object") {
    let totalAi = 0;
    let totalAiFlags = 0;
    for (const bMap of Object.values(autoPlBundles)) {
      if (!bMap || typeof bMap !== "object") continue;
      for (const v of Object.values(bMap)) {
        if (!v || typeof v !== "object") continue;
        totalAi += 1;
        if (v.status === "flagged") totalAiFlags += 1;
      }
    }
    if (totalAi > 0) {
      applyAllAiBtn.hidden = false;
      applyAllAiBtn.textContent = "🤖 Nạp Kết quả AI Rà soát 1-1 (" + totalAi + " mục | " + totalAiFlags + " 🚩)";
      applyAllAiBtn.addEventListener("click", () => {
        let addedTotal = 0;
        let preservedTotal = 0;
        for (const [slug, incomingMap] of Object.entries(autoPlBundles)) {
          if (!incomingMap || typeof incomingMap !== "object") continue;
          const existing = HELPERS.storageGetJson("ccba_okf_v25_audit::" + slug);
          const res = HELPERS.mergeVerdictMapNonDestructive(slug, existing, incomingMap);
          HELPERS.storageSetJson("ccba_okf_v25_audit::" + slug, res.merged);
          addedTotal += res.addedOrUpdated;
          preservedTotal += res.preservedHuman;
        }
        refreshProgressBadges();
        showPortalToast(
          "✅ Đã nạp " + addedTotal + " mục AI trên 10 mẫu (bảo toàn " + preservedTotal + " mục chấm tay)"
        );
      });
    }
  }

  const importBtn = document.getElementById("importJsonBtn");
  const importInput = document.getElementById("importJsonInput");
  if (importBtn && importInput) {
    importBtn.addEventListener("click", () => {
      importInput.value = "";
      importInput.click();
    });
    importInput.addEventListener("change", (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.addEventListener("load", () => {
        try {
          const data = JSON.parse(String(reader.result || "{}"));
          let importedCount = 0;
          let preservedCount = 0;
          if (data.bundles && typeof data.bundles === "object") {
            for (const [slug, map] of Object.entries(data.bundles)) {
              if (map && typeof map === "object") {
                const existing = HELPERS.storageGetJson("ccba_okf_v25_audit::" + slug);
                const res = HELPERS.mergeVerdictMapNonDestructive(slug, existing, map);
                importedCount += res.addedOrUpdated;
                preservedCount += res.preservedHuman;
                HELPERS.storageSetJson("ccba_okf_v25_audit::" + slug, res.merged);
              }
            }
          } else if (data.bundle && data.verdicts && typeof data.verdicts === "object") {
            const slug = String(data.bundle);
            const existing = HELPERS.storageGetJson("ccba_okf_v25_audit::" + slug);
            const res = HELPERS.mergeVerdictMapNonDestructive(slug, existing, data.verdicts);
            importedCount = res.addedOrUpdated;
            preservedCount = res.preservedHuman;
            HELPERS.storageSetJson("ccba_okf_v25_audit::" + slug, res.merged);
          } else {
            showPortalToast("⚠️ Tệp JSON không đúng định dạng Punchlist OKF v2.5");
            return;
          }
          refreshProgressBadges();
          showPortalToast(
            "✅ Đã gộp " + importedCount + " mục từ " + file.name + " (bảo toàn " + preservedCount + " mục chấm tay)"
          );
        } catch (_err) {
          showPortalToast("⚠️ Không đọc được tệp JSON đã chọn");
        }
      });
      reader.readAsText(file, "utf-8");
    });
  }

  const browserBtn = document.getElementById("openBrowserHelpBtn");
  if (browserBtn) {
    browserBtn.addEventListener("click", () => {
      HELPERS.openIdeNavHelpModal("index.html", {
        title: "Mở Cổng Kiểm Định 10 Mẫu trên Chrome / Edge (127.0.0.1:8765)",
        description: "Máy chủ chỉ đọc cục bộ chạy trên loopback 127.0.0.1:8765 giúp duyệt toàn bộ 100% trang PDF của cả 10 mẫu và gộp chung localStorage:"
      });
    });
  }

  HELPERS.installDialogLightDismissFallback();
  refreshProgressBadges();
})();
"""


def build_portal_index_html(
    portal_payload_json: str, bundles_summary: list[dict[str, Any]]
) -> str:
    """Assemble the central 4-Group Stratified Sample Portal index HTML with embedded SPA Inspector."""
    groups: dict[str, list[dict[str, Any]]] = {}
    for item in bundles_summary:
        groups.setdefault(item["group_title"], []).append(item)

    sections: list[str] = []
    for g_title, rows in groups.items():
        cards = []
        for b in rows:
            esc_slug = html.escape(b["slug"])
            scan_tag = (
                f'<span class="tag scan">+ Raw Scan ({b["raw_scan_pages"]} tr.)</span>'
                if b["raw_scan_pages"] > 0
                else ""
            )
            hs_preview = ", ".join(h["badge"] for h in b["top_hotspots"][:4])
            cards.append(
                f"""<tr>
  <td><button type="button" class="bundle-link" data-slug="{esc_slug}"><code>{esc_slug}.html</code></button><div class="sub">{html.escape(b["rationale"])}</div></td>
  <td><span class="tag">{html.escape(b["pdf_origin"])}</span><div class="sub">{b["primary_pages"]} trang PDF {scan_tag}</div></td>
  <td>{b["clauses_count"]} mục | {b["tables_count"]} bảng | {b["figures_count"]} hình | {b["templates_count"]} mẫu | {b["annexes_count"]} PL</td>
  <td><strong>{b["hotspots_count"]}</strong> điểm nóng<div class="sub">{html.escape(hs_preview)}</div></td>
  <td id="prog-{esc_slug}" class="prog">0 ✅ | 0 🚩</td>
  <td><button type="button" class="open-btn" data-slug="{esc_slug}">Mở đối soát →</button></td>
</tr>"""
            )
        sections.append(
            f"""<section class="group-box">
  <h2>{html.escape(g_title)}</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>Bundle mẫu &amp; Mục đích kiểm chứng</th><th>Nguồn gốc PDF</th><th>Quy mô Tri thức v2.5</th><th>Auto-Hotspots gợi ý</th><th>Tiến độ chấm</th><th>Thao tác</th></tr></thead>
      <tbody>{"".join(cards)}</tbody>
    </table>
  </div>
</section>"""
        )

    first_slug = bundles_summary[0]["slug"] if bundles_summary else ""
    inspector_shell = _render_inspector_shell_html(
        first_slug,
        bundles_summary,
        has_raw_scan=False,
        all_clean=True,
        hidden=True,
    )

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<meta http-equiv="Content-Security-Policy" content="{CSP_CONTENT}" />
<title>Cổng Kiểm Định Trực Quan Mắt Thường OKF v2.5 — 4 Nhóm Mẫu Phân Tầng</title>
<style>
  body {{ margin: 0; font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #e2e8f0; }}
  .portal-dashboard {{ padding-bottom: 40px; min-height: 100vh; }}
  .portal-dashboard[hidden] {{ display: none; }}
  .portal-header {{ padding: 18px 28px; background: #1e293b; border-bottom: 1px solid #334155; display: flex; flex-wrap: wrap; gap: 14px; align-items: center; justify-content: space-between; }}
  .portal-header h1 {{ margin: 0; font-size: 20px; }}
  .sub-hdr {{ color: #94a3b8; font-size: 13px; margin-top: 4px; }}
  .toolbar {{ display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }}
  .toolbar button {{ background: #2563eb; color: #fff; border: 1px solid #60a5fa; padding: 7px 13px; border-radius: 6px; font-size: 13px; font-weight: 600; cursor: pointer; }}
  .toolbar button.secondary-btn {{ background: #0f172a; border-color: #475569; }}
  .toolbar button:hover {{ border-color: #93c5fd; }}
  .portal-main {{ max-width: 1440px; margin: 20px auto; padding: 0 24px; }}
  .group-box {{ margin-bottom: 24px; background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 14px 18px; }}
  .group-box h2 {{ margin: 0 0 12px 0; font-size: 16px; color: #93c5fd; }}
  .table-wrap {{ overflow-x: auto; }}
  .portal-main table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  .portal-main th, .portal-main td {{ padding: 10px 10px; border-bottom: 1px solid #334155; text-align: left; vertical-align: middle; }}
  .portal-main th {{ color: #cbd5e1; background: #0f172a; font-weight: 700; }}
  .sub {{ font-size: 11.5px; color: #94a3b8; margin-top: 3px; }}
  .tag {{ display: inline-block; background: #0f172a; border: 1px solid #475569; padding: 2px 7px; border-radius: 999px; font-size: 11px; }}
  .tag.scan {{ border-color: #f59e0b; color: #fde68a; margin-left: 4px; }}
  button.bundle-link {{
    background: transparent; border: none; padding: 0; text-align: left;
    color: #60a5fa; font-size: 14px; font-weight: 700; cursor: pointer;
  }}
  button.bundle-link:hover {{ text-decoration: underline; }}
  button.open-btn {{
    display: inline-block; background: #1d4ed8; color: #fff; border: 1px solid #3b82f6;
    padding: 6px 11px; border-radius: 6px; font-weight: 600; font-size: 12.5px;
    white-space: nowrap; cursor: pointer;
  }}
  button.open-btn:hover {{ background: #2563eb; border-color: #93c5fd; }}
  button.open-btn:active {{ transform: translateY(1px); }}
  td.prog {{ font-weight: 700; color: #86efac; white-space: nowrap; }}
{BUNDLE_INSPECTOR_CSS}
</style>
</head>
<body>
<div id="portalDashboardView" class="portal-dashboard">
<header class="portal-header">
  <div>
    <h1>Cổng Kiểm Định Trực Quan Bằng Mắt Thường OKF v2.5 (4 Nhóm / 10 Bundle Mẫu Tự Chứa)</h1>
    <div id="globalStats" class="sub-hdr">Đang tải tiến độ duyệt...</div>
    <div id="portalToast" class="toast" role="status" aria-live="polite"></div>
  </div>
  <div class="toolbar">
    <button id="applyAllAiBtn" class="ai-portal-btn" type="button" hidden>🤖 Nạp Kết quả AI Rà soát 1-1</button>
    <button id="exportAllJson" type="button">Export Tổng Hợp Punchlist (.json)</button>
    <button id="exportAllMd" type="button">Export Tổng Hợp Punchlist (.md)</button>
    <button id="importJsonBtn" class="secondary-btn" type="button">Import / Gộp Punchlist (.json)</button>
    <input id="importJsonInput" class="sr-only" type="file" accept=".json,application/json" />
    <button id="openBrowserHelpBtn" class="secondary-btn" type="button">🌐 Mở trên Trình duyệt (127.0.0.1:8765)</button>
  </div>
</header>
<main class="portal-main">{"".join(sections)}</main>
</div>
{inspector_shell}
<dialog id="portalModal" class="export-modal" closedby="any" aria-labelledby="portalModalTitle">
  <h1 id="portalModalTitle" class="dlg-title">Biên bản Tổng hợp Punchlist</h1>
  <textarea id="portalTextarea" readonly></textarea>
  <div style="display:flex;gap:8px;justify-content:flex-end;align-items:center;">
    <span class="copy-wrap">
      <button id="copyPortalBtn" class="active" type="button">📋 Copy vào Clipboard</button>
      <span id="copyPortalTip" class="copy-tip" role="status"></span>
    </span>
    <button id="closePortalBtn" type="button">Đóng</button>
  </div>
</dialog>
{_render_ide_nav_modal_html()}
<script>{SHARED_HELPERS_JS}</script>
<script>window.CCBA_PORTAL_INDEX = {portal_payload_json};</script>
<script>{BUNDLE_INSPECTOR_JS}</script>
<script>{PORTAL_INDEX_JS}</script>
</body>
</html>
"""
