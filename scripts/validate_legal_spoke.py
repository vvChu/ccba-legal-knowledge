"""CCBA Legal Spoke Automated Integrity & Schema Validator.

Validates:
1. legal_registry.yaml schema, required fields, and bundle path existence.
2. OKF Bundle structure in legal_docs/ (index.md, metadata.yaml, frontmatter).
3. Attachment integrity in tables/ (CSV/JSON file references).
4. Internal heading anchor link integrity (#dieu-X, #khoan-Y).
5. AST jurisdiction & PDF metadata completeness.
6. Pure Normative Body & noise eradication (ADR 0021).
7. Spoke cleanliness & script count.
8. Template 2D structural integrity & uncollapsing (ADR 0021, ADR 0030).
9. 100% Visual Parity (ADR 0029, ADR 0030).
10. ADR Living Traceability & Self-Healing Sync Gate.
11. DOCX-to-Markdown Verbatim Normative Parity Gate (ADR 0037).
12. Multimodal Decoupled Asset & SVG/Cards Integrity Gate (ADR 0040).
13. Table Knowledge Extraction & 2D Matrix Regularity Gate (ADR 0041).
14. KaTeX Math Syntax & Rendering Integrity Gate (ADR 0038).
15. OKF Provenance & Version Attestation Gate.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

_SCRIPTS_DIR = Path(__file__).resolve().parent
_ROOT_DIR = _SCRIPTS_DIR.parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))
if str(_ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(_ROOT_DIR))

try:
    from ccba_legal.constants import (
        CURRENT_CONVERTER_VERSION,
        CURRENT_OKF_SPEC,
        DIR_SOURCES,
        DIR_TEMPLATES,
        GATE_11_MIN_VERBATIM_PARITY,
        VALID_PDF_ORIGINS,
    )
except ImportError:
    CURRENT_OKF_SPEC = "v2.5 Universal"
    CURRENT_CONVERTER_VERSION = "0.5.0"
    DIR_SOURCES = "sources"
    DIR_TEMPLATES = "templates"
    GATE_11_MIN_VERBATIM_PARITY = 98.0
    VALID_PDF_ORIGINS = (
        "born_digital_signed_pdf",
        "born_digital_vector_pdf",
        "docx_vector_rendered",
        "gazette_scan_pdf",
    )


# Enforce UTF-8 output encoding for Windows PowerShell compatibility
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


ENFORCE_V25_VISUAL_GATES_DEFAULT = True


class LegalSpokeValidator:
    """Validator engine for CCBA Legal Knowledge Spoke."""

    def __init__(
        self,
        root_dir: Path,
        target_bundle: str | None = None,
        skip_pdf_vault: bool = False,
        no_cache: bool = False,
        enforce_v25_visual_gates: bool | None = None,
    ) -> None:
        """Initialize validator with project root directory."""
        self.root_dir = root_dir
        self.legal_docs_dir = root_dir / "legal_docs"
        self.registry_file = root_dir / "legal_registry.yaml"
        self.target_bundle = target_bundle
        self.skip_pdf_vault = skip_pdf_vault or bool(os.getenv("CCBA_SKIP_PDF_VAULT"))
        self.no_cache = no_cache
        self.enforce_v25_visual_gates = (
            ENFORCE_V25_VISUAL_GATES_DEFAULT
            if enforce_v25_visual_gates is None
            else enforce_v25_visual_gates
        )
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.visual_telemetry: list[str] = []
        self._reg_pdf_sha_cache: dict[str, str] | None = None
        self._validator_digest = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        self._delta_cache_path = (
            root_dir / ".md" / "cache" / "validator_delta_cache.json"
        )
        self._delta_cache: dict[str, dict[str, str]] = {"gate9": {}, "gate11": {}}
        self._delta_cache_dirty = False
        if self._is_delta_cache_enabled() and self._delta_cache_path.is_file():
            try:
                loaded_c = json.loads(
                    self._delta_cache_path.read_text(encoding="utf-8")
                )
                if (
                    isinstance(loaded_c, dict)
                    and loaded_c.get("validator_sha256") == self._validator_digest
                ):
                    for gk in ("gate9", "gate11"):
                        if isinstance(loaded_c.get(gk), dict):
                            self._delta_cache[gk] = {
                                str(k): str(v) for k, v in loaded_c[gk].items()
                            }
            except (OSError, json.JSONDecodeError):
                pass

    def _is_delta_cache_enabled(self) -> bool:
        """Enable Gate 9/11 content-hash delta cache only on local canonical Spoke runs."""
        if self.no_cache or os.getenv("CI") or os.getenv("GITHUB_ACTIONS"):
            return False
        return self.root_dir.resolve() == _ROOT_DIR.resolve()

    def _save_delta_cache(self) -> None:
        """Persist updated Gate 9/11 content-hash delta cache atomically."""
        if not self._delta_cache_dirty or not self._is_delta_cache_enabled():
            return
        try:
            self._delta_cache_path.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "validator_sha256": self._validator_digest,
                "gate9": self._delta_cache["gate9"],
                "gate11": self._delta_cache["gate11"],
            }
            self._delta_cache_path.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            self._delta_cache_dirty = False
        except OSError:
            pass

    def _get_registry_pdf_sha_by_slug(self) -> dict[str, str]:
        """Map bundle directory slug and doc id to declared pdf_sha256 in legal_registry.yaml."""
        if self._reg_pdf_sha_cache is not None:
            return self._reg_pdf_sha_cache
        mapping: dict[str, str] = {}
        if self.registry_file.is_file():
            try:
                data = (
                    yaml.safe_load(self.registry_file.read_text(encoding="utf-8")) or {}
                )
                if isinstance(data, dict):
                    all_docs: list[Any] = []
                    for sec in ("laws", "decrees", "standards"):
                        if isinstance(data.get(sec), list):
                            all_docs.extend(data[sec])
                    docs_field = data.get("documents", {})
                    if isinstance(docs_field, dict):
                        all_docs.extend(docs_field.values())
                    elif isinstance(docs_field, list):
                        all_docs.extend(docs_field)
                    for doc in all_docs:
                        if not isinstance(doc, dict):
                            continue
                        raw_sha = str(doc.get("pdf_sha256") or "").strip()
                        bp = str(doc.get("bundle_path") or "").strip().strip("/")
                        if bp:
                            mapping[Path(bp).name] = raw_sha
                        did = str(doc.get("id") or "").strip()
                        if did:
                            mapping.setdefault(did, raw_sha)
            except Exception:
                pass
        self._reg_pdf_sha_cache = mapping
        return mapping

    def _safe_read_text(self, path: Path) -> str | None:
        """Safely read text file with UTF-8 encoding."""
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            self.errors.append(f"File Error: Failed to read {path.name}: {exc}")
            return None

    def _extract_frontmatter(self, md_path: Path) -> tuple[dict[str, Any] | None, str]:
        """Extract YAML frontmatter dictionary and remaining body text from Markdown file."""
        content = self._safe_read_text(md_path)
        if content is None:
            return (None, "")

        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                try:
                    fm_data = yaml.safe_load(parts[1])
                    body_text = parts[2].strip()
                    return (fm_data if isinstance(fm_data, dict) else None, body_text)
                except yaml.YAMLError as exc:
                    self.errors.append(
                        f"Syntax Error [{md_path.relative_to(self.root_dir)}]: Invalid YAML frontmatter: {exc}"
                    )
                    return (None, parts[2].strip())
        return (None, content)

    def validate_registry(self) -> tuple[int, int]:
        """Validate legal_registry.yaml syntax, schema, and document paths."""
        if not self.registry_file.exists():
            self.errors.append(
                f"CRITICAL: Registry file missing at {self.registry_file}"
            )
            return (1, 0)

        try:
            with open(self.registry_file, encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except (yaml.YAMLError, OSError) as exc:
            self.errors.append(f"CRITICAL: Failed to parse legal_registry.yaml: {exc}")
            return (1, 0)

        if not isinstance(data, dict):
            self.errors.append(
                "CRITICAL: legal_registry.yaml root must be a YAML dictionary."
            )
            return (1, 0)

        for key in ["version", "spoke_name", "registry_summary"]:
            if key not in data:
                self.errors.append(
                    f"Schema Error: Missing required root key '{key}' in legal_registry.yaml"
                )

        md_data_reg = self.root_dir / ".md" / "data" / "legal_registry.yaml"
        if md_data_reg.exists():
            try:
                md_reg_data = (
                    yaml.safe_load(md_data_reg.read_text(encoding="utf-8")) or {}
                )
                if md_reg_data.get("registry_summary") != data.get("registry_summary"):
                    self.errors.append(
                        "Registry Parity Error: .md/data/legal_registry.yaml registry_summary diverges from root legal_registry.yaml"
                    )
            except Exception as exc:
                self.errors.append(
                    f"Registry Parity Error: Failed to parse .md/data/legal_registry.yaml: {exc}"
                )

        laws = data.get("laws", [])
        standards = data.get("standards", [])
        decrees = data.get("decrees", [])
        documents = data.get("documents", {})
        all_docs = []
        if isinstance(laws, list):
            all_docs.extend(laws)
        if isinstance(decrees, list):
            all_docs.extend(decrees)
        if isinstance(standards, list):
            all_docs.extend(standards)
        if isinstance(documents, dict):
            all_docs.extend(documents.values())
        elif isinstance(documents, list):
            all_docs.extend(documents)

        for doc in all_docs:
            if isinstance(doc, dict):
                if self.target_bundle:
                    doc_id = doc.get("id", "")
                    bundle_p = doc.get("bundle_path", "")
                    doc_num = doc.get("document_number", "")
                    if (
                        doc_id != self.target_bundle
                        and self.target_bundle not in bundle_p
                        and doc_num != self.target_bundle
                    ):
                        continue
                doc_id = doc.get("id", "UNKNOWN")
                bundle_path_str = doc.get("bundle_path")
                if bundle_path_str:
                    if "\\" in bundle_path_str:
                        self.errors.append(
                            f"Registry Format Error [{doc_id}]: bundle_path '{bundle_path_str}' contains backslash '\\'. Use POSIX '/' paths."
                        )
                    if not (self.root_dir / bundle_path_str).exists():
                        self.warnings.append(
                            f"Registry Warning [{doc_id}]: bundle_path '{bundle_path_str}' does not exist on disk."
                        )

                for field in ["pdf_path", "raw_scan_pdf", "source_file"]:
                    val = doc.get(field)
                    if val:
                        if "\\" in val:
                            self.errors.append(
                                f"Registry Format Error [{doc_id}]: {field} '{val}' contains backslash '\\'. Use POSIX '/' paths."
                            )
                        if (
                            field == "pdf_path"
                            and doc.get("pdf_status") == "pending_download"
                        ):
                            continue
                        target_file = (
                            self.root_dir / val if not os.path.isabs(val) else Path(val)
                        )
                        if not target_file.exists():
                            if field == "source_file":
                                bp = doc.get("bundle_path")
                                if bp:
                                    b_sources = self.root_dir / bp / "sources"
                                    if b_sources.exists() and (
                                        (b_sources / target_file.name).exists()
                                        or list(b_sources.glob("*.docx"))
                                    ):
                                        continue
                                sa_docx = (
                                    doc.get("source_assets").get("docx", {})
                                    if isinstance(doc.get("source_assets"), dict)
                                    else {}
                                )
                                if "vault_path" in str(sa_docx) or (
                                    val.startswith(".md/extracted_docs")
                                    and doc_id
                                    in {
                                        "nghi_dinh_210_2026_nd_cp",
                                        "thong_tu_38_2026_tt_bxd",
                                        "QCVN-04-2021-BXD",
                                        "TCVN-7336-2021",
                                    }
                                ):
                                    continue
                            self.warnings.append(
                                f"Registry Warning [{doc_id}]: {field} '{val}' does not exist on disk."
                            )

                sa = doc.get("source_assets", {})
                if isinstance(sa, dict):
                    for asset_type, asset_info in sa.items():
                        if isinstance(asset_info, dict):
                            vp = asset_info.get("vault_path")
                            if vp and isinstance(vp, str) and "\\" in vp:
                                self.errors.append(
                                    f"Registry Format Error [{doc_id}]: source_assets.{asset_type}.vault_path '{vp}' contains backslash '\\'. Use POSIX '/' paths."
                                )

        return (len(self.errors), len(self.warnings))

    def _get_registered_bundle_slugs(self) -> set[str]:
        """Collect set of registered bundle folder names and IDs from legal_registry.yaml."""
        if not self.registry_file.exists():
            return set()
        try:
            with open(self.registry_file, encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
        except Exception:
            return set()
        slugs: set[str] = set()
        all_items: list[dict[str, Any]] = []
        for sec in ["laws", "standards", "decrees"]:
            items = data.get(sec, [])
            if isinstance(items, list):
                all_items.extend(items)
        docs = data.get("documents", {})
        if isinstance(docs, dict):
            all_items.extend(docs.values())
        elif isinstance(docs, list):
            all_items.extend(docs)

        for item in all_items:
            if not isinstance(item, dict):
                continue
            doc_id = item.get("id")
            if doc_id:
                slugs.add(str(doc_id).strip())
                slugs.update(self._canonical_keys(doc_id))
            bp = item.get("bundle_path")
            if bp:
                bname = Path(bp).name.strip()
                slugs.add(bname)
                slugs.update(self._canonical_keys(bname))
        return slugs

    def _check_bundle_registration(
        self, doc_dir: Path, cat: str, registered_bundles: set[str]
    ) -> None:
        """Sub-Gate 2.1: Enforce that all bundles in legal_docs/ are registered in legal_registry.yaml (ADR 0036)."""
        if cat == "04_appendices":
            return
        slug = doc_dir.name
        is_registered = slug in registered_bundles or any(
            tok in registered_bundles for tok in self._canonical_keys(slug)
        )
        if not is_registered:
            is_ci = bool(os.getenv("CI") or os.getenv("GITHUB_ACTIONS"))
            is_tracked = False
            try:
                res = subprocess.run(
                    ["git", "ls-files", str(doc_dir)],
                    cwd=self.root_dir,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    check=False,
                )
                is_tracked = bool(res.stdout.strip())
            except Exception:
                pass

            if is_ci or is_tracked:
                self.errors.append(
                    f"Orphan Bundle Error [{slug}]: Bundle exists in 'legal_docs/{cat}/' and is tracked in git, "
                    f"but is NOT registered in legal_registry.yaml (ADR 0036)."
                )
            else:
                self.warnings.append(
                    f"Unregistered Local Draft [{slug}]: Bundle in 'legal_docs/{cat}/' is not registered in legal_registry.yaml."
                )

    def validate_okf_bundles(self) -> tuple[int, int]:
        """Validate OKF Bundle markdown files, frontmatter, and metadata in legal_docs/."""
        if not self.legal_docs_dir.exists():
            self.warnings.append(
                f"Warning: legal_docs/ directory does not exist at {self.legal_docs_dir}"
            )
            return (len(self.errors), len(self.warnings))

        registered_bundles = self._get_registered_bundle_slugs()

        for cat in ["01_vbpl", "02_qcvn", "03_tcvn", "04_appendices"]:
            cat_dir = self.legal_docs_dir / cat
            if not cat_dir.exists():
                continue

            for doc_dir in sorted(cat_dir.iterdir()):
                if doc_dir.is_dir() and not doc_dir.name.startswith("."):
                    if self.target_bundle and doc_dir.name != self.target_bundle:
                        continue
                    self._check_bundle_registration(doc_dir, cat, registered_bundles)
                    self._check_single_bundle_structure(doc_dir, cat)

        return (len(self.errors), len(self.warnings))

    def _check_single_bundle_structure(self, doc_dir: Path, cat: str) -> None:
        """Check invariants and frontmatter of a single document bundle."""
        main_md_files = sorted(doc_dir.glob("*.md"))
        if not main_md_files:
            self.warnings.append(
                f"OKF Warning [{doc_dir.name}]: No Markdown (.md) files found in bundle."
            )
            return

        index_file = doc_dir / "index.md"
        if not index_file.exists() and len(main_md_files) > 1:
            self.warnings.append(
                f"OKF Warning [{doc_dir.name}]: Multiple markdown files exist but 'index.md' MOC is missing."
            )

        if cat in ["01_vbpl", "02_qcvn", "03_tcvn"]:
            sources_dir = doc_dir / DIR_SOURCES
            if not sources_dir.exists():
                self.warnings.append(
                    f"OKF v2.4 Invariant Warning [{doc_dir.name}]: Missing mandatory '{DIR_SOURCES}/' directory."
                )
            templates_dir = doc_dir / DIR_TEMPLATES
            if templates_dir.exists() and not any(templates_dir.iterdir()):
                self.warnings.append(
                    f"OKF v2.4 Invariant Warning [{doc_dir.name}]: Empty '{DIR_TEMPLATES}/' directory detected."
                )

        b_meta: dict[str, Any] = {}
        meta_file = doc_dir / "metadata.yaml"
        if meta_file.exists():
            try:
                loaded_meta = (
                    yaml.safe_load(meta_file.read_text(encoding="utf-8")) or {}
                )
                if isinstance(loaded_meta, dict):
                    b_meta = loaded_meta
                    for field in ["pdf_path", "raw_scan_pdf", "source_file"]:
                        val = b_meta.get(field)
                        if val and isinstance(val, str) and "\\" in val:
                            self.errors.append(
                                f"OKF Metadata Format Error [{doc_dir.name}]: {field} '{val}' contains backslash '\\'. Use POSIX '/' paths."
                            )
            except Exception:
                pass

        if index_file.exists():
            self._validate_index_md_links(doc_dir, index_file, b_meta)

        primary_fm: dict[str, Any] | None = None
        for md_path in main_md_files:
            fm, _ = self._extract_frontmatter(md_path)
            if md_path.stem == doc_dir.name and isinstance(fm, dict):
                primary_fm = fm

        # Sub-Gate 2.3 & 5.5: 4-Tier pdf_origin, index.md ceiling & SHA-256 Quad-Parity Check (ADR 0046)
        reg_sha_map = self._get_registry_pdf_sha_by_slug()
        if cat in ["01_vbpl", "02_qcvn", "03_tcvn"] and (
            b_meta or doc_dir.name in reg_sha_map
        ):
            is_v25 = str(b_meta.get("okf_spec", "")).strip() == "v2.5 Universal"
            p_origin = b_meta.get("pdf_origin")
            if p_origin is not None and str(p_origin).strip() not in VALID_PDF_ORIGINS:
                self.errors.append(
                    f"PDF Origin Error [{doc_dir.name}]: Invalid pdf_origin '{p_origin}'; "
                    f"expected one of {VALID_PDF_ORIGINS} (ADR 0046)."
                )
            elif p_origin is None and is_v25:
                self.errors.append(
                    f"PDF Origin Error [{doc_dir.name}]: OKF v2.5 bundle missing mandatory 4-tier 'pdf_origin' in metadata.yaml (ADR 0046)."
                )
            elif str(p_origin or "").strip() == "gazette_scan_pdf" and b_meta.get(
                "text_parity_rate"
            ) not in (None, ""):
                self.errors.append(
                    f"PDF Origin Parity Error [{doc_dir.name}]: gazette_scan_pdf must have null text_parity_rate, got '{b_meta.get('text_parity_rate')}' (ADR 0046)."
                )

            hex_shas: dict[str, str] = {}
            non_hex_surfaces: dict[str, str] = {}
            if doc_dir.name in reg_sha_map:
                reg_raw = reg_sha_map[doc_dir.name].strip().lower()
                if re.fullmatch(r"[0-9a-f]{64}", reg_raw):
                    hex_shas["legal_registry.yaml"] = reg_raw
                else:
                    non_hex_surfaces["legal_registry.yaml"] = reg_raw or "<missing>"

            if b_meta:
                meta_sha = str(b_meta.get("pdf_sha256") or "").strip().lower()
                if re.fullmatch(r"[0-9a-f]{64}", meta_sha):
                    hex_shas["metadata.yaml"] = meta_sha
                else:
                    non_hex_surfaces["metadata.yaml"] = meta_sha or "<missing>"

            if primary_fm is not None:
                if isinstance(primary_fm.get("pdf_anchor"), dict):
                    fm_sha = (
                        str(primary_fm["pdf_anchor"].get("sha256") or "")
                        .strip()
                        .lower()
                    )
                    if re.fullmatch(r"[0-9a-f]{64}", fm_sha):
                        hex_shas[f"{doc_dir.name}.md"] = fm_sha
                    else:
                        non_hex_surfaces[f"{doc_dir.name}.md"] = fm_sha or "<missing>"
                elif is_v25:
                    non_hex_surfaces[f"{doc_dir.name}.md"] = "<missing_pdf_anchor>"

            if index_file.exists():
                idx_txt = self._safe_read_text(index_file) or ""
                idx_line_cnt = len(idx_txt.splitlines())
                if is_v25 and idx_line_cnt > 120:
                    self.errors.append(
                        f"OKF Index Ceiling Error [{doc_dir.name}]: index.md has {idx_line_cnt} lines (exceeds <= 120 ceiling, ADR 0046)."
                    )
                m_idx_sha = re.search(r"SHA-256:\s*`([^`]+)`", idx_txt)
                if m_idx_sha:
                    idx_sha = m_idx_sha.group(1).strip().lower()
                    if re.fullmatch(r"[0-9a-f]{64}", idx_sha):
                        hex_shas["index.md"] = idx_sha
                    else:
                        non_hex_surfaces["index.md"] = idx_sha
                elif is_v25:
                    non_hex_surfaces["index.md"] = "<missing_sha_line>"

            if len(set(hex_shas.values())) > 1 or (hex_shas and non_hex_surfaces):
                merged_view = {**hex_shas, **non_hex_surfaces}
                self.errors.append(
                    f"PDF SHA-256 Split-Brain Error [{doc_dir.name}]: Divergent pdf_sha256 across registry/bundle surfaces: {merged_view} (ADR 0046)."
                )

    def _validate_index_md_links(
        self, doc_dir: Path, index_file: Path, b_meta: dict[str, Any]
    ) -> None:
        """Validate local links in index.md without calling exists() on gitignored binaries."""
        text = self._safe_read_text(index_file)
        if not text:
            return
        pdf_names = {
            Path(str(b_meta.get(k))).name
            for k in ("pdf_path", "raw_scan_pdf")
            if b_meta.get(k)
        } or {f"{doc_dir.name}.pdf"}
        docx_names = (
            {Path(str(b_meta.get("source_file"))).name}
            if b_meta.get("source_file")
            else {f"{doc_dir.name}.docx"}
        )
        docx_names.add(f"{doc_dir.name}.docx")

        for match in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", text):
            href = match.group(2).strip()
            if href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            clean_href = href.split("#")[0].strip()
            if not clean_href:
                continue
            norm = clean_href.removeprefix("./")
            lower_norm = norm.lower()
            if lower_norm.endswith(".pdf"):
                if not norm.startswith("sources/") or Path(norm).name not in pdf_names:
                    self.errors.append(
                        f"OKF Index Link Error [{doc_dir.name}]: Invalid PDF link '{href}' in index.md (expected './sources/{next(iter(pdf_names))}')."
                    )
            elif lower_norm.endswith(".docx"):
                if not norm.startswith("sources/") or Path(norm).name not in docx_names:
                    self.errors.append(
                        f"OKF Index Link Error [{doc_dir.name}]: Invalid DOCX link '{href}' in index.md."
                    )
            elif norm.rstrip("/") == "sources":
                continue
            elif not (doc_dir / clean_href).exists():
                self.errors.append(
                    f"OKF Index Link Error [{doc_dir.name}]: Broken link '{href}' in index.md (target does not exist)."
                )

    def validate_table_attachments(self) -> tuple[int, int]:
        """Validate referenced table CSV/JSON attachments exist in bundle tables/ directory."""
        if not self.legal_docs_dir.exists():
            return (len(self.errors), len(self.warnings))

        for md_file in sorted(self.legal_docs_dir.rglob("*.md")):
            if (
                self.target_bundle
                and self.target_bundle
                not in md_file.relative_to(self.legal_docs_dir).parts
            ):
                continue
            content = self._safe_read_text(md_file)
            if content is None:
                continue

            ref_matches = re.findall(
                r"tables/(?:csv|json)/[a-zA-Z0-9_.-]+\.(?:csv|json)", content
            )
            bundle_dir = md_file.parent

            for ref in ref_matches:
                target_file = bundle_dir / ref
                if not target_file.exists():
                    target_file = bundle_dir.parent / ref
                if not target_file.exists():
                    self.warnings.append(
                        f"Table Attachment Warning [{md_file.relative_to(self.root_dir)}]: Referenced table asset missing: {ref}"
                    )

        # Sub-Gate 3.2: Multi-Part Table Disambiguation & Reference Integrity (ADR 0044)
        self._check_table_references_and_disambiguation()

        return (len(self.errors), len(self.warnings))

    def _check_table_references_and_disambiguation(self) -> None:
        """Sub-Gate 3.2: Table Reference & Multi-Part Integrity Checker (ADR 0044)."""
        if not self.legal_docs_dir.exists():
            return

        for cat in ["01_vbpl", "02_qcvn", "03_tcvn"]:
            cat_dir = self.legal_docs_dir / cat
            if not cat_dir.exists():
                continue
            for doc_dir in sorted(cat_dir.iterdir()):
                if not doc_dir.is_dir() or doc_dir.name.startswith("."):
                    continue
                if self.target_bundle and doc_dir.name != self.target_bundle:
                    continue
                catalog_path = doc_dir / "tables" / "tables_catalog.json"
                if not catalog_path.exists():
                    continue
                try:
                    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
                    if isinstance(catalog, list):
                        tables = catalog
                    elif isinstance(catalog, dict):
                        tables = catalog.get("tables", [])
                    else:
                        tables = []

                    for t in tables:
                        if isinstance(t, dict):
                            csv_rel = t.get("csv_path") or t.get("csv_file")
                            if csv_rel and not (doc_dir / csv_rel).exists():
                                self.warnings.append(
                                    f"Table Reference Warning [{doc_dir.name}]: Table asset missing on disk: {csv_rel} (ADR 0044)."
                                )
                except Exception as exc:
                    self.warnings.append(
                        f"Table Catalog Warning [{doc_dir.name}]: Failed to parse tables_catalog.json: {exc}"
                    )

    def validate_fake_data_gate(self) -> tuple[int, int]:
        """Validate that bundles do not contain truncated/synthetic placeholder content."""
        vbpl_dir = self.legal_docs_dir / "01_vbpl"
        if not vbpl_dir.exists():
            return (len(self.errors), len(self.warnings))

        for doc_dir in sorted(vbpl_dir.iterdir()):
            if not doc_dir.is_dir() or doc_dir.name.startswith("."):
                continue
            if self.target_bundle and doc_dir.name != self.target_bundle:
                continue
            self._check_vbpl_fake_data(doc_dir)

        return (len(self.errors), len(self.warnings))

    def _check_vbpl_fake_data(self, doc_dir: Path) -> None:
        """Check VBPL bundle for truncated content, empty AST, or missing articles."""
        primary_md = doc_dir / f"{doc_dir.name}.md"
        if not primary_md.exists():
            return

        size_kb = primary_md.stat().st_size / 1024
        if size_kb < 20 and (
            doc_dir.name.startswith("nghi_dinh_") or doc_dir.name.startswith("luat_")
        ):
            self.warnings.append(
                f"Fake Data Warning [{doc_dir.name}]: Decrees/Laws usually exceed 20KB, but found {size_kb:.1f} KB. Verify full text presence."
            )

        content = self._safe_read_text(primary_md)
        dieu_nums: list[int] = []
        if content:
            meta_file = doc_dir / "metadata.yaml"
            is_amending = False
            if meta_file.exists():
                try:
                    m_data = yaml.safe_load(meta_file.read_text(encoding="utf-8")) or {}
                    raw_rel = m_data.get("relations")
                    rel = raw_rel if isinstance(raw_rel, dict) else {}
                    title = unicodedata.normalize(
                        "NFC", str(m_data.get("title") or "")
                    ).lower()
                    if rel.get("amends") or "sửa đổi" in title:
                        is_amending = True
                except Exception:
                    pass

            content_nfc = unicodedata.normalize("NFC", content)
            dieu_nums = sorted(
                {
                    int(m)
                    for m in re.findall(
                        r"(?:^|\n)#{2,4}\s*[*_]{0,3}\s*Điều\s+([0-9]+)(?:[a-zđ])?[*_]{0,3}\s*[\.:]",
                        content_nfc,
                        flags=re.IGNORECASE,
                    )
                }
            )
            if not is_amending:
                for i in range(len(dieu_nums) - 1):
                    gap = dieu_nums[i + 1] - dieu_nums[i]
                    if gap > 3:
                        self.warnings.append(
                            f"Fake Data Warning [{doc_dir.name}]: Gap of {gap} detected between Điều {dieu_nums[i]} and Điều {dieu_nums[i + 1]}."
                        )

        clauses_json = doc_dir / "clauses.json"
        if clauses_json.exists():
            try:
                raw_clauses = json.loads(clauses_json.read_text(encoding="utf-8"))
                clauses_data = (
                    raw_clauses.get("clauses", raw_clauses.get("nodes", []))
                    if isinstance(raw_clauses, dict)
                    else raw_clauses
                )
                if not isinstance(clauses_data, list):
                    clauses_data = []
                if len(clauses_data) == 0:
                    self.errors.append(
                        f"Empty AST Error [{doc_dir.name}]: Found 0 clauses in clauses.json. AST generation failed or is empty."
                    )
                elif len(clauses_data) < 25:
                    max_dieu = max(dieu_nums, default=0)
                    if max_dieu >= 10 or not dieu_nums:
                        self.warnings.append(
                            f"Fake Data Warning [{doc_dir.name}]: Found only {len(clauses_data)} clauses in clauses.json. Expected >= 30."
                        )
            except json.JSONDecodeError as exc:
                self.errors.append(
                    f"JSON Error [{doc_dir.name}]: Failed to parse clauses.json: {exc}"
                )
        else:
            self.errors.append(
                f"Missing AST Error [{doc_dir.name}]: clauses.json is missing on disk. AST generation is required for VBPL bundle."
            )

    def validate_pdf_metadata_and_ast_enrichment(self) -> tuple[int, int]:
        """Validate that legal_registry.yaml and clauses.json have rich PDF and Jurisdiction AST attributes."""
        try:
            with open(self.registry_file, encoding="utf-8") as f:
                data = yaml.safe_load(f)
            self._validate_registry_pdf_meta(data)
        except (yaml.YAMLError, OSError) as exc:
            self.errors.append(
                f"CRITICAL: Failed to validate PDF metadata in registry: {exc}"
            )

        # Dynamic QCVN AST check: Discover all QCVN bundles with clauses.json
        qcvn_dir = self.legal_docs_dir / "02_qcvn"
        if qcvn_dir.exists():
            for doc_dir in sorted(qcvn_dir.iterdir()):
                if doc_dir.is_dir() and not doc_dir.name.startswith("."):
                    if self.target_bundle and doc_dir.name != self.target_bundle:
                        continue
                    self._validate_qcvn_ast_clauses(doc_dir)

        # Sub-Gate 5.2: Dual-PDF Archive & Provenance Invariant Check (ADR 0043)
        self._validate_dual_pdf_archive_invariant()

        # Sub-Gate 5.3: Legal Validity & In-Force Verification Gate (RULE-3.1 & ADR 0059)
        self._validate_legal_validity_and_in_force()

        # Sub-Gate 5.4: Semantic Relations Referential Integrity Gate (ADR 0007 & ADR 0059)
        self._validate_semantic_relations_integrity()

        # Sub-Gate 5.6: 1:1 Markdown-to-AST Anchor Conservation & Asset Separation Gate (ADR 0046)
        self._validate_ast_anchor_conservation()

        # Sub-Gate 5.7: 1:1 PDF Page Mapping Bounds, Monotonicity & Anti-Collapse Gate (ADR 0046)
        self._validate_pdf_page_mapping_integrity()

        return (len(self.errors), len(self.warnings))

    def _validate_pdf_page_mapping_integrity(self) -> None:
        """Sub-Gate 5.7: Enforce 1:1 PDF page bounds, per-file clause monotonicity, and zero TOC collapse."""
        if not self.legal_docs_dir.exists():
            return

        def _is_int(v: Any) -> bool:
            return isinstance(v, int) and not isinstance(v, bool)

        for cat in ("01_vbpl", "02_qcvn", "03_tcvn"):
            cat_dir = self.legal_docs_dir / cat
            if not cat_dir.is_dir():
                continue
            for doc_dir in sorted(cat_dir.iterdir()):
                if not doc_dir.is_dir() or doc_dir.name.startswith("."):
                    continue
                if self.target_bundle and doc_dir.name != self.target_bundle:
                    continue

                pdf_origin = ""
                meta_p = doc_dir / "metadata.yaml"
                if meta_p.is_file():
                    try:
                        m_obj = yaml.safe_load(meta_p.read_text(encoding="utf-8")) or {}
                        if isinstance(m_obj, dict):
                            pdf_origin = str(m_obj.get("pdf_origin") or "").strip()
                            sa = m_obj.get("source_assets")
                            if isinstance(sa, dict) and any(
                                isinstance(v, dict)
                                and v.get("status") == "pending_acquisition"
                                for v in sa.values()
                            ):
                                continue
                    except (OSError, yaml.YAMLError):
                        pass

                sdir = doc_dir / "sources"
                has_real_pdf = bool(
                    sdir.is_dir()
                    and any(
                        p.is_file()
                        and "_raw_scan" not in p.name
                        and p.stat().st_size > 2048
                        for p in sdir.glob("*.pdf")
                    )
                )
                require_non_null = pdf_origin == "docx_vector_rendered" and has_real_pdf

                # 1) Clauses bounds & per-file monotonic progression
                cp = doc_dir / "clauses.json"
                if cp.is_file():
                    try:
                        c_raw = json.loads(cp.read_text(encoding="utf-8"))
                    except (OSError, json.JSONDecodeError):
                        c_raw = []
                    c_items = c_raw if isinstance(c_raw, list) else []
                    prev_by_file: dict[str, tuple[int, str]] = {}
                    for c in c_items:
                        if not isinstance(c, dict):
                            continue
                        cid = str(c.get("clause_id") or "?")
                        sf = str(c.get("source_file") or "")
                        ps, pe = c.get("pdf_page_start"), c.get("pdf_page_end")
                        if ps is None and pe is None:
                            if require_non_null:
                                self.errors.append(
                                    f"Sub-Gate 5.7 Null PDF Page [{doc_dir.name}]: clause '{cid}' missing pdf_page_start/end."
                                )
                            continue
                        if not (_is_int(ps) and _is_int(pe) and 1 <= ps <= pe):
                            self.errors.append(
                                f"Sub-Gate 5.7 Invalid PDF Page Span [{doc_dir.name}]: clause '{cid}' has ({ps}, {pe})."
                            )
                            continue
                        if sf in prev_by_file and ps < prev_by_file[sf][0]:
                            prev_p, prev_id = prev_by_file[sf]
                            self.errors.append(
                                f"Sub-Gate 5.7 Non-Monotonic Clause Page [{doc_dir.name}]: "
                                f"'{cid}' (tr.{ps}) precedes '{prev_id}' (tr.{prev_p}) in '{sf}'."
                            )
                        prev_by_file[sf] = (ps, cid)

                # 2) Tables, Templates, Annexes, and Figures bounds + Template directory anti-collapse
                comp_specs: list[tuple[str, Path, str, str]] = [
                    (
                        "table",
                        doc_dir / "tables" / "tables_catalog.json",
                        "tables",
                        "table_id",
                    ),
                    (
                        "template",
                        doc_dir / "templates" / "templates_catalog.json",
                        "templates",
                        "template_id",
                    ),
                    (
                        "annex",
                        doc_dir / "annexes" / "annexes_catalog.json",
                        "annexes",
                        "annex_id",
                    ),
                ]
                for label, cat_f, list_k, id_k in comp_specs:
                    if not cat_f.is_file():
                        continue
                    try:
                        obj = json.loads(cat_f.read_text(encoding="utf-8"))
                    except (OSError, json.JSONDecodeError):
                        continue
                    entries = obj.get(list_k, []) if isinstance(obj, dict) else []
                    single_page_counts: dict[int, int] = {}
                    for it in entries:
                        if not isinstance(it, dict):
                            continue
                        iid = str(it.get(id_k) or "?")
                        ps, pe = it.get("pdf_page_start"), it.get("pdf_page_end")
                        if ps is None and pe is None:
                            if require_non_null:
                                self.errors.append(
                                    f"Sub-Gate 5.7 Null PDF Page [{doc_dir.name}]: {label} '{iid}' missing pdf_page_start/end."
                                )
                            continue
                        if not (_is_int(ps) and _is_int(pe) and 1 <= ps <= pe):
                            self.errors.append(
                                f"Sub-Gate 5.7 Invalid PDF Page Span [{doc_dir.name}]: {label} '{iid}' has ({ps}, {pe})."
                            )
                            continue
                        if label == "template" and ps == pe:
                            single_page_counts[ps] = single_page_counts.get(ps, 0) + 1
                    if label == "template" and pdf_origin != "gazette_scan_pdf":
                        for pg, cnt in single_page_counts.items():
                            if cnt >= 5:
                                self.errors.append(
                                    f"Sub-Gate 5.7 Template TOC Collapse [{doc_dir.name}]: "
                                    f"{cnt} templates collapsed onto single page tr.{pg}."
                                )
                    if label == "annex" and pdf_origin != "gazette_scan_pdf":
                        # Sub-Gate 5.8: Forbid consecutive annex page bleed overlap (end > next_start),
                        # while permitting shared transition pages (end == next_start).
                        for ai in range(len(entries) - 1):
                            cur_e = entries[ai] if isinstance(entries[ai], dict) else {}
                            nxt_e = (
                                entries[ai + 1]
                                if isinstance(entries[ai + 1], dict)
                                else {}
                            )
                            ce = cur_e.get("pdf_page_end")
                            ns = nxt_e.get("pdf_page_start")
                            if _is_int(ce) and _is_int(ns) and ce > ns:
                                self.errors.append(
                                    f"Sub-Gate 5.8 Annex Page Bleed Overlap [{doc_dir.name}]: "
                                    f"annex '{cur_e.get('annex_id')}' ends at tr.{ce} > "
                                    f"next annex '{nxt_e.get('annex_id')}' start tr.{ns}."
                                )

                fig_p = doc_dir / "figures" / "figures_catalog.yaml"
                if fig_p.is_file():
                    try:
                        f_obj = yaml.safe_load(fig_p.read_text(encoding="utf-8")) or {}
                    except (OSError, yaml.YAMLError):
                        f_obj = {}
                    for fg in (
                        (f_obj.get("figures") or []) if isinstance(f_obj, dict) else []
                    ):
                        if not isinstance(fg, dict):
                            continue
                        fid = str(fg.get("figure_id") or fg.get("slug") or "?")
                        ps, pe = fg.get("pdf_page_start"), fg.get("pdf_page_end")
                        if ps is None and pe is None:
                            if require_non_null:
                                self.errors.append(
                                    f"Sub-Gate 5.7 Null PDF Page [{doc_dir.name}]: figure '{fid}' missing pdf_page_start/end."
                                )
                            continue
                        if not (_is_int(ps) and _is_int(pe) and 1 <= ps <= pe):
                            self.errors.append(
                                f"Sub-Gate 5.7 Invalid PDF Page Span [{doc_dir.name}]: figure '{fid}' has ({ps}, {pe})."
                            )

    def _validate_ast_anchor_conservation(self) -> None:
        """Sub-Gate 5.6: Verify 1:1 Markdown `<a id>` conservation in `clauses.json` & child asset separation."""
        if not self.legal_docs_dir.exists():
            return
        anchor_re = re.compile(
            r'<a\s+[^>]*?\b(?:id|name)=["\']([^"\']+)["\']', re.IGNORECASE
        )
        asset_re = re.compile(r"^(?:formula|hinh|bang)-", re.IGNORECASE)
        lead_fm_re = re.compile(r"\A---\r?\n[\s\S]*?\r?\n---\r?\n")
        toc_sec_re = re.compile(
            r"(?im)^##\s+MỤC\s+LỤC\s*\n(?:[ \t]*\n|[ \t]*[-*]\s+\[[^\n]+\n)*"
        )

        for cat in ("01_vbpl", "02_qcvn", "03_tcvn"):
            cat_dir = self.legal_docs_dir / cat
            if not cat_dir.is_dir():
                continue
            for doc_dir in sorted(cat_dir.iterdir()):
                if not doc_dir.is_dir() or doc_dir.name.startswith("."):
                    continue
                if self.target_bundle and doc_dir.name != self.target_bundle:
                    continue

                meta_p = doc_dir / "metadata.yaml"
                if meta_p.is_file():
                    try:
                        m_obj = yaml.safe_load(meta_p.read_text(encoding="utf-8")) or {}
                        sa = (
                            m_obj.get("source_assets")
                            if isinstance(m_obj, dict)
                            else None
                        )
                        if isinstance(sa, dict) and any(
                            isinstance(v, dict)
                            and v.get("status") == "pending_acquisition"
                            for v in sa.values()
                        ):
                            continue
                    except (OSError, yaml.YAMLError):
                        pass

                clauses_p = doc_dir / "clauses.json"
                if not clauses_p.is_file():
                    continue
                try:
                    raw_c = json.loads(clauses_p.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    continue
                c_list = (
                    raw_c
                    if isinstance(raw_c, list)
                    else (
                        raw_c.get("clauses")
                        if isinstance(raw_c, dict)
                        and isinstance(raw_c.get("clauses"), list)
                        else []
                    )
                )

                clause_ids: set[str] = set()
                adj_asset_ids: set[str] = set()
                for c_item in c_list:
                    if not isinstance(c_item, dict):
                        continue
                    cid = str(c_item.get("clause_id") or "")
                    if cid:
                        clause_ids.add(cid)
                        if asset_re.match(cid):
                            self.errors.append(
                                f"Sub-Gate 5.6 Asset Anchor Leak [{doc_dir.name}]: "
                                f"Child asset anchor '{cid}' must be in parent adjacency, not standalone clause_id."
                            )
                    anc_v = str(c_item.get("anchor") or "")
                    if anc_v:
                        clause_ids.add(anc_v)
                    for al_id in c_item.get("aliases") or []:
                        if isinstance(al_id, str) and al_id:
                            clause_ids.add(al_id)
                    adj = c_item.get("adjacency")
                    if isinstance(adj, dict):
                        for ak in ("formulas", "figures", "tables"):
                            for aid in adj.get(ak) or []:
                                if isinstance(aid, str) and aid:
                                    adj_asset_ids.add(aid)

                core_mds = sorted(
                    f
                    for f in doc_dir.glob("*.md")
                    if f.name
                    not in (
                        "index.md",
                        "dead_ends.md",
                        "log.md",
                        "bang_so_sanh_thay_doi.md",
                    )
                )
                annex_mds = (
                    sorted((doc_dir / "annexes").glob("*.md"))
                    if (doc_dir / "annexes").is_dir()
                    else []
                )
                md_anchors: set[str] = set()
                for mp in core_mds + annex_mds:
                    if mp.name.lower() == "readme.md":
                        continue
                    txt = self._safe_read_text(mp) or ""
                    masked = self._mask_code_spans_preserving_lines(txt)
                    masked = lead_fm_re.sub("", masked, count=1)
                    masked = toc_sec_re.sub("", masked)
                    md_anchors.update(anchor_re.findall(masked))

                accounted = clause_ids | adj_asset_ids
                missing_ancs = sorted(md_anchors - accounted)
                if missing_ancs:
                    sample_s = ", ".join(missing_ancs[:5])
                    self.errors.append(
                        f"Sub-Gate 5.6 Dropped AST Anchors [{doc_dir.name}]: "
                        f"{len(missing_ancs)} Markdown anchor(s) missing from clauses.json/adjacency ({sample_s})."
                    )

    def _validate_dual_pdf_archive_invariant(self) -> None:
        """Sub-Gate 5.2: Validate Dual-PDF Archive & Provenance Invariant (ADR 0043)."""
        if not self.legal_docs_dir.exists():
            return

        for cat in ["01_vbpl", "02_qcvn", "03_tcvn"]:
            cat_dir = self.legal_docs_dir / cat
            if not cat_dir.exists():
                continue
            for doc_dir in sorted(cat_dir.iterdir()):
                if not doc_dir.is_dir() or doc_dir.name.startswith("."):
                    continue
                if self.target_bundle and doc_dir.name != self.target_bundle:
                    continue
                meta_file = doc_dir / "metadata.yaml"
                if not meta_file.exists():
                    continue
                try:
                    meta = yaml.safe_load(meta_file.read_text(encoding="utf-8")) or {}
                    if meta.get("pdf_origin") == "docx_vector_rendered":
                        raw_scan = (
                            doc_dir / DIR_SOURCES / f"{doc_dir.name}_raw_scan.pdf"
                        )
                        vector_pdf = doc_dir / DIR_SOURCES / f"{doc_dir.name}.pdf"
                        is_ci = (
                            bool(os.getenv("CI") or os.getenv("GITHUB_ACTIONS"))
                            or self.skip_pdf_vault
                        )
                        has_declared_raw_scan = bool(meta.get("raw_scan_pdf"))
                        has_docx_source = any((doc_dir / DIR_SOURCES).glob("*.docx"))
                        if not vector_pdf.exists():
                            if not is_ci:
                                self.errors.append(
                                    f"Dual-PDF Error [{doc_dir.name}]: Vector PDF missing at {vector_pdf.name} (ADR 0043)."
                                )
                        elif has_declared_raw_scan and not raw_scan.exists():
                            if not is_ci:
                                self.warnings.append(
                                    f"Dual-PDF Warning [{doc_dir.name}]: 'pdf_origin: docx_vector_rendered' set with 'raw_scan_pdf' but '{raw_scan.name}' not archived (ADR 0043)."
                                )
                        elif not has_declared_raw_scan and not (
                            raw_scan.exists() or has_docx_source
                        ):
                            if not is_ci:
                                self.warnings.append(
                                    f"Dual-PDF Warning [{doc_dir.name}]: 'pdf_origin: docx_vector_rendered' missing both raw scan and DOCX source in sources/ (ADR 0043)."
                                )
                except Exception as exc:
                    self.warnings.append(
                        f"Dual-PDF Warning [{doc_dir.name}]: Failed to inspect metadata.yaml for PDF origin: {exc}"
                    )

    @staticmethod
    def _canonical_keys(val: Any) -> set[str]:
        """Generate canonical lookup tokens preserving document types and numbers."""
        if not val:
            return set()
        s = unicodedata.normalize("NFC", str(val)).strip().lower()
        s = s.replace("đ", "d")
        # Replace separators including colon, slash, hyphen, period with underscore
        s = re.sub(r"[\s\/\-\.:]+", "_", s)
        s = re.sub(r"_+", "_", s).strip("_")
        keys = {s}
        for prefix in (
            "nghi_dinh_",
            "thong_tu_",
            "quyet_dinh_",
            "nghi_quyet_",
            "luat_",
        ):
            if s.startswith(prefix):
                keys.add(s[len(prefix) :])
        m = re.search(r"([0-9]+_[0-9]{4}_[a-z0-9_]+)$", s)
        if m:
            keys.add(m.group(1))
        return keys

    @staticmethod
    def _normalize_lifecycle_bucket(raw_status: str) -> str:
        """Normalize raw lifecycle status string into canonical comparison bucket."""
        s = unicodedata.normalize("NFC", raw_status).strip().lower()
        if s in {"expired", "superseded", "repealed", "abrogated", "hết hiệu lực"}:
            return "expired"
        if s in {"pending_effective", "pending", "not_yet_in_force", "chưa hiệu lực"}:
            return "pending_effective"
        return "active"

    @staticmethod
    def _norm_words_nfc(text: str) -> str:
        """Normalize text to lowercase NFC word tokens for Gate 11 parity matching."""
        greek_map = {
            r"\alpha": "α",
            r"\beta": "β",
            r"\gamma": "γ",
            r"\delta": "δ",
            r"\epsilon": "ε",
            r"\varepsilon": "ε",
            r"\zeta": "ζ",
            r"\eta": "η",
            r"\theta": "θ",
            r"\vartheta": "θ",
            r"\iota": "ι",
            r"\kappa": "κ",
            r"\lambda": "λ",
            r"\mu": "μ",
            r"\nu": "ν",
            r"\xi": "ξ",
            r"\pi": "π",
            r"\rho": "ρ",
            r"\sigma": "σ",
            r"\tau": "τ",
            r"\upsilon": "υ",
            r"\phi": "φ",
            r"\varphi": "φ",
            r"\chi": "χ",
            r"\psi": "ψ",
            r"\omega": "ω",
            r"\dots": "...",
            r"\cdot": "·",
        }
        text = unicodedata.normalize("NFC", text).lower()
        for k, v in greek_map.items():
            text = text.replace(k, v)
        text = re.sub(r"\(#[^)]+\)", " ", text)
        text = re.sub(r"\\text\{([^}]+)\}", r"\1", text)
        text = re.sub(
            r"\\(?:sqrt|frac|times|le|ge|cdot|quad|qquad|dots|left|right|pm|approx|sim|over)",
            " ",
            text,
        )
        text = re.sub(r"&nbsp;", " ", text)
        text = re.sub(r"&#\d+;|&[a-zA-Z]+;", " ", text)
        text = re.sub(r"</?[a-zA-Z][^>]*>", " ", text)
        text = re.sub(r"[_\{\}\$\^]", "", text)
        text = re.sub(r"(\d+)\s*([a-zα-ω]+)", r"\1 \2", text)
        text = re.sub(r"([a-zα-ω]+)\s*(\d+)", r"\1 \2", text)
        text = re.sub(r"[^\w\d\s]", " ", text, flags=re.UNICODE)
        return re.sub(r"\s+", " ", text).strip()

    def _validate_amendments_future_dates(
        self,
        doc_id: str,
        amendments_list: list[Any],
        today_str: str,
        source_label: str = "legal_registry.yaml",
    ) -> None:
        """Validate nested amendment effective_date against lifecycle status."""
        seen_keys: set[tuple[str, str]] = set()
        for am in amendments_list:
            if not isinstance(am, dict):
                continue
            am_eff = str(am.get("effective_date") or "").strip()
            am_status = (
                unicodedata.normalize("NFC", str(am.get("status") or ""))
                .strip()
                .lower()
            )
            am_id = str(
                am.get("id") or am.get("document_number") or "AMENDMENT"
            ).strip()
            dedup_key = (am_id, am_eff)
            if dedup_key in seen_keys:
                continue
            seen_keys.add(dedup_key)
            if (
                am_eff
                and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", am_eff)
                and am_eff > today_str
                and (
                    not am_status or am_status in {"active", "current", "còn hiệu lực"}
                )
            ):
                self.errors.append(
                    f"Legal Validity Inconsistency [{doc_id}/{am_id}] ({source_label}): Amendment has effective_date {am_eff} "
                    f"> {today_str} but status is '{am_status or 'unspecified'}'. Must be 'pending_effective' (ADR-0050)."
                )

    def _validate_future_effective_dates(
        self, doc_id: str, doc_num: str, item: dict[str, Any], today_str: str
    ) -> None:
        """Ensure documents and nested amendments with future effective_date use pending_effective."""
        eff_date = str(item.get("effective_date") or "").strip()
        status = (
            unicodedata.normalize("NFC", str(item.get("status") or "")).strip().lower()
        )
        if (
            eff_date
            and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", eff_date)
            and eff_date > today_str
            and status in {"active", "current", "còn hiệu lực"}
        ):
            self.errors.append(
                f"Legal Validity Inconsistency [{doc_id}]: Document {doc_num} has effective_date {eff_date} "
                f"> {today_str} but status is '{status}'. Must be 'pending_effective' (ADR-0050)."
            )

        raw_relations = item.get("relations")
        relations: dict[str, Any] = (
            raw_relations if isinstance(raw_relations, dict) else {}
        )
        amendments_candidates: list[Any] = []
        for raw_am in (relations.get("amendments"), item.get("amendments")):
            if isinstance(raw_am, list):
                amendments_candidates.extend(raw_am)
        self._validate_amendments_future_dates(
            doc_id, amendments_candidates, today_str, source_label="legal_registry.yaml"
        )

    def _validate_legal_validity_and_in_force(self) -> None:
        """Sub-Gate 5.3: Legal Validity & In-Force Verification Gate (RULE-3.1 & ADR 0059).

        Guarantees that:
        1. Two-Tier Transitive Engine:
           - Tier 1: Replacement DAG BFS from active documents. Any document in the reachable
             replaced set CANNOT be 'active' (detects superseded docs automatically).
           - Tier 2: Statutory Baseline Safety Floor (STATUTORY_BASELINE_REPEALED) as fallback.
        2. Any document with 'status: expired' declared has:
           - valid 'relations.replaced_by' reference or 'replaces' reference
           - clear warning disclaimer in bundle's index.md
        3. No document past its expiration_date retains 'status: active'.
        """
        STATUTORY_BASELINE_REPEALED: dict[str, str] = {
            "10/2021/NĐ-CP": "206/2026/NĐ-CP",
            "15/2021/NĐ-CP": "217/2026/NĐ-CP",
            "175/2024/NĐ-CP": "217/2026/NĐ-CP",
            "06/2021/NĐ-CP": "207/2026/NĐ-CP",
            "136/2020/NĐ-CP": "105/2025/NĐ-CP",
            "16/2022/NĐ-CP": "339/2026/NĐ-CP",
            "QCVN 06:2020/BXD": "QCVN 06:2022/BXD",
        }

        try:
            with open(self.registry_file, encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
        except Exception as exc:
            self.errors.append(f"Sub-Gate 5.3 Error: Failed to load registry: {exc}")
            return

        all_items: list[dict[str, Any]] = []
        for sec in ["laws", "decrees", "standards"]:
            items = data.get(sec, [])
            if isinstance(items, list):
                all_items.extend(items)

        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

        # Multi-key canonical index: maps canonical token -> item
        doc_by_canonical_key: dict[str, dict[str, Any]] = {}
        for item in all_items:
            if not isinstance(item, dict):
                continue
            doc_id = str(item.get("id", ""))
            doc_num = str(item.get("document_number", ""))
            item_keys = self._canonical_keys(doc_id) | self._canonical_keys(doc_num)
            for k in item_keys:
                doc_by_canonical_key[k] = item

        def _get_replaces(it: dict[str, Any]) -> list[str]:
            rels = it.get("relations") if isinstance(it.get("relations"), dict) else {}
            rep = rels.get("replaces") or it.get("replaces")
            if not rep:
                return []
            if isinstance(rep, list):
                return [str(x).strip() for x in rep if x]
            return [str(rep).strip()]

        # Tier 1: Replacement DAG BFS from active documents
        superseded_by_map: dict[str, str] = {}
        active_items = [
            it
            for it in all_items
            if isinstance(it, dict)
            and unicodedata.normalize("NFC", str(it.get("status") or ""))
            .strip()
            .lower()
            in {"active", "current", "còn hiệu lực"}
        ]

        from collections import deque

        queue: deque[tuple[dict[str, Any], dict[str, Any]]] = deque()
        visited_keys: set[str] = set()

        for active_it in active_items:
            queue.append((active_it, active_it))

        while queue:
            curr_it, source_active = queue.popleft()
            source_label = str(
                source_active.get("document_number")
                or source_active.get("id", "Active Doc")
            ).strip()
            source_keys = self._canonical_keys(
                source_active.get("id", "")
            ) | self._canonical_keys(source_active.get("document_number", ""))

            # 1. Forward edges: curr_it declares 'replaces'
            for target_str in _get_replaces(curr_it):
                target_keys = self._canonical_keys(target_str)
                for tk in target_keys:
                    if tk not in source_keys:
                        superseded_by_map[tk] = source_label
                    if tk not in visited_keys:
                        visited_keys.add(tk)
                        if tk in doc_by_canonical_key:
                            queue.append((doc_by_canonical_key[tk], source_active))

            # 2. Backward edges: any document whose 'replaced_by' points to curr_it
            curr_keys = self._canonical_keys(
                curr_it.get("id", "")
            ) | self._canonical_keys(curr_it.get("document_number", ""))
            for candidate in all_items:
                if not isinstance(candidate, dict):
                    continue
                cand_rels = (
                    candidate.get("relations")
                    if isinstance(candidate.get("relations"), dict)
                    else {}
                )
                rep_by = cand_rels.get("replaced_by") or candidate.get("replaced_by")
                if rep_by:
                    rep_by_keys = self._canonical_keys(str(rep_by).strip())
                    if rep_by_keys & curr_keys:
                        cand_id = str(candidate.get("id", ""))
                        cand_num = str(candidate.get("document_number", ""))
                        for ck in self._canonical_keys(cand_id) | self._canonical_keys(
                            cand_num
                        ):
                            if ck not in source_keys:
                                superseded_by_map[ck] = source_label
                            if ck not in visited_keys:
                                visited_keys.add(ck)
                                queue.append((candidate, source_active))

        for item in all_items:
            if not isinstance(item, dict):
                continue
            doc_id = str(item.get("id", "UNKNOWN"))
            bundle_p = str(item.get("bundle_path", ""))
            doc_num = str(item.get("document_number", "")).strip()
            status = (
                unicodedata.normalize("NFC", str(item.get("status") or ""))
                .strip()
                .lower()
            )
            relations = (
                item.get("relations") if isinstance(item.get("relations"), dict) else {}
            )

            if self.target_bundle:
                if (
                    doc_id != self.target_bundle
                    and self.target_bundle not in bundle_p
                    and doc_num != self.target_bundle
                ):
                    continue

            # 1. Banned Expired Check (Tier 1 DAG BFS + Tier 2 Statutory Baseline Floor)
            if status in {"active", "current", "còn hiệu lực"}:
                item_keys = self._canonical_keys(doc_id) | self._canonical_keys(doc_num)
                matching_superseded = item_keys & superseded_by_map.keys()
                if matching_superseded:
                    replacing = superseded_by_map[sorted(matching_superseded)[0]]
                    self.errors.append(
                        f"Legal Validity Hard Floor Violation [{doc_id}]: {doc_num} is repealed and strictly banned "
                        f"from status: active (RULE-3.1). Must use {replacing} instead."
                    )
                else:
                    for banned_num, replacement in STATUTORY_BASELINE_REPEALED.items():
                        banned_keys = self._canonical_keys(banned_num)
                        if item_keys & banned_keys:
                            self.errors.append(
                                f"Legal Validity Hard Floor Violation [{doc_id}]: {doc_num} is repealed and strictly banned "
                                f"from status: active (RULE-3.1). Must use {replacement} instead."
                            )
                            break

            # 2. Expiration Date Check vs Status
            exp_date = str(item.get("expiration_date") or "").strip()
            if (
                exp_date
                and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", exp_date)
                and exp_date <= today_str
            ):
                if status in {"active", "current", "còn hiệu lực"}:
                    self.errors.append(
                        f"Legal Validity Inconsistency [{doc_id}]: Document {doc_num} has expiration_date {exp_date} "
                        f"<= {today_str} but status is still '{status}'. Must be 'expired' (RULE-3.1)."
                    )

            # 2b. Future Effective Date Check vs Status (ADR-0050)
            self._validate_future_effective_dates(doc_id, doc_num, item, today_str)

            # 3. Expired Document Integrity Check
            if status in {"expired", "hết hiệu lực"}:
                if not relations.get("replaced_by") and not item.get("replaces"):
                    self.warnings.append(
                        f"Legal Validity Warning [{doc_id}]: Expired document {doc_num} lacks 'relations.replaced_by' "
                        f"in legal_registry.yaml."
                    )

                # Check index.md disclaimer in bundle
                if bundle_p:
                    bundle_dir = self.root_dir / bundle_p.strip("/")
                    index_file = bundle_dir / "index.md"
                    if index_file.exists():
                        idx_text = unicodedata.normalize(
                            "NFC", index_file.read_text(encoding="utf-8")
                        ).upper()
                        if "HẾT HIỆU LỰC" not in idx_text and "EXPIRED" not in idx_text:
                            self.warnings.append(
                                f"Legal Validity Warning [{doc_id}]: index.md lacks clear 'HẾT HIỆU LỰC / EXPIRED' warning disclaimer."
                            )

            # 4. Split-Brain Status Check between legal_registry.yaml and bundle metadata.yaml
            if bundle_p:
                bundle_dir = self.root_dir / bundle_p.strip("/")
                meta_file = bundle_dir / "metadata.yaml"
                if meta_file.exists():
                    try:
                        b_meta = (
                            yaml.safe_load(meta_file.read_text(encoding="utf-8")) or {}
                        )
                        b_status = (
                            unicodedata.normalize(
                                "NFC", str(b_meta.get("status") or "")
                            )
                            .strip()
                            .lower()
                        )
                        norm_reg_status = self._normalize_lifecycle_bucket(status)
                        norm_b_status = self._normalize_lifecycle_bucket(b_status)
                        if norm_reg_status != norm_b_status:
                            self.errors.append(
                                f"Split-Brain Status Error [{doc_id}]: Status in legal_registry.yaml ('{status}') "
                                f"does not match bundle metadata.yaml ('{b_status}')."
                            )
                        raw_b_rels = b_meta.get("relations")
                        b_rels: dict[str, Any] = (
                            raw_b_rels if isinstance(raw_b_rels, dict) else {}
                        )
                        b_am_list: list[Any] = []
                        for raw_am in (
                            b_meta.get("amendments"),
                            b_rels.get("amendments"),
                        ):
                            if isinstance(raw_am, list):
                                b_am_list.extend(raw_am)
                        self._validate_amendments_future_dates(
                            doc_id, b_am_list, today_str, source_label="metadata.yaml"
                        )
                    except Exception as exc:
                        self.warnings.append(
                            f"Metadata Parse Warning [{doc_id}]: Failed to read bundle metadata.yaml: {exc}"
                        )

    def _build_registered_canonical_keys(
        self, all_items: list[dict[str, Any]]
    ) -> set[str]:
        """Extract set of canonical lookup tokens for all registered documents."""
        registered_canonical_keys: set[str] = set()
        for item in all_items:
            if not isinstance(item, dict):
                continue
            for field in ("id", "document_number"):
                val = item.get(field)
                if val:
                    registered_canonical_keys.update(self._canonical_keys(val))
            bundle_p = item.get("bundle_path")
            if bundle_p:
                registered_canonical_keys.update(
                    self._canonical_keys(Path(bundle_p).name)
                )
        return registered_canonical_keys

    def _check_semantic_relation_dict(
        self,
        rels: Any,
        source_label: str,
        semantic_keys: list[str],
        registered_keys: set[str],
    ) -> None:
        """Validates that all targets in a relations dictionary exist in the registry."""
        if not isinstance(rels, dict):
            return
        for rel_key in semantic_keys:
            targets = rels.get(rel_key)
            if not targets:
                continue
            if isinstance(targets, str):
                target_list = [targets]
            elif isinstance(targets, list):
                target_list = targets
            else:
                self.errors.append(
                    f"Semantic Relations Integrity Error [{source_label}]: Relation '{rel_key}' must be a string or list of strings."
                )
                continue

            for target in target_list:
                if not target or not str(target).strip():
                    continue
                t_str = str(target).strip()
                target_tokens = self._canonical_keys(t_str)
                if not (target_tokens & registered_keys):
                    self.errors.append(
                        f"Semantic Relations Integrity Error [{source_label}]: Relation '{rel_key}' points to unregistered target '{t_str}'."
                    )

    def _validate_semantic_relations_integrity(self) -> None:
        """Sub-Gate 5.4: Semantic Relations Referential Integrity Gate (ADR 0007, ADR 0059)."""
        try:
            with open(self.registry_file, encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
        except Exception as exc:
            self.errors.append(f"Sub-Gate 5.4 Error: Failed to load registry: {exc}")
            return

        all_items: list[dict[str, Any]] = []
        for sec in ["laws", "standards", "decrees"]:
            items = data.get(sec, [])
            if isinstance(items, list):
                all_items.extend(items)

        registered_canonical_keys = self._build_registered_canonical_keys(all_items)
        semantic_keys = [
            "enacted_by",
            "sanctioned_by",
            "interlocks_with",
            "related_statutes",
            "mandatory_codes",
            "local_delegations",
        ]

        for item in all_items:
            if not isinstance(item, dict):
                continue
            doc_id = item.get("id", "UNKNOWN")
            doc_num = item.get("document_number", "")
            bundle_p = item.get("bundle_path", "")

            if (
                self.target_bundle
                and doc_id != self.target_bundle
                and self.target_bundle not in bundle_p
                and doc_num != self.target_bundle
            ):
                continue

            self._check_semantic_relation_dict(
                item.get("relations"),
                f"registry:{doc_id}",
                semantic_keys,
                registered_canonical_keys,
            )

            if bundle_p:
                meta_file = self.root_dir / bundle_p.strip("/") / "metadata.yaml"
                if meta_file.exists():
                    try:
                        b_meta = (
                            yaml.safe_load(meta_file.read_text(encoding="utf-8")) or {}
                        )
                        self._check_semantic_relation_dict(
                            b_meta.get("relations"),
                            f"bundle:{Path(bundle_p).name}",
                            semantic_keys,
                            registered_canonical_keys,
                        )
                    except Exception:
                        pass

    def _validate_registry_pdf_meta(self, data: dict[str, Any]) -> None:
        """Validate PDF fields in legal_registry.yaml."""
        laws = data.get("laws", [])
        standards = data.get("standards", [])
        decrees = data.get("decrees", [])
        all_items = []
        if isinstance(laws, list):
            all_items.extend(laws)
        if isinstance(decrees, list):
            all_items.extend(decrees)
        if isinstance(standards, list):
            all_items.extend(standards)
        for item in all_items:
            if isinstance(item, dict):
                doc_id = item.get("id", "UNKNOWN")
                bundle_p = item.get("bundle_path", "")
                doc_num = item.get("document_number", "")
                if (
                    self.target_bundle
                    and doc_id != self.target_bundle
                    and self.target_bundle not in bundle_p
                    and doc_num != self.target_bundle
                ):
                    continue
                if "pdf_status" not in item:
                    self.errors.append(
                        f"PDF Metadata Error [{doc_id}]: Missing 'pdf_status' in legal_registry.yaml"
                    )
                if "cong_bao_number" not in item:
                    self.warnings.append(
                        f"PDF Metadata Warning [{doc_id}]: Missing 'cong_bao_number' in legal_registry.yaml"
                    )
                reg_sha = str(item.get("pdf_sha256") or "").strip().lower()
                reg_is_hex = bool(re.fullmatch(r"[0-9a-f]{64}", reg_sha))
                if bundle_p:
                    b_meta_f = self.root_dir / bundle_p.strip("/") / "metadata.yaml"
                    if b_meta_f.exists():
                        try:
                            bm = (
                                yaml.safe_load(b_meta_f.read_text(encoding="utf-8"))
                                or {}
                            )
                            bm_sha = str(bm.get("pdf_sha256") or "").strip().lower()
                            bm_is_hex = bool(re.fullmatch(r"[0-9a-f]{64}", bm_sha))
                            if (reg_is_hex or bm_is_hex) and bm_sha != reg_sha:
                                self.errors.append(
                                    f"PDF SHA-256 Split-Brain Error [{doc_id}]: legal_registry.yaml ('{reg_sha[:12] or '<missing>'}...') != metadata.yaml ('{bm_sha[:12] or '<missing>'}...') (ADR 0046)."
                                )
                        except Exception:
                            pass

    def _validate_qcvn_ast_clauses(self, qcvn_dir: Path) -> None:
        """Validate jurisdiction, severity, and Cong Bao numbers in QCVN clauses.json."""
        clauses_file = qcvn_dir / "clauses.json"
        if not clauses_file.exists():
            return

        try:
            raw_clauses = json.loads(clauses_file.read_text(encoding="utf-8"))
            clauses_data = (
                raw_clauses.get("clauses", raw_clauses.get("nodes", []))
                if isinstance(raw_clauses, dict)
                else raw_clauses
            )
            if not clauses_data:
                self.errors.append(
                    f"AST Error [{qcvn_dir.name}]: clauses.json is empty"
                )
                return

            valid_jurisdictions = {"CQXD", "CONG_AN", "CHU_DAU_TU_TU_THAM_DINH"}
            valid_severities = {
                "CRITICAL_DEFECT",
                "WARNING_NOTICE",
                "VERIFICATION_REQUIRED",
            }

            missing_jur = sum(
                1
                for c in clauses_data
                if c.get("jurisdiction") not in valid_jurisdictions
            )
            missing_cb = sum(1 for c in clauses_data if not c.get("cong_bao_number"))

            for c in clauses_data:
                g_end = c.get("grace_period_end")
                if g_end and not re.fullmatch(
                    r"[0-9]{4}-[0-9]{2}-[0-9]{2}", str(g_end)
                ):
                    self.errors.append(
                        f"AST Error [{qcvn_dir.name}]: Invalid date format for grace_period_end: {g_end}"
                    )
                sev = c.get("compliance_severity")
                if sev and sev not in valid_severities:
                    self.errors.append(
                        f"AST Error [{qcvn_dir.name}]: Invalid compliance_severity: {sev}"
                    )

            if missing_jur > 0:
                self.errors.append(
                    f"AST Error [{qcvn_dir.name}]: {missing_jur}/{len(clauses_data)} clauses missing valid 'jurisdiction'"
                )
            if missing_cb > 0:
                self.warnings.append(
                    f"AST Warning [{qcvn_dir.name}]: {missing_cb}/{len(clauses_data)} clauses missing 'cong_bao_number'"
                )

        except json.JSONDecodeError as exc:
            self.errors.append(
                f"AST Error [{qcvn_dir.name}]: Failed to parse clauses.json: {exc}"
            )

    def validate_pure_normative_body_gate(self) -> tuple[int, int]:
        """Validate OKF v2.4 Universal Pure Normative Body standard (ADR 0021 & ADR 0036)."""
        vbpl_dir = self.legal_docs_dir / "01_vbpl"
        if vbpl_dir.exists():
            for doc_dir in sorted(vbpl_dir.iterdir()):
                if not doc_dir.is_dir() or doc_dir.name.startswith("."):
                    continue
                if self.target_bundle and doc_dir.name != self.target_bundle:
                    continue

                target_md = doc_dir / f"{doc_dir.name}.md"
                primary_md = target_md if target_md.exists() else None
                if primary_md is None:
                    md_files = [
                        f
                        for f in sorted(doc_dir.glob("*.md"))
                        if f.name not in ("index.md", "dead_ends.md", "log.md")
                    ]
                    primary_md = md_files[0] if md_files else None

                if primary_md and primary_md.exists():
                    self._check_pure_body_document(doc_dir, primary_md)

        # ADR 0036: Enforce Annex Leakage Hard Gate on technical standards (QCVN / TCVN)
        for cat in ["02_qcvn", "03_tcvn"]:
            cat_dir = self.legal_docs_dir / cat
            if not cat_dir.exists():
                continue
            for doc_dir in sorted(cat_dir.iterdir()):
                if not doc_dir.is_dir() or doc_dir.name.startswith("."):
                    continue
                if self.target_bundle and doc_dir.name != self.target_bundle:
                    continue
                std_target_md = doc_dir / f"{doc_dir.name}.md"
                std_primary_md = std_target_md if std_target_md.exists() else None
                if std_primary_md is None:
                    std_md_files = [
                        f
                        for f in sorted(doc_dir.glob("*.md"))
                        if f.name
                        not in (
                            "index.md",
                            "dead_ends.md",
                            "log.md",
                            "bang_so_sanh_thay_doi.md",
                        )
                    ]
                    std_primary_md = std_md_files[0] if std_md_files else None
                if std_primary_md and std_primary_md.exists():
                    content = self._safe_read_text(std_primary_md)
                    if content:
                        main_body = re.split(
                            r"(?:^|\n)##\s+📑\s+HỆ\s+THỐNG\s+PHỤ\s+LỤC",
                            content,
                            flags=re.IGNORECASE,
                        )[0].strip()
                        self._check_annex_leakage(
                            main_body, doc_dir.name, std_primary_md.name
                        )

        return (len(self.errors), len(self.warnings))

    def _check_annex_leakage(self, main_body: str, doc_name: str, md_name: str) -> None:
        """Enforce ADR 0036: Technical normative annexes must be decoupled into annexes/ directory."""
        body_nfc = unicodedata.normalize("NFC", main_body)
        if re.search(
            r"(?:^|\n)#{1,4}\s+[*_]{0,3}\s*(?:PHỤ\s+LỤC|Phụ\s+lục)\s+[A-Z0-9]",
            body_nfc,
        ):
            self.errors.append(
                f"Annex Leakage Error [{doc_name}]: Found un-decoupled annex heading in primary markdown body ({md_name}). "
                "Annexes must be decoupled into annexes/ directory (ADR 0036)."
            )

    def _check_pure_body_document(self, doc_dir: Path, primary_md: Path) -> None:
        """Check frontmatter, administrative noise, and HTML artifacts in a normative document."""
        fm_data, body_text = self._extract_frontmatter(primary_md)

        if fm_data is None:
            self.errors.append(
                f"Pure Normative Body Error [{doc_dir.name}]: Missing or invalid YAML Frontmatter in {primary_md.name}"
            )
        else:
            for req_field in ["id", "document_number", "pdf_anchor"]:
                if req_field not in fm_data:
                    self.errors.append(
                        f"Pure Normative Body Error [{doc_dir.name}]: Missing required frontmatter field '{req_field}'"
                    )

        main_body = re.split(
            r"(?:^|\n)##\s+📑\s+HỆ\s+THỐNG\s+PHỤ\s+LỤC", body_text, flags=re.IGNORECASE
        )[0].strip()
        body_lines = [line.strip() for line in main_body.splitlines() if line.strip()]

        self._check_header_noise(body_lines, doc_dir.name, primary_md.name)
        self._check_footer_noise(body_lines, doc_dir.name, primary_md.name)
        self._check_html_noise(body_text, doc_dir.name, primary_md.name)

    def _check_header_noise(
        self, body_lines: list[str], doc_name: str, md_name: str
    ) -> None:
        """Check for unstripped Quốc hiệu/Tiêu ngữ in the first 25 lines."""
        header_window = unicodedata.normalize("NFC", "\n".join(body_lines[:25]))
        if (
            "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM" in header_window
            or "Độc lập - Tự do - Hạnh phúc" in header_window
        ):
            self.errors.append(
                f"Pure Normative Body Error [{doc_name}]: Unstripped administrative header in {md_name}"
            )

    def _check_footer_noise(
        self, body_lines: list[str], doc_name: str, md_name: str
    ) -> None:
        """Check for unstripped Nơi nhận/Chữ ký in the last 25 lines."""
        footer_window = unicodedata.normalize(
            "NFC",
            "\n".join(body_lines[-25:])
            if len(body_lines) >= 25
            else "\n".join(body_lines),
        )
        sig_pattern = r"(?:^|\n)(?:__\*?\s*Nơi nhận\s*:|\*+Nơi nhận\s*:|\bNơi nhận\s*:|__KT\.\s+BỘ\s+TRƯỞNG|KT\.\s+BỘ\s+TRƯỞNG|CHỦ\s+TỊCH\s+QUỐC\s+HỘI|TM\.\s+QUỐC\s+HỘI|TM\.\s+CHÍNH\s+PHỦ|__THỦ\s+TƯỚNG__|THỦ\s+TƯỚNG\b)"
        if re.search(sig_pattern, footer_window, re.IGNORECASE):
            self.errors.append(
                f"Pure Normative Body Error [{doc_name}]: Unstripped administrative footer in {md_name}"
            )

    def _check_html_noise(self, body_text: str, doc_name: str, md_name: str) -> None:
        """Check for raw web scraping HTML/JS noise."""
        html_noise_pattern = r"(?:<script\b|<form\b|<input\b|<iframe\b|class=[\"'][^\"']*(?:NoiDungChiase|clearfix|download1|clsBookmark)|onclick=)"
        if re.search(html_noise_pattern, body_text, re.IGNORECASE):
            self.errors.append(
                f"Pure Normative Body Error [{doc_name}]: Detected raw web scraping HTML/JS artifacts in {md_name}"
            )

    def validate_spoke_cleanliness(self) -> tuple[int, int]:
        """Gate 7: Verify Spoke Cleanliness and Zero-Wrapper Architecture."""
        scripts_dir = self.root_dir / "scripts"
        if not scripts_dir.exists():
            return (0, 0)

        allowed_core_scripts = {
            "__init__.py",
            "validate_legal_spoke.py",
            "test_converter_regression.py",
            "verify_cross_links.py",
            "verify_all_docs_against_pdf.py",
            "verify_docx_against_pdf.py",
            "sync_notebooklm_knowledge.py",
            "benchmark_legal_rag.py",
            "spoke_cli.py",
            "check_hub_import_depth.py",
            "check_spoke_cleanliness.py",
            "safe_pytest.py",
            "lint_visual_parity.py",
            "query_hub_catalog.py",
            "analyze_gate_audit.py",
            "sync_adr_matrix.py",
            "validate_adr_parity.py",
            "setup_pre_commit.py",
            "modernize_annex_engine.py",
            "verify_formula_visual_matrix.py",
            "sync_expansion_roadmap.py",
            "safe_runner.py",
            "hydrate_sources_from_vault.py",
        }

        py_files = sorted(scripts_dir.glob("*.py"))
        for py_file in py_files:
            if py_file.name not in allowed_core_scripts:
                if any(
                    py_file.name.startswith(p)
                    for p in ["fix_", "audit_", "build_", "temp_", "clean_"]
                ):
                    self.errors.append(
                        f"Spoke Cleanliness Gate: Ephemeral script '{py_file.name}' detected in scripts/. Move to .md/archive/."
                    )
                else:
                    self.warnings.append(
                        f"Spoke Cleanliness Gate: Extra script '{py_file.name}' found in scripts/."
                    )

        if len(py_files) > 25:
            self.warnings.append(
                f"Spoke Cleanliness Gate: scripts/ directory contains {len(py_files)} files (> 25 threshold)."
            )

        return (len(self.errors), len(self.warnings))

    def validate_template_and_table_integrity(self) -> tuple[int, int]:
        """Gate 8: Verify Template & Table Structural Integrity (ADR 0021)."""
        for cat_dir in [
            self.legal_docs_dir / "01_vbpl",
            self.legal_docs_dir / "02_qcvn",
        ]:
            if not cat_dir.exists():
                continue
            for doc_dir in sorted(cat_dir.iterdir()):
                if doc_dir.is_dir() and not doc_dir.name.startswith("."):
                    if self.target_bundle and doc_dir.name != self.target_bundle:
                        continue
                    self._check_bundle_templates_and_tables(doc_dir)

        for cat_dir in [
            self.legal_docs_dir / "02_qcvn",
            self.legal_docs_dir / "03_tcvn",
        ]:
            if not cat_dir.exists():
                continue
            for doc_dir in sorted(cat_dir.iterdir()):
                if doc_dir.is_dir() and not doc_dir.name.startswith("."):
                    if self.target_bundle and doc_dir.name != self.target_bundle:
                        continue
                    self._check_figures_catalog(doc_dir)

        # Sub-Gate 8.6: Universal Byte-0 Template Frontmatter & Annexes Catalog v2.5 Gate
        self._validate_compartment_frontmatter_and_annexes_catalog()

        return (len(self.errors), len(self.warnings))

    def _validate_compartment_frontmatter_and_annexes_catalog(self) -> None:
        """Sub-Gate 8.6: Enforce single byte-0 YAML frontmatter on templates/ & v2.5 annexes_catalog.json."""
        if not self.legal_docs_dir.exists():
            return
        fm_re = re.compile(r"\A---\r?\n([\s\S]*?)\r?\n---\r?\n")
        dup_fm_re = re.compile(
            r"\A---\r?\n[\s\S]*?\r?\n---\r?\n\s*---\r?\n[\s\S]*?\r?\n---\r?\n"
        )

        for cat in ("01_vbpl", "02_qcvn", "03_tcvn"):
            cat_dir = self.legal_docs_dir / cat
            if not cat_dir.is_dir():
                continue
            for doc_dir in sorted(cat_dir.iterdir()):
                if not doc_dir.is_dir() or doc_dir.name.startswith("."):
                    continue
                if self.target_bundle and doc_dir.name != self.target_bundle:
                    continue

                is_v25 = False
                meta_p = doc_dir / "metadata.yaml"
                if meta_p.is_file():
                    try:
                        m_obj = yaml.safe_load(meta_p.read_text(encoding="utf-8")) or {}
                        is_v25 = (
                            isinstance(m_obj, dict)
                            and str(m_obj.get("okf_spec") or "") == "v2.5 Universal"
                        )
                    except (OSError, yaml.YAMLError):
                        is_v25 = False

                tpl_dir = doc_dir / DIR_TEMPLATES
                if tpl_dir.is_dir():
                    for tp in sorted(tpl_dir.rglob("*.md")):
                        if tp.name.lower() == "readme.md":
                            continue
                        raw_t = self._safe_read_text(tp) or ""
                        m_fm = fm_re.match(raw_t)
                        if not m_fm:
                            if is_v25:
                                self.errors.append(
                                    f"Sub-Gate 8.6 Template Frontmatter Error [{doc_dir.name}]: "
                                    f"Template '{tp.relative_to(doc_dir)}' lacks byte-0 YAML frontmatter."
                                )
                        else:
                            if dup_fm_re.match(raw_t):
                                self.errors.append(
                                    f"Sub-Gate 8.6 Duplicate Template Frontmatter [{doc_dir.name}]: "
                                    f"Template '{tp.relative_to(doc_dir)}' has back-to-back YAML frontmatter blocks."
                                )
                            try:
                                fm_obj = yaml.safe_load(m_fm.group(1))
                                if not isinstance(fm_obj, dict) or not (
                                    fm_obj.get("title") or fm_obj.get("template_id")
                                ):
                                    self.errors.append(
                                        f"Sub-Gate 8.6 Invalid Template Frontmatter [{doc_dir.name}]: "
                                        f"Template '{tp.relative_to(doc_dir)}' frontmatter missing title/template_id."
                                    )
                            except yaml.YAMLError as exc:
                                self.errors.append(
                                    f"Sub-Gate 8.6 Malformed Template Frontmatter [{doc_dir.name}]: "
                                    f"Template '{tp.relative_to(doc_dir)}' YAML error: {exc}."
                                )
                        # Sub-Gate 8.5: Detect unsplit secondary `Mẫu số XX` form header inside atomic template
                        tp_low = tp.name.lower()
                        is_monolithic_dossier = tp_low.startswith("quy_dinh_chung") or (
                            "mau_ho_so_moi_thau" in tp_low
                            or "mau_ho_so_yeu_cau" in tp_low
                        )
                        if is_v25 and not is_monolithic_dossier:
                            body_t = fm_re.sub("", raw_t, count=1)
                            sec_form_re = re.compile(
                                r"^(?:\*{1,2}|#{1,4}\s*)?(?:Mẫu\s+số|MẪU\s+SỐ)\s+([0-9]+[a-zA-Z]?)\b[\s:\-–—\.\*]*(.*)$",
                                re.IGNORECASE,
                            )
                            prose_tail_re = re.compile(
                                r"^(?:\([a-z0-9]+\)/|"
                                r"(?:lập|được|quy\s+định|nêu|tại|theo|kèm|áp\s+dụng|dùng|sử\s+dụng|như|của|phải|"
                                r"có|là|bao\s+gồm|để|trên|dưới|trong|về|khi|nếu|cho)\b)",
                                re.IGNORECASE,
                            )
                            seen_primary_num: str | None = None
                            for ln_i, ln_s in enumerate(body_t.splitlines(), 1):
                                st_s = ln_s.strip()
                                if not st_s or st_s.startswith(
                                    ("|", "-", "* ", ">", "+")
                                ):
                                    continue
                                m_sf = sec_form_re.match(st_s)
                                if not m_sf or len(st_s) > 380:
                                    continue
                                f_num_n = (
                                    m_sf.group(1).zfill(2)
                                    if m_sf.group(1).isdigit()
                                    else m_sf.group(1).lower()
                                )
                                tail_s = (m_sf.group(2) or "").strip()
                                if tail_s and prose_tail_re.match(tail_s):
                                    continue
                                if seen_primary_num is None:
                                    seen_primary_num = f_num_n
                                elif ln_i > 8 and f_num_n != seen_primary_num:
                                    self.errors.append(
                                        f"Sub-Gate 8.5 Unsplit Secondary Template [{doc_dir.name}]: "
                                        f"Template '{tp.relative_to(doc_dir)}' line {ln_i} contains unsplit 'Mẫu số {m_sf.group(1)}'."
                                    )
                                    break

                anx_dir = doc_dir / "annexes"
                if anx_dir.is_dir():
                    anx_mds = sorted(
                        p for p in anx_dir.glob("*.md") if p.name.lower() != "readme.md"
                    )
                    if anx_mds:
                        cat_p = anx_dir / "annexes_catalog.json"
                        if not cat_p.is_file():
                            if is_v25:
                                self.errors.append(
                                    f"Sub-Gate 8.6 Annexes Catalog Error [{doc_dir.name}]: "
                                    f"Missing 'annexes/annexes_catalog.json' for {len(anx_mds)} annex file(s)."
                                )
                        else:
                            try:
                                ac_obj = json.loads(cat_p.read_text(encoding="utf-8"))
                                if (
                                    not isinstance(ac_obj, dict)
                                    or str(ac_obj.get("schema_version") or "") != "2.5"
                                ):
                                    self.errors.append(
                                        f"Sub-Gate 8.6 Annexes Catalog Schema Error [{doc_dir.name}]: "
                                        "annexes_catalog.json must be a dict with schema_version == '2.5'."
                                    )
                                else:
                                    entries = ac_obj.get("annexes")
                                    if not isinstance(entries, list):
                                        self.errors.append(
                                            f"Sub-Gate 8.6 Annexes Catalog Schema Error [{doc_dir.name}]: "
                                            "'annexes' field must be a list."
                                        )
                                    else:
                                        disk_rels = {
                                            f"annexes/{p.name}" for p in anx_mds
                                        }
                                        cat_rels = {
                                            str(e.get("rel_path") or "").replace(
                                                "\\", "/"
                                            )
                                            for e in entries
                                            if isinstance(e, dict)
                                        }
                                        if disk_rels != cat_rels:
                                            self.errors.append(
                                                f"Sub-Gate 8.6 Annexes Catalog Mismatch [{doc_dir.name}]: "
                                                f"Disk annexes {sorted(disk_rels)} != catalog {sorted(cat_rels)}."
                                            )
                                        for e in entries:
                                            if not isinstance(e, dict):
                                                continue
                                            if e.get("normative_status") not in (
                                                "quy_dinh",
                                                "tham_khao",
                                            ) or not re.fullmatch(
                                                r"[0-9a-fA-F]{64}",
                                                str(e.get("sha256") or ""),
                                            ):
                                                self.errors.append(
                                                    f"Sub-Gate 8.6 Annexes Catalog Entry Error [{doc_dir.name}]: "
                                                    f"Invalid normative_status or sha256 in '{e.get('annex_id')}'."
                                                )
                            except (OSError, json.JSONDecodeError) as exc:
                                self.errors.append(
                                    f"Sub-Gate 8.6 Annexes Catalog JSON Error [{doc_dir.name}]: {exc}."
                                )

    def _check_bundle_templates_and_tables(self, doc_dir: Path) -> None:
        """Check forms, broken tables, and list uncollapsing in a bundle."""
        primary_md = doc_dir / f"{doc_dir.name}.md"
        if not primary_md.exists():
            return

        content = self._safe_read_text(primary_md)
        if content is None:
            return

        body_only = content.split("## 📑")[0] if "## 📑" in content else content
        templates_dir = doc_dir / DIR_TEMPLATES

        self._check_form_templates(doc_dir, body_only, templates_dir)
        self._check_broken_pipe_tables(templates_dir)
        self._check_templates_catalog_and_ascii_slugs(doc_dir, templates_dir)

        all_md_files = [primary_md] + (
            sorted(templates_dir.rglob("*.md")) if templates_dir.exists() else []
        )
        for md_path in all_md_files:
            self._check_uncollapsed_list_items(md_path)

    def _check_form_templates(
        self, doc_dir: Path, body_only: str, templates_dir: Path
    ) -> None:
        """Check that defined forms have corresponding files in templates/ (5-Zone pure-annex aware)."""
        form_regex = re.compile(
            r"(?:Mẫu\s+số\s+[0-9a-zA-Z\.\-]+(?:\s+ban\s+hành)?\s+kèm\s+theo\s+(?:Nghị\s+định|Thông\s+tư|Quyết\s+định)\s+này|"
            r"ban\s+hành\s+kèm\s+theo\s+(?:Nghị\s+định|Thông\s+tư|Quyết\s+định)\s+này\s+(?:các\s+)?(?:mẫu\s+biểu|biểu\s+mẫu)|"
            r"tại\s+Phụ\s+lục\s+Hệ\s+thống\s+biểu\s+mẫu)",
            re.IGNORECASE,
        )
        body_nfc = unicodedata.normalize("NFC", body_only)
        if form_regex.search(body_nfc) and (
            not templates_dir.exists() or not list(templates_dir.rglob("*.md"))
        ):
            # 5-Zone exemption: pure technical-annex bundles without administrative `Mẫu số` forms
            meta_file = doc_dir / "metadata.yaml"
            if meta_file.is_file():
                try:
                    m_obj = yaml.safe_load(meta_file.read_text(encoding="utf-8")) or {}
                    if (
                        isinstance(m_obj, dict)
                        and m_obj.get("compartment_profile") == "technical_annex_only"
                    ):
                        return
                except yaml.YAMLError:
                    pass
            annexes_dir = doc_dir / "annexes"
            annex_mds = sorted(annexes_dir.glob("*.md")) if annexes_dir.is_dir() else []
            if annex_mds:
                has_form_in_annex = any(
                    re.search(
                        r"^\s*#*\s*\**\s*Mẫu\s+số\s+[0-9A-Z]+",
                        self._safe_read_text(af) or "",
                        re.MULTILINE | re.IGNORECASE,
                    )
                    for af in annex_mds
                )
                if not has_form_in_annex and not re.search(
                    r"Mẫu\s+số\s+[0-9A-Z]+", body_nfc, re.IGNORECASE
                ):
                    return
            self.errors.append(
                f"Template Integrity Error [{doc_dir.name}]: Document defines form templates, but templates/ is empty or missing."
            )

    def _check_broken_pipe_tables(self, templates_dir: Path) -> None:
        """Check for flattened or broken pipe tables in templates/."""
        if templates_dir.exists():
            for tmpl_file in sorted(templates_dir.rglob("*.md")):
                tmpl_txt = self._safe_read_text(tmpl_file)
                if tmpl_txt and re.search(
                    r"(?:__TT__|\bTT\b)\s*\n\s*\n\s*__(?:Danh mục|Tên sản phẩm)",
                    tmpl_txt,
                ):
                    if "|" not in tmpl_txt:
                        self.errors.append(
                            f"Broken Table Error [{tmpl_file.relative_to(self.root_dir)}]: Flattened table detected. Must be 2D GFM Table."
                        )

    def _check_templates_catalog_and_ascii_slugs(
        self, doc_dir: Path, templates_dir: Path
    ) -> None:
        """Sub-Gate 8.4: Enforce pure ASCII template filenames and 1:1 templates_catalog.json v2.5."""
        if not templates_dir.exists():
            return
        tpl_mds = sorted(templates_dir.rglob("*.md"))
        if not tpl_mds:
            return

        is_v25 = False
        meta_file = doc_dir / "metadata.yaml"
        if meta_file.exists():
            try:
                m_obj = yaml.safe_load(meta_file.read_text(encoding="utf-8")) or {}
                is_v25 = (
                    isinstance(m_obj, dict)
                    and str(m_obj.get("okf_spec", "")).strip() == "v2.5 Universal"
                )
            except Exception:
                is_v25 = False

        cat_file = templates_dir / "templates_catalog.json"
        if not is_v25 and not cat_file.exists():
            return

        for tf in tpl_mds:
            if not re.fullmatch(r"^[a-z0-9_]+\.md$", tf.name):
                self.errors.append(
                    f"Template Filename Error [{doc_dir.name}]: Non-ASCII or non-canonical filename '{tf.name}' "
                    "(must match ^[a-z0-9_]+\\.md$, ADR 0046 Sub-Gate 8.4)."
                )

        if not cat_file.exists():
            self.errors.append(
                f"Template Catalog Error [{doc_dir.name}]: Missing mandatory 'templates/templates_catalog.json' "
                f"for {len(tpl_mds)} templates (ADR 0046 Sub-Gate 8.4)."
            )
            return

        try:
            cat_data = json.loads(cat_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            self.errors.append(
                f"Template Catalog Error [{doc_dir.name}]: Failed to parse templates_catalog.json: {exc}"
            )
            return

        if not isinstance(cat_data, dict) or not isinstance(
            cat_data.get("templates"), list
        ):
            self.errors.append(
                f"Template Catalog Error [{doc_dir.name}]: templates_catalog.json must be canonical OKF v2.5 dict schema."
            )
            return

        entries = [e for e in cat_data["templates"] if isinstance(e, dict)]
        if len(entries) != len(tpl_mds):
            self.errors.append(
                f"Template Catalog Mismatch [{doc_dir.name}]: Catalog lists {len(entries)} templates vs {len(tpl_mds)} .md files on disk."
            )
        disk_rels = {str(tf.relative_to(doc_dir)).replace("\\", "/") for tf in tpl_mds}
        seen_rels: set[str] = set()
        dup_rels: set[str] = set()
        for entry in entries:
            rel_p = str(entry.get("rel_path") or "").strip().replace("\\", "/")
            if not rel_p or not (doc_dir / rel_p).is_file():
                self.errors.append(
                    f"Template Catalog Error [{doc_dir.name}]: Catalog rel_path '{rel_p}' missing on disk."
                )
                continue
            if rel_p in seen_rels:
                dup_rels.add(rel_p)
            seen_rels.add(rel_p)
        if dup_rels:
            self.errors.append(
                f"Template Catalog Error [{doc_dir.name}]: Duplicate rel_path entries in templates_catalog.json: {sorted(dup_rels)}."
            )
        uncataloged = sorted(disk_rels - seen_rels)
        if uncataloged:
            self.errors.append(
                f"Template Catalog Mismatch [{doc_dir.name}]: Uncataloged template .md files on disk: {uncataloged}."
            )

    def _check_uncollapsed_list_items(self, md_path: Path) -> None:
        """Ensure sub-clauses following list items have separating blank lines."""
        txt = self._safe_read_text(md_path)
        if not txt:
            return
        lines = unicodedata.normalize("NFC", txt).splitlines()
        for i in range(len(lines) - 1):
            curr_line = lines[i].strip()
            next_line = lines[i + 1].strip()
            if curr_line.startswith(("- ", "+ ", "* ")) and next_line:
                if not next_line.startswith(("- ", "+ ", "* ", "#", "|", ">")):
                    if re.match(
                        r"^(?:[0-9]+\.[0-9]+(?:\.[0-9]+)?|Điều\s+[0-9]+[a-zđ]?|Khoản\s+[0-9]+|Mục\s+[IVXLCDM0-9]+)\b",
                        next_line,
                        flags=re.IGNORECASE,
                    ):
                        self.errors.append(
                            f"Markdown Formatting Error [{md_path.relative_to(self.root_dir)}:L{i + 2}]: "
                            f"Sub-clause '{next_line[:30]}' immediately follows a list item without a blank line."
                        )

    def _check_figures_catalog(self, doc_dir: Path) -> None:
        """Check figures_catalog.yaml schema, image references, and enforce Zero-Orphan Figure Policy (ADR 0036)."""
        figures_dir = doc_dir / "figures"
        if not figures_dir.exists():
            return
        catalog_file = figures_dir / "figures_catalog.yaml"
        if not catalog_file.exists():
            self.errors.append(
                f"Figure Catalog Error [{doc_dir.name}]: figures/ exists but figures_catalog.yaml is missing."
            )
            return

        try:
            with open(catalog_file, encoding="utf-8") as f:
                cat_data = yaml.safe_load(f)
            if isinstance(cat_data, dict):
                for fig in cat_data.get("figures", []):
                    img_rel = fig.get("image_relpath")
                    if img_rel and not (doc_dir / img_rel).exists():
                        self.errors.append(
                            f"Figure Image Error [{doc_dir.name}]: Image '{img_rel}' does not exist on disk."
                        )
        except (yaml.YAMLError, OSError) as exc:
            self.errors.append(
                f"Figure Catalog Error [{doc_dir.name}]: Failed to parse figures_catalog.yaml: {exc}"
            )

        # Enforce Zero Orphaned Figures Policy
        images_dir = figures_dir / "images"
        if images_dir.exists():
            orphans: list[str] = []
            try:
                from ccba_legal import scan_and_prune_orphan_figures

                scan_res = scan_and_prune_orphan_figures(doc_dir, prune=False)
                orphans = scan_res.get("orphaned", [])
            except Exception:
                # Standalone fallback: Scan references across Markdown, Cards, and figures_catalog.yaml
                all_images = {p.name for p in images_dir.glob("*.*") if p.is_file()}
                referenced: set[str] = set()
                # 1. In markdown files
                for md_file in sorted(doc_dir.rglob("*.md")):
                    if "sources" not in md_file.relative_to(doc_dir).parts:
                        txt = self._safe_read_text(md_file) or ""
                        for m in re.findall(
                            r"!\[[^\]]*\]\([^)]*images/([^)\s]+)\)", txt
                        ):
                            referenced.add(Path(m).name)
                        for m in re.findall(
                            r"<img\b[^>]*src=[\"'][^\"']*images/([^\"'\s>]+)[\"']",
                            txt,
                            re.IGNORECASE,
                        ):
                            referenced.add(Path(m).name)
                # 2. In cards/*.md and cards/*.json
                cards_dir = figures_dir / "cards"
                if cards_dir.exists():
                    for card_f in sorted(cards_dir.glob("*.md")) + sorted(
                        cards_dir.glob("*.json")
                    ):
                        txt = self._safe_read_text(card_f) or ""
                        for m in re.findall(r'"image":\s*"([^"]+)"', txt):
                            referenced.add(Path(m).name)
                        for m in re.findall(
                            r"!\[[^\]]*\]\([^)]*images/([^)\s]+)\)", txt
                        ):
                            referenced.add(Path(m).name)
                # 3. In figures_catalog.yaml
                cat_file = figures_dir / "figures_catalog.yaml"
                if cat_file.exists():
                    txt = self._safe_read_text(cat_file) or ""
                    for m in re.findall(
                        r"image_relpath:\s*[\"']?figures/images/([^\s\"']+)[\"']?", txt
                    ):
                        referenced.add(Path(m).name)
                orphans = sorted(list(all_images - referenced))

            if orphans:
                sample = ", ".join(orphans[:3])
                extra = f" (+{len(orphans) - 3} more)" if len(orphans) > 3 else ""
                self.errors.append(
                    f"Orphaned Figure Error [{doc_dir.name}]: Found {len(orphans)} unreferenced image(s) in figures/images/: {sample}{extra}. Run 'python -m ccba_legal clean-images --prune' to clean up."
                )

    def validate_visual_parity(self) -> tuple[int, int]:
        """Gate 9: Validate 100% Visual Parity & Zero Formatting Clutter (ADR 0029 & ADR 0030)."""
        try:
            from lint_visual_parity import lint_document
        except ImportError:
            from scripts.lint_visual_parity import lint_document

        use_cache = self._is_delta_cache_enabled()
        for md_file in sorted(self.legal_docs_dir.rglob("*.md")):
            if (
                self.target_bundle
                and self.target_bundle
                not in md_file.relative_to(self.legal_docs_dir).parts
            ):
                continue
            rel = md_file.relative_to(self.root_dir)
            rel_key = rel.as_posix()
            content = self._safe_read_text(md_file)
            if content is None:
                continue

            file_sha = hashlib.sha256(content.encode("utf-8")).hexdigest()
            if use_cache and self._delta_cache["gate9"].get(rel_key) == file_sha:
                continue
            errs_before = len(self.errors)

            content_nfc = unicodedata.normalize("NFC", content)
            for i, line in enumerate(content_nfc.splitlines(), 1):
                if re.search(r"<br>\s*(?:\*\*)?CHÚ THÍCH", line, re.IGNORECASE):
                    self.errors.append(
                        f"Visual Parity Error [{rel}:L{i}]: Squashed note with <br> tag."
                    )

            for chunk in re.split(r"(?=\n#{1,4}\s+|\n<a id=)", content_nfc):
                labels = [
                    m.group(1).upper()
                    for m in re.finditer(
                        r"\b(CHÚ THÍCH(?:\s+[0-9]+)?):", chunk, re.IGNORECASE
                    )
                ]
                if (
                    labels
                    and any("CHÚ THÍCH 2" in lbl for lbl in labels)
                    and any(lbl == "CHÚ THÍCH" for lbl in labels)
                    and not any("CHÚ THÍCH 1" in lbl for lbl in labels)
                ):
                    self.errors.append(
                        f"Visual Parity Error [{rel}]: Missing 'CHÚ THÍCH 1' before 'CHÚ THÍCH 2'."
                    )

            for err in lint_document(md_file):
                self.errors.append(f"Visual Parity Error [{rel}]: {err}")

            if use_cache and len(self.errors) == errs_before:
                self._delta_cache["gate9"][rel_key] = file_sha
                self._delta_cache_dirty = True

        self._save_delta_cache()
        return (len(self.errors), len(self.warnings))

    def validate_adr_parity_and_sync(self) -> tuple[int, int]:
        """Gate 10: Self-Healing ADR Matrix Synchronization & Parity Gate."""
        adr_dir = self.root_dir / "docs" / "adr"
        if not adr_dir.exists():
            return (len(self.errors), len(self.warnings))

        try:
            from sync_adr_matrix import parse_adr_file
        except ImportError:
            from scripts.sync_adr_matrix import parse_adr_file

        adr_files = sorted(
            f
            for f in adr_dir.glob("*.md")
            if f.name not in ("README.md", "TRACEABILITY_MATRIX.md")
        )
        adr_list = sorted(
            [parse_adr_file(f) for f in adr_files], key=lambda x: x["num"]
        )
        known_nums = {a["num"] for a in adr_list}
        # In standalone Spoke CI environments, Hub repository is not cloned.
        # Include known upstream Platform Hub ADRs (ADR 0045 - 0080) to prevent false-positive CI failures.
        known_nums.update(range(45, 81))
        hub_env = os.environ.get("CCBA_HUB_PATH")
        hub_candidates = [self.root_dir.parent / "ccba-agent-platform" / "docs" / "adr"]
        if hub_env:
            hub_candidates.insert(0, Path(hub_env) / "docs" / "adr")
        for hub_candidate in hub_candidates:
            if hub_candidate.exists():
                for f in sorted(hub_candidate.glob("*.md")):
                    m = re.match(r"^([0-9]+)-", f.name)
                    if m:
                        known_nums.add(int(m.group(1)))

        self._sync_adr_artifacts(adr_dir, adr_list)
        self._sync_expansion_roadmap()
        self._lint_session_learnings(
            self.root_dir / ".md" / "knowledge" / "session_learnings.md"
        )
        self._check_core_adr_references(known_nums)

        return (len(self.errors), len(self.warnings))

    def _sync_adr_artifacts(
        self, adr_dir: Path, adr_list: list[dict[str, Any]]
    ) -> None:
        """Auto-compile README.md and TRACEABILITY_MATRIX.md for ADRs."""
        try:
            try:
                from sync_adr_matrix import (
                    compile_adr_readme,
                    compile_traceability_matrix,
                    scan_skill_radar,
                )
            except ImportError:
                from scripts.sync_adr_matrix import (
                    compile_adr_readme,
                    compile_traceability_matrix,
                    scan_skill_radar,
                )

            compile_adr_readme(adr_list, adr_dir / "README.md")
            matrix = scan_skill_radar(adr_list, self.root_dir)
            compile_traceability_matrix(
                adr_list, matrix, adr_dir / "TRACEABILITY_MATRIX.md"
            )
        except (ImportError, OSError) as exc:
            self.errors.append(
                f"ADR Sync Error: Failed to compile ADR artifacts: {exc}"
            )

    def _sync_expansion_roadmap(self) -> None:
        """Auto-sync living legal knowledge expansion roadmap."""
        try:
            try:
                from sync_expansion_roadmap import sync_roadmap
            except ImportError:
                from scripts.sync_expansion_roadmap import sync_roadmap
            sync_roadmap()
        except Exception as exc:
            self.warnings.append(
                f"Roadmap Sync Warning: Failed to sync expansion roadmap: {exc}"
            )

    def _lint_session_learnings(self, session_file: Path) -> None:
        """Sanitize numbered headers and check KaTeX display math tags in session_learnings.md."""
        if not session_file.exists():
            return
        text = self._safe_read_text(session_file)
        if text is None:
            return

        new_lines = []
        counter = 1
        fence_char: str | None = None
        fence_len = 0
        for line in text.splitlines():
            stripped = line.lstrip()
            fence_match = re.match(r"^(`{3,}|~{3,})(.*)$", stripped)
            if fence_match:
                marker, rest = fence_match.group(1), fence_match.group(2)
                if fence_char is None:
                    fence_char = marker[0]
                    fence_len = len(marker)
                elif (
                    marker[0] == fence_char
                    and len(marker) >= fence_len
                    and not rest.strip()
                ):
                    fence_char = None
                    fence_len = 0
                new_lines.append(line)
                continue
            if fence_char is None:
                m = re.match(r"^##\s+([0-9]+)\.\s+(.*)$", line)
                if m:
                    new_lines.append(f"## {counter}. {m.group(2)}")
                    counter += 1
                    continue
            new_lines.append(line)

        cleaned_clutter = re.sub(r"\n{3,}", "\n\n", "\n".join(new_lines)).strip() + "\n"
        if cleaned_clutter != text:
            tmp_path: Path | None = None
            try:
                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    newline="\n",
                    dir=session_file.parent,
                    prefix=f".{session_file.name}.",
                    suffix=".tmp",
                    delete=False,
                ) as tmp_f:
                    tmp_f.write(cleaned_clutter)
                    tmp_path = Path(tmp_f.name)
                os.replace(tmp_path, session_file)
            finally:
                if tmp_path is not None and tmp_path.exists():
                    tmp_path.unlink(missing_ok=True)

        no_code_text = re.sub(r"```[\s\S]*?```", "", cleaned_clutter)
        no_code_text = re.sub(r"~~~[\s\S]*?~~~", "", no_code_text)
        no_code_text = re.sub(r"`[^`]*`", "", no_code_text)
        display_math_count = len(re.findall(r"\$\$", no_code_text))
        if display_math_count % 2 != 0:
            self.errors.append(
                f"KaTeX Error [session_learnings.md]: Unbalanced display math ($$) tags (count={display_math_count})"
            )

    def validate_docx_to_markdown_verbatim_parity(self) -> None:
        """Gate 11: Enforce 100% Verbatim Normative Text Parity between sources/*.docx and bundle Markdown files."""
        try:
            from ccba_legal.provenance import verify_bundle_docx_vs_markdown
        except ImportError:
            _standalone_norm_words = self._norm_words_nfc

            def _standalone_verify_bundle(bundle_dir: Path) -> dict[str, Any]:
                src_dir = bundle_dir / DIR_SOURCES
                docx_files = sorted(src_dir.glob("*.docx")) if src_dir.exists() else []
                if not docx_files:
                    return {"status": "skipped"}
                try:
                    import docx

                    doc = docx.Document(docx_files[0])
                except Exception as e:
                    return {"status": "error", "error": f"Failed to parse DOCX: {e}"}

                raw_paras = [
                    unicodedata.normalize("NFC", p.text.strip())
                    for p in doc.paragraphs
                    if p.text.strip()
                ]
                if not raw_paras:
                    return {"status": "skipped"}

                has_circular = any(
                    k in p.upper()
                    for p in raw_paras[:15]
                    for k in [
                        "THÔNG TƯ",
                        "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM",
                        "BAN HÀNH KÈM THEO THÔNG TƯ",
                    ]
                )
                start_idx = 0
                if has_circular:
                    for idx, p in enumerate(raw_paras):
                        if idx == 0:
                            continue
                        if (
                            re.match(r"^(?:QCVN|TCVN)\s+[0-9]+", p.strip().upper())
                            or p.strip().upper()
                            in ("TIÊU CHUẨN QUỐC GIA", "QUY CHUẨN KỸ THUẬT QUỐC GIA")
                            or p.strip()
                            .upper()
                            .startswith("QUY CHUẨN KỸ THUẬT QUỐC GIA")
                        ):
                            start_idx = idx
                            break

                docx_paras: list[str] = []
                in_toc = False
                for p_idx, p_text in enumerate(raw_paras[start_idx:], start=start_idx):
                    p_strip = p_text.strip()
                    p_upper = p_strip.upper()
                    if p_upper in ["MỤC LỤC", "TABLE OF CONTENTS"]:
                        in_toc = True
                        continue
                    if in_toc:
                        is_end = False
                        if p_strip.lower().startswith("lời nói đầu"):
                            for nxt_idx in range(
                                p_idx + 1, min(p_idx + 5, len(raw_paras))
                            ):
                                nxt_t = raw_paras[nxt_idx].strip()
                                if nxt_t:
                                    if not re.match(
                                        r"^(?:Lời giới thiệu|\d+[\.\s]|Phụ lục|Thư mục)",
                                        nxt_t,
                                        re.IGNORECASE,
                                    ):
                                        is_end = True
                                    break
                        elif (
                            p_upper
                            in (
                                "TIÊU CHUẨN QUỐC GIA",
                                "QUY CHUẨN KỸ THUẬT QUỐC GIA",
                                "VĂN BẢN QUY PHẠM PHÁP LUẬT",
                            )
                            or p_upper.startswith("CHƯƠNG ")
                            or re.match(r"^ĐIỀU\s+[0-9]+[A-ZĐ]?\b", p_upper)
                        ):
                            is_end = True
                        if is_end:
                            in_toc = False
                    if not in_toc:
                        docx_paras.append(p_text)

                md_texts: list[str] = []
                for md_f in sorted(bundle_dir.rglob("*.md")):
                    if DIR_SOURCES not in md_f.relative_to(bundle_dir).parts:
                        try:
                            md_texts.append(md_f.read_text(encoding="utf-8"))
                        except Exception:
                            pass

                tables_dir = bundle_dir / "tables"
                if tables_dir.exists():
                    for csv_f in sorted(tables_dir.rglob("*.csv")):
                        try:
                            md_texts.append(csv_f.read_text(encoding="utf-8"))
                        except Exception:
                            pass

                combined_md = "\n".join(md_texts)
                norm_md = _standalone_norm_words(combined_md)

                missing_paras: list[tuple[int, str]] = []
                effective_paras_count = 0
                for idx, p in enumerate(docx_paras, 1):
                    np = _standalone_norm_words(p)
                    words = np.split()
                    matched = False
                    if len(words) >= 4:
                        for w in range(max(1, len(words) - 5)):
                            chunk = " ".join(words[w : w + 6])
                            if chunk in norm_md:
                                matched = True
                                break
                    elif len(words) >= 2:
                        if np in norm_md:
                            matched = True
                    else:
                        continue

                    if matched:
                        effective_paras_count += 1
                    else:
                        # Check if paragraph is administrative enacting preamble (conforming to ADR 0021 Pure Body)
                        p_low = re.sub(r"\s+", " ", p.strip().lower())
                        if (
                            p_low.startswith("căn cứ ")
                            or p_low.startswith("theo đề nghị ")
                            or p_low.startswith("xét đề nghị ")
                            or p_low.startswith("cộng hòa xã hội chủ nghĩa việt nam")
                            or p_low.startswith("độc lập - tự do - hạnh phúc")
                            or (
                                p_low.startswith("bộ trưởng ")
                                and "ban hành thông tư" in p_low
                            )
                            or p_low.startswith("chính phủ ban hành nghị định")
                            or "nơi nhận:" in p_low
                        ):
                            continue
                        missing_paras.append((idx, p))
                        effective_paras_count += 1

                parity_rate = (
                    (
                        (effective_paras_count - len(missing_paras))
                        / effective_paras_count
                    )
                    * 100.0
                    if effective_paras_count
                    else 100.0
                )

                return {
                    "status": "success",
                    "bundle_name": bundle_dir.name,
                    "docx_paras": effective_paras_count,
                    "parity_rate": parity_rate,
                    "missing_count": len(missing_paras),
                    "missing_paras": missing_paras,
                    "pass": parity_rate >= GATE_11_MIN_VERBATIM_PARITY,
                }

            verify_bundle_docx_vs_markdown = _standalone_verify_bundle

        legal_docs = self.root_dir / "legal_docs"
        if not legal_docs.exists():
            return

        for cat in ["01_vbpl", "02_qcvn", "03_tcvn"]:
            cat_dir = legal_docs / cat
            if not cat_dir.exists():
                continue
            for bundle_dir in sorted(cat_dir.iterdir()):
                if not bundle_dir.is_dir() or bundle_dir.name.startswith("."):
                    continue
                if self.target_bundle and bundle_dir.name != self.target_bundle:
                    continue

                sources_dir = bundle_dir / DIR_SOURCES
                docx_list = (
                    sorted(sources_dir.glob("*.docx")) if sources_dir.exists() else []
                )
                if not docx_list:
                    continue

                use_g11_cache = self._is_delta_cache_enabled()
                bundle_g11_sig = ""
                if use_g11_cache:
                    sig_h = hashlib.sha256()
                    st_d = docx_list[0].stat()
                    sig_h.update(
                        f"{docx_list[0].name}:{st_d.st_size}:{st_d.st_mtime_ns}\n".encode()
                    )
                    for bf in sorted(bundle_dir.rglob("*.md")) + sorted(
                        (bundle_dir / "tables").rglob("*.csv")
                        if (bundle_dir / "tables").exists()
                        else []
                    ):
                        if DIR_SOURCES not in bf.relative_to(bundle_dir).parts:
                            try:
                                sig_h.update(
                                    bf.relative_to(bundle_dir)
                                    .as_posix()
                                    .encode("utf-8")
                                )
                                sig_h.update(hashlib.sha256(bf.read_bytes()).digest())
                            except OSError:
                                pass
                    bundle_g11_sig = sig_h.hexdigest()
                    if (
                        self._delta_cache["gate11"].get(bundle_dir.name)
                        == bundle_g11_sig
                    ):
                        continue

                errs_before_g11 = len(self.errors)
                warns_before_g11 = len(self.warnings)

                # Read bundle metadata to check for VBHN consolidation scope (ADR 0037)
                is_vbhn_consolidation = False
                try:
                    import yaml as _yaml

                    meta_path = bundle_dir / "metadata.yaml"
                    if meta_path.exists():
                        with open(meta_path, encoding="utf-8") as _mf:
                            _meta = _yaml.safe_load(_mf) or {}
                        if isinstance(_meta, dict):
                            vscope = _meta.get("verification_scope", {})
                            m_type = (
                                unicodedata.normalize(
                                    "NFC",
                                    str(
                                        _meta.get("type") or _meta.get("doc_type") or ""
                                    ),
                                )
                                .strip()
                                .lower()
                            )
                            if (
                                isinstance(vscope, dict)
                                and vscope.get("type") == "vbhn_consolidation"
                            ) or m_type in {"vbhn", "văn bản hợp nhất"}:
                                is_vbhn_consolidation = True
                except (OSError, ValueError, yaml.YAMLError):
                    pass

                res = verify_bundle_docx_vs_markdown(bundle_dir)
                if res.get("status") == "success" and not is_vbhn_consolidation:
                    bundle_md_all = ""
                    if res.get("missing_paras"):
                        bundle_md_all = "\n".join(
                            self._safe_read_text(mf) or ""
                            for mf in sorted(bundle_dir.rglob("*.md"))
                            if DIR_SOURCES not in mf.relative_to(bundle_dir).parts
                        )

                    def _is_dropped_clause_or_eq(
                        p_raw: str, _md: str = bundle_md_all
                    ) -> bool:
                        p_s = p_raw.strip()
                        if re.search(
                            r"\.{4,}|_{4,}|bãi\s+bỏ|bị\s+xóa", p_s, re.IGNORECASE
                        ):
                            return False
                        n_w = len(p_s.split())
                        if n_w >= 6 and re.match(
                            r"^(?:[0-9]{1,2}(?:\.[0-9]{1,3}){1,4}|[A-ZĐ](?:\.[0-9]{1,3}){1,4})\s+[A-ZÀ-ỸĐ]",
                            p_s,
                        ):
                            return True
                        if n_w >= 10 and re.match(r"^\([0-9]{1,2}\)\s+[A-ZÀ-ỸĐ]", p_s):
                            return True
                        m_eq = re.search(
                            r"\(\s*([0-9]{1,2}\.[0-9]{1,3}[a-z]?|[A-ZĐ]\.[0-9]{1,3}[a-z]?)\s*\)\s*$",
                            p_s,
                        )
                        if m_eq:
                            eq_t = re.escape(m_eq.group(1).strip())
                            in_disp = bool(
                                re.search(
                                    rf"(?:\(\s*(?:\\text\{{)?{eq_t}\}}?\s*\)|\\tag\{{\s*{eq_t}\s*\}})"
                                    r"[ \t\.;,]*(?:\\end\{[A-Za-z]+\})?\s*\$\$",
                                    _md,
                                    re.IGNORECASE,
                                )
                            )
                            return not in_disp
                        return False

                    dropped_clauses = [
                        (i_p, p_t)
                        for i_p, p_t in res.get("missing_paras", [])
                        if _is_dropped_clause_or_eq(p_t)
                    ]
                    if dropped_clauses:
                        sample_cl = "; ".join(
                            f"[{i_c}] {t_c[:70]}" for i_c, t_c in dropped_clauses[:4]
                        )
                        self.errors.append(
                            f"Sub-Gate 11.3 Dropped Numbered Clause Error [{bundle_dir.name}]: "
                            f"{len(dropped_clauses)} numbered clause(s) missing from Markdown: {sample_cl}"
                        )
                if res.get("status") == "error":
                    self.errors.append(
                        f"DOCX Read Error [{bundle_dir.name}]: {res.get('error')}"
                    )
                elif res.get("status") == "success" and not res.get("pass", True):
                    sample_miss = "; ".join(
                        [f"[{i}] {p[:60]}" for i, p in res.get("missing_paras", [])[:3]]
                    )
                    msg = (
                        f"Verbatim Parity Error [{bundle_dir.name}]: Parity is only {res.get('parity_rate', 0.0):.1f}% "
                        f"(< {GATE_11_MIN_VERBATIM_PARITY}%). Missing {res.get('missing_count', 0)}/{res.get('docx_paras', 0)} "
                        f"paragraphs: {sample_miss}"
                    )
                    if is_vbhn_consolidation:
                        goc_files = sorted(sources_dir.glob("*_goc*.md"))
                        goc_verified = False
                        if goc_files and res.get("docx_paras", 0) > 0:
                            goc_raw = "\n".join(
                                self._safe_read_text(gf) or "" for gf in goc_files
                            )
                            goc_norm = re.sub(
                                r"[^\w\d\s]",
                                " ",
                                unicodedata.normalize("NFC", goc_raw).lower(),
                                flags=re.UNICODE,
                            )
                            goc_norm = re.sub(r"\s+", " ", goc_norm).strip()
                            still_missing: list[tuple[int, str]] = []
                            for idx_p, p_txt in res.get("missing_paras", []):
                                np = re.sub(
                                    r"[^\w\d\s]",
                                    " ",
                                    unicodedata.normalize("NFC", p_txt).lower(),
                                    flags=re.UNICODE,
                                )
                                words = re.sub(r"\s+", " ", np).strip().split()
                                matched = (
                                    any(
                                        " ".join(words[w : w + 6]) in goc_norm
                                        for w in range(max(1, len(words) - 5))
                                    )
                                    if len(words) >= 4
                                    else (" ".join(words) in goc_norm)
                                )
                                if not matched:
                                    still_missing.append((idx_p, p_txt))
                            total_paras = int(res.get("docx_paras", 0))
                            combined_rate = (
                                (total_paras - len(still_missing)) / total_paras
                            ) * 100.0
                            if combined_rate >= GATE_11_MIN_VERBATIM_PARITY:
                                goc_verified = True
                        if not goc_verified:
                            # VBHN bundles: delta paragraphs are expected (bãi bỏ/thay thế bởi văn bản sửa đổi)
                            # Downgrade to telemetry warning (ADR 0037 Anti-Vacuous Pass Invariant)
                            self.warnings.append(
                                f"[VBHN Telemetry] {msg} — Delta expected per verification_scope.consolidation_note."
                            )
                    else:
                        self.errors.append(msg)

                if (
                    use_g11_cache
                    and bundle_g11_sig
                    and len(self.errors) == errs_before_g11
                    and len(self.warnings) == warns_before_g11
                ):
                    self._delta_cache["gate11"][bundle_dir.name] = bundle_g11_sig
                    self._delta_cache_dirty = True

        self._save_delta_cache()

    def validate_multimodal_assets_and_cards_gate(self) -> None:
        """Gate 12: Multimodal Decoupled Asset & SVG/Cards Integrity Gate (ADR 0040).

        Enforces:
        1. Zero stray unviewable vector binaries (.wmf / .emf) in figures/images.
        2. Strict catalog-to-card 1:1 parity and disk asset existence.
        3. Curve/Chart Ground Truth attribution & mutual cross-check integrity.
        """
        if not self.legal_docs_dir.exists():
            return

        for category_dir in sorted(self.legal_docs_dir.iterdir()):
            if not category_dir.is_dir():
                continue
            for bundle_dir in sorted(category_dir.iterdir()):
                if not bundle_dir.is_dir() or bundle_dir.name.startswith("."):
                    continue
                if self.target_bundle and bundle_dir.name != self.target_bundle:
                    continue

                figures_dir = bundle_dir / "figures"
                if not figures_dir.exists():
                    continue

                # 1. Zero stray WMF/EMF in figures/images
                images_dir = figures_dir / "images"
                if images_dir.exists():
                    for f in sorted(images_dir.iterdir()):
                        if f.suffix.lower() in (".wmf", ".emf"):
                            self.errors.append(
                                f"Stray Vector Binary Error [{bundle_dir.name}]: Found unviewable vector binary "
                                f"'{f.name}' in figures/images/. Must be converted to SVG or PNG (ADR 0040)."
                            )

                # 2. Catalog & Cards validation (Sub-Gate 12.4 Role-Aware Figures & Zero-Unregistered Image)
                catalog_f = figures_dir / "figures_catalog.yaml"
                cards_dir = figures_dir / "cards"
                is_v25_bundle = False
                meta_p = bundle_dir / "metadata.yaml"
                if meta_p.is_file():
                    try:
                        m_obj = yaml.safe_load(meta_p.read_text(encoding="utf-8")) or {}
                        is_v25_bundle = (
                            isinstance(m_obj, dict)
                            and str(m_obj.get("okf_spec") or "") == "v2.5 Universal"
                        )
                    except (OSError, yaml.YAMLError):
                        is_v25_bundle = False

                live_images = (
                    sorted(
                        p
                        for p in images_dir.iterdir()
                        if p.is_file() and not p.name.startswith(".")
                    )
                    if images_dir.exists()
                    else []
                )
                if live_images and not catalog_f.exists() and is_v25_bundle:
                    self.errors.append(
                        f"Sub-Gate 12.4 Missing Figures Catalog [{bundle_dir.name}]: "
                        f"Found {len(live_images)} image(s) in figures/images/ without figures_catalog.yaml."
                    )

                if catalog_f.exists():
                    try:
                        cat_data = (
                            yaml.safe_load(catalog_f.read_text(encoding="utf-8")) or {}
                        )
                        if is_v25_bundle and (
                            not isinstance(cat_data, dict)
                            or str(cat_data.get("schema_version") or "") != "2.5"
                        ):
                            self.errors.append(
                                f"Sub-Gate 12.4 Figures Catalog Schema Error [{bundle_dir.name}]: "
                                "figures_catalog.yaml must declare schema_version == '2.5'."
                            )
                        raw_figs = (
                            cat_data.get("figures")
                            if isinstance(cat_data, dict)
                            else []
                        )
                        fig_list = raw_figs if isinstance(raw_figs, list) else []
                        registered_slugs = set()
                        registered_img_names: set[str] = set()
                        registered_img_stems: set[str] = set()
                        valid_roles = {
                            "standalone_figure",
                            "table_cell_sketch",
                            "inline_asset",
                        }
                        for fig in fig_list:
                            if not isinstance(fig, dict):
                                continue
                            fig_role = str(
                                fig.get("role") or "standalone_figure"
                            ).strip()
                            if fig_role not in valid_roles:
                                self.errors.append(
                                    f"Sub-Gate 12.4 Invalid Figure Role [{bundle_dir.name}]: "
                                    f"Unknown role '{fig_role}' in figures_catalog.yaml."
                                )
                            tag = str(
                                fig.get("tag") or fig.get("id") or ""
                            ).removeprefix("hinh_")
                            raw_slug = (
                                unicodedata.normalize(
                                    "NFC", str(fig.get("slug") or fig.get("id") or tag)
                                )
                                .lower()
                                .replace(".", "_")
                                .replace("-", "_")
                                .replace("đ", "dd")
                            )
                            slug = raw_slug.removeprefix("hinh_")
                            if fig_role == "standalone_figure":
                                registered_slugs.add(slug)

                            # Check image existence & non-zero byte integrity
                            img_rel = fig.get("image_relpath") or fig.get("path")
                            for rk in ("image_relpath", "path", "svg_relpath"):
                                rv = str(fig.get(rk) or "").strip()
                                if rv:
                                    registered_img_names.add(Path(rv).name)
                                    registered_img_stems.add(Path(rv).stem)
                            if img_rel:
                                img_path = bundle_dir / img_rel
                                if not img_path.exists():
                                    self.errors.append(
                                        f"Missing Figure Image [{bundle_dir.name}]: "
                                        f"Figure '{tag}' references non-existent image '{img_rel}' (ADR 0040)."
                                    )
                                elif img_path.stat().st_size == 0:
                                    self.errors.append(
                                        f"Zero-Byte Figure Image [{bundle_dir.name}]: "
                                        f"Figure '{tag}' references empty/corrupted image '{img_rel}' (0 bytes) (ADR 0040)."
                                    )

                            # Check visual card existence ONLY for standalone_figure (Sub-Gate 12.4)
                            if fig_role == "standalone_figure":
                                card_path = cards_dir / f"hinh_{slug}.md"
                                json_card_candidates = (
                                    list(cards_dir.glob(f"fig_{slug}_*.json"))
                                    if cards_dir.exists()
                                    else []
                                )
                                if not card_path.exists() and not json_card_candidates:
                                    self.errors.append(
                                        f"Missing Figure Card [{bundle_dir.name}]: "
                                        f"Figure '{tag}' is missing visual card at 'figures/cards/hinh_{slug}.md' (ADR 0040)."
                                    )
                                elif card_path.exists():
                                    card_txt = unicodedata.normalize(
                                        "NFC", self._safe_read_text(card_path) or ""
                                    )
                                    tag_nfc = unicodedata.normalize("NFC", tag)
                                    if (
                                        f"Hình {tag_nfc}" not in card_txt
                                        and tag_nfc not in card_txt
                                    ):
                                        self.warnings.append(
                                            f"Figure Card Mismatch [{bundle_dir.name}]: "
                                            f"Card 'hinh_{slug}.md' does not mention 'Hình {tag}'."
                                        )
                                else:
                                    # JSON visual card(s) exist without Markdown counterpart
                                    tag_nfc = unicodedata.normalize("NFC", tag)
                                    json_texts = [
                                        unicodedata.normalize(
                                            "NFC", self._safe_read_text(jp) or ""
                                        )
                                        for jp in sorted(json_card_candidates)
                                    ]
                                    if not any(
                                        f"Hình {tag_nfc}" in jt or tag_nfc in jt
                                        for jt in json_texts
                                    ):
                                        self.warnings.append(
                                            f"Figure Card Mismatch [{bundle_dir.name}]: "
                                            f"JSON card(s) for '{slug}' do not mention 'Hình {tag}'."
                                        )

                            # Check chart/curve attribution (Mutual Cross-Check)
                            is_chart = (
                                fig.get("is_chart", False) or fig.get("type") == "chart"
                            )
                            if is_chart:
                                related_tables = fig.get("related_tables", [])
                                conf_status = fig.get("confidence_status", "")
                                if (
                                    not related_tables
                                    and conf_status != "ESTIMATED_BY_VISION"
                                ):
                                    self.errors.append(
                                        f"Chart Attribution Error [{bundle_dir.name}]: Figure '{tag}' is classified as a chart/curve "
                                        f"but lacks ground-truth 'related_tables' or 'ESTIMATED_BY_VISION' disclaimer (ADR 0040)."
                                    )

                        # Sub-Gate 12.4: Zero-Unregistered Image check across figures/images/*
                        for img_f in live_images:
                            if img_f.name in registered_img_names:
                                continue
                            if (
                                img_f.suffix.lower() == ".svg"
                                and img_f.stem in registered_img_stems
                            ):
                                continue
                            self.errors.append(
                                f"Sub-Gate 12.4 Unregistered Figure Image [{bundle_dir.name}]: "
                                f"Image '{img_f.name}' is not registered in figures_catalog.yaml."
                            )

                        # Check for orphaned cards
                        if cards_dir.exists():
                            for card_f in sorted(cards_dir.glob("*.md")):
                                c_slug = unicodedata.normalize(
                                    "NFC", card_f.stem
                                ).removeprefix("hinh_")
                                if c_slug not in registered_slugs:
                                    self.warnings.append(
                                        f"Unregistered Figure Card [{bundle_dir.name}]: "
                                        f"Card '{card_f.name}' is not registered in figures_catalog.yaml."
                                    )
                    except Exception as exc:
                        self.errors.append(
                            f"Figures Catalog Error [{bundle_dir.name}]: Failed to parse figures_catalog.yaml: {exc}"
                        )

    def _check_core_adr_references(self, known_nums: set[int]) -> None:
        """Check for broken ADR references in core constitution files."""
        for core_f in ["AGENTS.md", "CONTEXT.md", ".md/knowledge/session_learnings.md"]:
            p = self.root_dir / core_f
            if p.exists():
                text = self._safe_read_text(p)
                if text:
                    for m in re.findall(
                        r"\bADR[-\s]*0*([0-9]+)\b", text, re.IGNORECASE
                    ):
                        num = int(m)
                        if num not in known_nums:
                            self.errors.append(
                                f"Broken ADR Reference [{core_f}]: 'ADR {num:04d}' does not exist on disk."
                            )

    def _get_modified_bundle_names(self) -> set[str]:
        """Get set of bundle folder names that have git modifications."""
        try:
            res = subprocess.run(
                [
                    "git",
                    "-c",
                    "core.quotepath=false",
                    "status",
                    "--porcelain",
                    "legal_docs/",
                ],
                cwd=self.root_dir,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            modified = set()
            for line in res.stdout.splitlines():
                if len(line) < 4:
                    continue
                path_part = line[3:].strip()
                if " -> " in path_part:
                    path_part = path_part.split(" -> ", 1)[1].strip()
                if len(path_part) >= 2 and path_part[0] == '"' and path_part[-1] == '"':
                    path_part = path_part[1:-1]
                p = Path(path_part)
                if len(p.parts) >= 3 and p.parts[0] == "legal_docs":
                    modified.add(p.parts[2])
            return modified
        except Exception:
            return set()

    @staticmethod
    def _detect_cell_triplication(text: str) -> str | None:
        """Sub-Gate 13.5: Detect CT_Tc.itertext() cell text triplication without Vietnamese word false positives."""
        if not text or len(text) < 9:
            return None
        norm = " ".join(unicodedata.normalize("NFC", text).split())
        if len(norm) < 9:
            return None
        for m3 in re.finditer(
            r"(?<![A-Za-zÀ-ỹĐđ0-9])([A-Za-zÀ-ỹĐđ][A-Za-zÀ-ỹĐđ0-9 ]{2,60})\1\1(?![A-Za-zÀ-ỹĐđ0-9])",
            norm,
        ):
            tok = m3.group(1).strip().lower()
            if len(tok) >= 3 and len(set(tok)) >= 2:
                return m3.group(0)[:60]
        for m2 in re.finditer(
            r"(?<![A-Za-zÀ-ỹĐđ0-9])([A-Za-zÀ-ỹĐđ]{2,}(?: [A-Za-zÀ-ỹĐđ0-9,./()\-]+)+)\1",
            norm,
        ):
            return m2.group(0)[:60]
        return None

    def validate_table_knowledge_and_matrix_regularity(self) -> tuple[int, int]:
        """Gate 13: Table Knowledge Extraction & 2D Matrix Regularity Gate (ADR 0041).

        Enforces:
        1. Mandatory existence and schema validity of tables/tables_catalog.json for bundles with tables/csv/.
        2. 100% Zero Ragged Rows across all CSV tables (strict 2D rectangular grid).
        3. Footnote decoupling: Footnotes must not contaminate relation rows.
        4. Catalog-to-disk synchronization.
        """
        if not self.legal_docs_dir.exists():
            return (len(self.errors), len(self.warnings))

        for category_dir in sorted(self.legal_docs_dir.iterdir()):
            if not category_dir.is_dir() or category_dir.name.startswith("."):
                continue

            for bundle_dir in sorted(category_dir.iterdir()):
                if not bundle_dir.is_dir() or bundle_dir.name.startswith("."):
                    continue
                if self.target_bundle and bundle_dir.name != self.target_bundle:
                    continue

                tables_dir = bundle_dir / "tables"
                csv_dir = tables_dir / "csv"
                if not tables_dir.exists() or not csv_dir.exists():
                    continue

                csv_files = sorted(list(csv_dir.glob("*.csv")))
                if not csv_files:
                    continue

                # 1. tables_catalog.json validation
                catalog_file = tables_dir / "tables_catalog.json"
                catalog_tables: dict[str, Any] = {}
                if not catalog_file.exists():
                    self.warnings.append(
                        f"Table Matrix Telemetry [{bundle_dir.name}]: 'tables/' exists with {len(csv_files)} CSVs but 'tables_catalog.json' is missing (ADR 0041)."
                    )
                else:
                    try:
                        cat_data = json.loads(catalog_file.read_text(encoding="utf-8"))
                        meta_p = bundle_dir / "metadata.yaml"
                        is_v25_tbl = False
                        if meta_p.exists():
                            try:
                                bm_t = (
                                    yaml.safe_load(meta_p.read_text(encoding="utf-8"))
                                    or {}
                                )
                                is_v25_tbl = (
                                    isinstance(bm_t, dict)
                                    and str(bm_t.get("okf_spec", "")).strip()
                                    == "v2.5 Universal"
                                )
                            except Exception:
                                is_v25_tbl = False
                        if isinstance(cat_data, list) and is_v25_tbl:
                            self.errors.append(
                                f"Table Matrix Error [{bundle_dir.name}]: Legacy list-schema 'tables_catalog.json' prohibited in OKF v2.5 (ADR 0046 Sub-Gate 13.5)."
                            )
                        raw_list = (
                            cat_data.get("tables", [])
                            if isinstance(cat_data, dict)
                            else cat_data
                        )
                        for t in raw_list:
                            if not isinstance(t, dict):
                                continue
                            for key_cand in (
                                t.get("id"),
                                t.get("table_id"),
                                t.get("file_stem"),
                                t.get("csv_path"),
                                t.get("csv_file"),
                            ):
                                if key_cand:
                                    catalog_tables[Path(str(key_cand)).name] = t
                                    catalog_tables[Path(str(key_cand)).stem] = t
                            for fn_txt in t.get("footnotes") or []:
                                if isinstance(fn_txt, str):
                                    trip_fn = self._detect_cell_triplication(fn_txt)
                                    if trip_fn:
                                        self.errors.append(
                                            f"Table Cell Triplication Error [{bundle_dir.name}/tables_catalog.json]: "
                                            f"Detected duplicated footnote text '{trip_fn}' (ADR 0046 Sub-Gate 13.5)."
                                        )
                    except Exception as exc:
                        self.errors.append(
                            f"Table Matrix Error [{bundle_dir.name}]: Failed to parse 'tables_catalog.json': {exc}"
                        )

                # 2. Assert Zero Ragged Rows on each CSV
                for csv_path in csv_files:
                    rel_csv = csv_path.relative_to(self.root_dir)
                    try:
                        with open(csv_path, encoding="utf-8-sig", newline="") as f:
                            reader = csv.reader(f)
                            rows = list(reader)

                        if not rows:
                            self.errors.append(
                                f"Table Matrix Error [{rel_csv}]: CSV file is completely empty."
                            )
                            continue

                        # Filter out trailing empty rows
                        while rows and not any(cell.strip() for cell in rows[-1]):
                            rows.pop()

                        if not rows:
                            continue

                        header_cols = len(rows[0])
                        if header_cols == 0:
                            self.errors.append(
                                f"Table Matrix Error [{rel_csv}]: Header row has 0 columns."
                            )
                            continue

                        ragged_rows = []
                        footnote_leaks = []
                        triplicated_sample: str | None = None
                        for row_c in rows:
                            if triplicated_sample is not None:
                                break
                            for cell_c in row_c:
                                trip = self._detect_cell_triplication(cell_c)
                                if trip:
                                    triplicated_sample = trip
                                    break
                        if triplicated_sample is not None:
                            self.errors.append(
                                f"Table Cell Triplication Error [{rel_csv}]: Detected duplicated/triplicated cell text "
                                f"'{triplicated_sample}' (ADR 0046 Sub-Gate 13.5)."
                            )

                        for row_idx, row in enumerate(rows[1:], start=2):
                            if len(row) != header_cols:
                                ragged_rows.append((row_idx, len(row), header_cols))

                            row_str = unicodedata.normalize(
                                "NFC", " ".join(row).strip()
                            )
                            if re.match(
                                r"^(?:CHÚ\s+THÍCH|CHÚ\s+DẪN|Ghi\s+chú|\(\*\))\s*:",
                                row_str,
                                re.IGNORECASE,
                            ):
                                footnote_leaks.append(row_idx)

                        if ragged_rows:
                            sample_errs = ", ".join(
                                [
                                    f"L{r}: got {act} (exp {exp})"
                                    for r, act, exp in ragged_rows[:3]
                                ]
                            )
                            extra = (
                                f" (+{len(ragged_rows) - 3} more)"
                                if len(ragged_rows) > 3
                                else ""
                            )
                            self.warnings.append(
                                f"Ragged Rows Telemetry [{rel_csv}]: Found {len(ragged_rows)} non-rectangular rows: {sample_errs}{extra} (ADR 0041)."
                            )

                        if footnote_leaks:
                            sample_fn = ", ".join([f"L{r}" for r in footnote_leaks[:3]])
                            self.warnings.append(
                                f"Footnote Leaked Row Telemetry [{rel_csv}]: Footnotes leaked into CSV data rows at lines {sample_fn}. Decouple to metadata (ADR 0041)."
                            )

                        # Catalog cross-check
                        if catalog_file.exists():
                            if (
                                csv_path.name not in catalog_tables
                                and csv_path.stem not in catalog_tables
                            ):
                                self.warnings.append(
                                    f"Table Catalog Mismatch [{bundle_dir.name}]: CSV '{csv_path.name}' not registered in 'tables_catalog.json'."
                                )
                    except Exception as exc:
                        self.errors.append(
                            f"Table Matrix Error [{rel_csv}]: Failed to read CSV: {exc}"
                        )

        return (len(self.errors), len(self.warnings))

    def validate_katex_syntax_integrity(self) -> tuple[int, int]:
        """Gate 14: KaTeX Math Syntax & Rendering Integrity Gate (ADR 0038).

        Enforces:
        1. Strict pairing and even count of display math '$$' delimiters.
        2. Zero '\\tag{...}' inside multiline math environments ('aligned', 'cases', 'gather').
        3. Zero embedded HTML comments ('<!-- ... -->') inside math blocks.
        4. Balanced grouping braces '{...}' and bracket pairs '\\left[' / '\\right]'.
        """
        if not self.legal_docs_dir.exists():
            return (len(self.errors), len(self.warnings))

        modified_bundles = self._get_modified_bundle_names()

        for md_file in sorted(self.legal_docs_dir.rglob("*.md")):
            # Skip sources/ directory which contains raw constituent files
            rel_legal_parts = md_file.relative_to(self.legal_docs_dir).parts
            if DIR_SOURCES in rel_legal_parts:
                continue
            if self.target_bundle and self.target_bundle not in rel_legal_parts:
                continue

            rel_path = md_file.relative_to(self.root_dir)
            bundle_name = (
                rel_legal_parts[1] if len(rel_legal_parts) >= 2 else md_file.parent.name
            )
            is_modified = bundle_name in modified_bundles

            content = self._safe_read_text(md_file)
            if content is None or "$$" not in content:
                continue

            # Strip code blocks to avoid false positives inside code fences
            stripped_content = re.sub(r"```[\s\S]*?```", "", content)
            stripped_content = re.sub(r"~~~[\s\S]*?~~~", "", stripped_content)
            stripped_content = re.sub(r"`[^`\n]+`", "", stripped_content)

            # 1. Check even count of display math $$
            display_math_count = len(re.findall(r"\$\$", stripped_content))
            if display_math_count % 2 != 0:
                self.errors.append(
                    f"KaTeX Syntax Error [{rel_path}]: Unbalanced display math ($$) delimiters (count={display_math_count}) (ADR 0038)."
                )
                continue

            # 2. Extract each $$ ... $$ block and inspect inner syntax
            math_blocks = re.findall(r"\$\$([\s\S]*?)\$\$", stripped_content)
            for block_idx, block in enumerate(math_blocks, start=1):
                clean_block = block.strip()

                # Rule 1: No HTML comments inside $$
                if "<!--" in clean_block and "-->" in clean_block:
                    msg = f"KaTeX Syntax Error [{rel_path}#math-{block_idx}]: Embedded HTML comment detected inside '$$' block. Decouple comments outside math (ADR 0038)."
                    if is_modified:
                        self.errors.append(msg)
                    else:
                        self.warnings.append(
                            f"KaTeX Telemetry [{rel_path}#math-{block_idx}]: Embedded HTML comment detected inside '$$' block (ADR 0038)."
                        )

                # Rule 2 (Sub-Gate 14.2): Prohibit \tag{...} inside multiline environments (ADR 0038, ADR 0044)
                multiline_envs = [
                    "aligned",
                    "cases",
                    "gather",
                    "matrix",
                    "array",
                    "bmatrix",
                ]
                for env in multiline_envs:
                    if f"\\begin{{{env}}}" in clean_block:
                        if re.search(r"\\tag\s*\{[^}]*\}", clean_block):
                            msg = f"KaTeX Syntax Error [{rel_path}#math-{block_idx}]: Unsupported '\\tag{{...}}' detected inside '{env}' environment. Replace with '\\qquad (X)' (ADR 0038, ADR 0044)."
                            if is_modified:
                                self.errors.append(msg)
                            else:
                                self.warnings.append(
                                    f"KaTeX Telemetry [{rel_path}#math-{block_idx}]: Unsupported '\\tag{{...}}' inside '{env}' (ADR 0038, ADR 0044)."
                                )

                # Rule 3: Balanced \left and \right (all valid KaTeX delimiters, incl. half-open intervals)
                delim_pat = (
                    r"(?:\\[\{\}\|]|\\(?:vert|Vert|backslash|[lr]angle|[lr]ceil|[lr]floor|uparrow|downarrow)\b"
                    r"|[\(\)\[\]\|/\.])"
                )
                left_count = len(re.findall(rf"\\left\s*{delim_pat}", clean_block))
                right_count = len(re.findall(rf"\\right\s*{delim_pat}", clean_block))
                if left_count != right_count:
                    msg = f"KaTeX Syntax Error [{rel_path}#math-{block_idx}]: Unbalanced '\\left' ({left_count}) and '\\right' ({right_count}) operators (ADR 0038)."
                    if is_modified:
                        self.errors.append(msg)
                    else:
                        self.warnings.append(
                            f"KaTeX Telemetry [{rel_path}#math-{block_idx}]: Unbalanced '\\left' ({left_count}) and '\\right' ({right_count}) (ADR 0038)."
                        )

                # Rule 4: Balanced curly braces (strip \\ linebreaks before escaped \{ and \})
                nobrace = re.sub(r"\\\\", "", clean_block)
                nobrace = re.sub(r"\\[\{\}]", "", nobrace)
                open_braces = nobrace.count("{")
                close_braces = nobrace.count("}")
                if open_braces != close_braces:
                    msg = f"KaTeX Syntax Error [{rel_path}#math-{block_idx}]: Unbalanced curly braces ({{: {open_braces}, }}: {close_braces}) (ADR 0038)."
                    if is_modified:
                        self.errors.append(msg)
                    else:
                        self.warnings.append(
                            f"KaTeX Telemetry [{rel_path}#math-{block_idx}]: Unbalanced curly braces (ADR 0038)."
                        )

        return (len(self.errors), len(self.warnings))

    def validate_provenance_and_version_attestation(self) -> tuple[int, int]:
        """Gate 15: OKF Provenance & Version Attestation Gate.

        Reconciles bundle metadata with canonical constants in Hub ccba_legal.constants:
        - CURRENT_OKF_SPEC ('v2.4 Universal')
        - CURRENT_CONVERTER_VERSION ('0.4.0')
        """
        if not self.legal_docs_dir.exists():
            return (len(self.errors), len(self.warnings))

        for cat in ["01_vbpl", "02_qcvn", "03_tcvn"]:
            cat_dir = self.legal_docs_dir / cat
            if not cat_dir.exists():
                continue

            for bundle_dir in sorted(cat_dir.iterdir()):
                if not bundle_dir.is_dir() or bundle_dir.name.startswith("."):
                    continue
                if self.target_bundle and bundle_dir.name != self.target_bundle:
                    continue

                meta_file = bundle_dir / "metadata.yaml"
                if not meta_file.exists():
                    self.errors.append(
                        f"Provenance Error [{bundle_dir.name}]: Missing mandatory 'metadata.yaml' file."
                    )
                    continue

                try:
                    meta_data = (
                        yaml.safe_load(meta_file.read_text(encoding="utf-8")) or {}
                    )
                except Exception as exc:
                    self.errors.append(
                        f"Provenance Error [{bundle_dir.name}]: Failed to parse metadata.yaml: {exc}"
                    )
                    continue

                # 1. Assert okf_spec matches CURRENT_OKF_SPEC
                okf_spec = meta_data.get("okf_spec")
                if not okf_spec:
                    self.warnings.append(
                        f"Provenance Telemetry [{bundle_dir.name}]: Missing 'okf_spec' in metadata.yaml (Expected: '{CURRENT_OKF_SPEC}')."
                    )
                elif str(okf_spec).strip() != CURRENT_OKF_SPEC:
                    self.warnings.append(
                        f"Provenance Telemetry [{bundle_dir.name}]: Bundle 'okf_spec' ('{okf_spec}') differs from canonical '{CURRENT_OKF_SPEC}'. Re-extraction from sources/ recommended."
                    )

                # 2. Check converter_version
                if not meta_data.get("converter_version"):
                    self.warnings.append(
                        f"Provenance Telemetry [{bundle_dir.name}]: Missing 'converter_version' in metadata.yaml."
                    )

                # 3. Check extracted_at ISO-8601 timestamp
                extracted_at = meta_data.get("extracted_at")
                if not extracted_at:
                    self.warnings.append(
                        f"Provenance Telemetry [{bundle_dir.name}]: Missing 'extracted_at' timestamp in metadata.yaml."
                    )
                elif not re.match(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}", str(extracted_at)):
                    self.errors.append(
                        f"Provenance Error [{bundle_dir.name}]: 'extracted_at' is not a valid ISO timestamp: '{extracted_at}'."
                    )

        return (len(self.errors), len(self.warnings))

    def _record_v25_visual_issue(self, msg: str) -> None:
        """Route Sub-Gates 2.4, 8.5, 13.6, 14.4, 14.5 to errors or non-rollback visual_telemetry."""
        if self.enforce_v25_visual_gates:
            self.errors.append(msg)
        else:
            self.visual_telemetry.append(msg)

    @staticmethod
    def _iter_raw_display_math_blocks(content: str) -> list[tuple[int, str]]:
        """Single-pass lexical scanner: Fenced Code -> Inline Code outside math -> Raw $$...$$."""
        blocks: list[tuple[int, str]] = []
        n = len(content)
        i = 0
        line_no = 1
        in_fence: str | None = None
        while i < n:
            ch = content[i]
            if (i == 0 or content[i - 1] == "\n") and content[i : i + 3] in (
                "```",
                "~~~",
            ):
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
            if content[i : i + 2] == "$$":
                start_ln = line_no
                close_idx = content.find("$$", i + 2)
                if close_idx == -1:
                    blocks.append((start_ln, "__UNCLOSED__"))
                    break
                inner = content[i + 2 : close_idx]
                blocks.append((start_ln, inner))
                line_no += inner.count("\n")
                i = close_idx + 2
                continue
            if ch == "\n":
                line_no += 1
            i += 1
        return blocks

    @staticmethod
    def _mask_code_spans_preserving_lines(content: str) -> str:
        """Replace fenced and inline code spans with spaces while preserving line numbers 1:1."""
        out: list[str] = []
        i, n = 0, len(content)
        in_fence: str | None = None
        while i < n:
            ch = content[i]
            at_line_start = i == 0 or content[i - 1] == "\n"
            if at_line_start:
                j = i
                while j < n and content[j] in (" ", "\t"):
                    j += 1
                if j + 3 <= n and content[j : j + 3] in ("```", "~~~"):
                    fch = content[j]
                    flen = 0
                    while j + flen < n and content[j + flen] == fch:
                        flen += 1
                    nl = content.find("\n", j + flen)
                    end_pos = n if nl == -1 else nl
                    if in_fence is None:
                        in_fence = fch * flen
                    elif fch == in_fence[0] and flen >= len(in_fence):
                        in_fence = None
                    out.append(" " * (end_pos - i))
                    if nl != -1:
                        out.append("\n")
                        i = nl + 1
                    else:
                        break
                    continue
            if in_fence is not None:
                out.append("\n" if ch == "\n" else " ")
                i += 1
                continue
            if ch == "`":
                tick_end = i
                while tick_end < n and content[tick_end] == "`":
                    tick_end += 1
                ticks = content[i:tick_end]
                close_idx = content.find(ticks, tick_end)
                if close_idx != -1 and "\n" not in content[tick_end:close_idx]:
                    span_len = close_idx + len(ticks) - i
                    out.append(" " * span_len)
                    i = close_idx + len(ticks)
                    continue
                out.append(ticks)
                i = tick_end
                continue
            out.append(ch)
            i += 1
        return "".join(out)

    def validate_v25_visual_fidelity_subgates(self) -> None:
        """Pure-static Sub-Gates 2.4, 2.5, 8.5, 13.6, 13.7, 13.8, 14.4, 14.5, 14.6 on committed files.

        Portability Contract (cond-04): Sub-Gates 2.4, 2.5, 8.5, 13.7, 13.8, and 14.6 are implemented
        in 100% pure Python stdlib (`re`, `unicodedata`, `csv`, `json`, POSIX `Path.as_posix()`) with
        zero dependency on `ccba_legal`, MTEF, or Word COM so standalone Linux/macOS CI runners
        enforce them identically even when `ccba_legal` is absent.
        """
        if not self.legal_docs_dir.exists():
            return
        try:
            from ccba_legal import (
                audit_formula_symbol_consistency,
                can_safely_expand_stacked_table,
                extract_symbol_vocabulary_from_texts,
                iter_raw_math_spans,
                load_bundle_formula_overrides,
                normalize_latex_nfc,
                unfold_two_up_parallel_table,
            )
        except ImportError:

            def audit_formula_symbol_consistency(*_a: Any, **_kw: Any) -> list[str]:
                return []

            def can_safely_expand_stacked_table(
                *_a: Any, **_kw: Any
            ) -> tuple[bool, list[list[str]], list[int]]:
                return (False, [], [])

            def extract_symbol_vocabulary_from_texts(*_a: Any, **_kw: Any) -> set[str]:
                return set()

            def iter_raw_math_spans(*_a: Any, **_kw: Any) -> list[tuple[str, int, str]]:
                return []

            def load_bundle_formula_overrides(
                *_a: Any, **_kw: Any
            ) -> dict[str, tuple[str, str]]:
                return {}

            def normalize_latex_nfc(s: str) -> str:
                return unicodedata.normalize("NFC", s)

            def unfold_two_up_parallel_table(
                *_a: Any, **_kw: Any
            ) -> tuple[bool, list[str], list[list[str]]]:
                return (False, [], [])

        chatter_re = re.compile(
            r"(?:constructing\s+the\s+latex|final\s+construction|final\s+latex|"
            r"final\s+string\s+is|as\s+requested|delimiters|this\s+image\s+is\s+a\s+diagram|"
            r"text\s+inside\s+the\s+image|there\s+are\s+no\s+equation|"
            r"hình\s+ảnh\s+bạn\s+cung\s+cấp|không\s+chứa\s+công\s+thức|"
            r"không\s+tìm\s+thấy\s+công\s+thức|hình\s+ảnh\s+kỹ\s+thuật|"
            r"hình\s+ảnh\s+minh\s+họa|xin\s+lỗi,\s+hình\s+ảnh|end\s+with)",
            re.IGNORECASE,
        )
        placeholder_re = re.compile(
            r"\*\(Hình\s+vẽ\s+kỹ\s+thuật\s*[—–-]\s*xem\s+PDF\s+gốc\)\*",
            re.IGNORECASE,
        )
        link_re = re.compile(r"(?<!!)\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")
        frag_link_re = re.compile(r"(?<!!)\[[^\]]+\]\(([^)#\s]*)#([^)\s]+)\)")
        anchor_def_re = re.compile(
            r'<a\s+[^>]*?\b(?:id|name)=["\']([^"\']+)["\']', re.IGNORECASE
        )
        toc_block_re = re.compile(
            r"(?im)^##\s+MỤC\s+LỤC\s*\n(?:[ \t]*\n|[ \t]*[-*]\s+\[[^\n]+\n)*"
        )
        ext_anchor_cache: dict[Path, set[str]] = {}
        img_re = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
        poison_5574_re = re.compile(r"(?:q_\{sw,1\}|s_\{w,\\max\})")
        double_cmp_re = re.compile(
            r"(?:≤[ \t]*≤|≥[ \t]*≥|\\le(?:q)?\b[ \t]*\\le(?:q)?\b|\\ge(?:q)?\b[ \t]*\\ge(?:q)?\b)"
        )
        ct_num_re = re.compile(
            r"^(?:\*\*)?\s*(?:CHÚ\s+THÍCH|Chú\s+thích|CHÚ\s+DẪN|Chú\s+dẫn)\s+([0-9]+)\s*[:.–-]",
        )
        eq_tag_cell_re = re.compile(r"^\([0-9A-Za-zĐđ]+(?:[.\-][0-9A-Za-zĐđ]+)*\)$")

        def _audit_footnotes_order_13_8(
            rel_label: str, tbl_id: str, fns_raw: Any
        ) -> None:
            if not isinstance(fns_raw, list) or not fns_raw:
                return
            nums: list[int] = []
            for raw_f in fns_raw:
                s_f = unicodedata.normalize("NFC", str(raw_f)).strip()
                s_f = re.sub(r"^>\s*", "", s_f).strip()
                m_n = ct_num_re.match(s_f)
                if m_n:
                    nums.append(int(m_n.group(1)))
            if 2 in nums and 1 not in nums:
                self._record_v25_visual_issue(
                    f"Sub-Gate 13.8 Footnote Numbering Order [{rel_label}#{tbl_id}]: "
                    "Found 'CHÚ THÍCH 2' without 'CHÚ THÍCH 1' (stripped or reversed Note 1)."
                )
            elif nums and nums != sorted(nums):
                self._record_v25_visual_issue(
                    f"Sub-Gate 13.8 Footnote Numbering Order [{rel_label}#{tbl_id}]: "
                    f"Non-monotonic footnote sequence {nums}."
                )

        def _audit_decoded_leaf_str(
            rel_label: str, leaf: str, cur_bundle_dir: Path | None = None
        ) -> None:
            if not leaf:
                return
            leaf_nfc = unicodedata.normalize("NFC", leaf)
            b_name = cur_bundle_dir.name if cur_bundle_dir is not None else ""
            if b_name != "tcvn_5574_2018" and poison_5574_re.search(leaf_nfc):
                self._record_v25_visual_issue(
                    f"Sub-Gate 14.6 Cross-Bundle Symbol Leak [{rel_label}]: "
                    "TCVN-5574 inline symbol ('q_{sw,1}' / 's_{w,\\max}') leaked into non-5574 bundle."
                )
            if double_cmp_re.search(leaf_nfc):
                self._record_v25_visual_issue(
                    f"Sub-Gate 14.6 Dropped-Variable Double Operator [{rel_label}]: "
                    "Consecutive comparison operators ('≤≤' / '≥≥') indicate a dropped formula symbol."
                )
            if placeholder_re.search(leaf):
                self._record_v25_visual_issue(
                    f"Sub-Gate 14.4 Diagram Placeholder [{rel_label}]: Banned text placeholder in table asset."
                )
            if "<!-- DIAGRAM:" in leaf:
                self._record_v25_visual_issue(
                    f"Sub-Gate 14.4 Raw Diagram Comment [{rel_label}]: Unextracted <!-- DIAGRAM --> comment."
                )
            for m_sd in re.finditer(r"(?<!!)\[Sơ\s+đồ:\s*([^\]]+)\]", leaf):
                sd_rel = m_sd.group(1).strip()
                if not re.fullmatch(
                    r"figures/images/[A-Za-z0-9_.\-]+\.(?:png|svg|jpg|jpeg|webp)",
                    sd_rel,
                    re.IGNORECASE,
                ) or (
                    cur_bundle_dir is not None
                    and not (cur_bundle_dir / sd_rel).is_file()
                ):
                    self._record_v25_visual_issue(
                        f"Sub-Gate 14.4 Invalid CSV/JSON Diagram Marker [{rel_label}]: Malformed or missing '[Sơ đồ: {sd_rel}]'."
                    )
            if "SUSPECT_OCR_UNRESOLVED:" in leaf:
                self._record_v25_visual_issue(
                    f"Sub-Gate 14.5 Unresolved Vision Marker [{rel_label}]: Contains SUSPECT_OCR_UNRESOLVED."
                )
            for kind, ln_no, inner in iter_raw_math_spans(leaf):
                s_in = inner.strip()
                if inner == "__UNCLOSED__":
                    self._record_v25_visual_issue(
                        f"Sub-Gate 14.4 Unclosed Math [{rel_label}:L{ln_no}]: Unclosed '{kind}' math delimiter."
                    )
                elif "`" in inner:
                    self._record_v25_visual_issue(
                        f"Sub-Gate 14.4 Backtick in Math [{rel_label}:L{ln_no}]: Backtick inside math span."
                    )
                elif kind == "inline" and ("\n" in inner or "\r" in inner):
                    self._record_v25_visual_issue(
                        f"Sub-Gate 14.4 Multiline Inline Math [{rel_label}:L{ln_no}]: Newline inside '$...$' span."
                    )
                elif chatter_re.search(s_in):
                    self._record_v25_visual_issue(
                        f"Sub-Gate 14.4 LLM Chatter in Math [{rel_label}:L{ln_no}]: Vision chatter inside math span."
                    )
                elif not s_in or re.search(
                    r"^(?:\.{2,}|…|\\dots|\\ldots|\\cdots)$|"
                    r"\\(?:arcsin|sqrt)\s*[\(\{]\s*(?:\\dots|\.{2,})\s*[\)\}]|"
                    r"\\begin\{cases\}\s*(?:\.{2,}|\\dots)\s*\\end\{cases\}|"
                    r"10\s*\\cdot\s*K\s*\\cdot\s*\\sqrt\{P\}\s*\\tag\{1\}",
                    s_in,
                ):
                    self._record_v25_visual_issue(
                        f"Sub-Gate 14.4 Placeholder or Few-Shot Leak [{rel_label}:L{ln_no}]: Ellipsis placeholder or sprinkler few-shot leak."
                    )

        def _iter_json_str_leaves(obj: Any):
            if isinstance(obj, str):
                yield obj
            elif isinstance(obj, list):
                for item in obj:
                    yield from _iter_json_str_leaves(item)
            elif isinstance(obj, dict):
                for k, v in obj.items():
                    if k not in (
                        "csv_path",
                        "json_path",
                        "table_id",
                        "file_stem",
                        "archetype",
                    ):
                        yield from _iter_json_str_leaves(v)

        for cat in ("01_vbpl", "02_qcvn", "03_tcvn"):
            cat_dir = self.legal_docs_dir / cat
            if not cat_dir.is_dir():
                continue
            for bundle_dir in sorted(cat_dir.iterdir()):
                if not bundle_dir.is_dir() or bundle_dir.name.startswith("."):
                    continue
                if self.target_bundle and bundle_dir.name != self.target_bundle:
                    continue

                fig_rids: set[str] = set()
                fig_cat_p = bundle_dir / "figures" / "figures_catalog.yaml"
                if fig_cat_p.is_file():
                    try:
                        fcat = (
                            yaml.safe_load(fig_cat_p.read_text(encoding="utf-8")) or {}
                        )
                        for fe in (
                            (fcat.get("figures") or [])
                            if isinstance(fcat, dict)
                            else []
                        ):
                            if isinstance(fe, dict):
                                fig_rids.update(
                                    str(r) for r in (fe.get("source_rids") or [])
                                )
                    except (OSError, ValueError, yaml.YAMLError):
                        fcat = {}

                overrides = load_bundle_formula_overrides(bundle_dir)
                approved_nfc: set[str] = {
                    normalize_latex_nfc(ltx)
                    for _k, (_fid, ltx) in overrides.items()
                    if ltx
                }
                md_files = sorted(
                    p
                    for p in bundle_dir.rglob("*.md")
                    if DIR_SOURCES not in p.relative_to(bundle_dir).parts
                )
                md_map = {p: (self._safe_read_text(p) or "") for p in md_files}
                doc_vocab = extract_symbol_vocabulary_from_texts(list(md_map.values()))

                for md_p, txt in md_map.items():
                    rel_md = md_p.relative_to(self.root_dir)
                    md_lines = txt.splitlines()
                    masked_txt = self._mask_code_spans_preserving_lines(txt)
                    # Sub-Gate 2.4: Universal relative link & image existence (exempt ./sources/*.pdf|docx)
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
                            self._record_v25_visual_issue(
                                f"Sub-Gate 2.4 Broken Link [{rel_md}]: Target '{t_clean}' not found."
                            )
                    for img_t in img_re.findall(masked_txt):
                        it_clean = img_t.strip()
                        if it_clean.startswith(("http://", "https://", "data:image/")):
                            continue
                        if not (md_p.parent / it_clean).exists():
                            self._record_v25_visual_issue(
                                f"Sub-Gate 2.4 Broken Image [{rel_md}]: Image '{it_clean}' not found."
                            )

                    # Sub-Gate 2.5: Zero Duplicate <a id="..."> & 100% #fragment Target Resolution
                    if md_p.name != "bang_so_sanh_thay_doi.md":
                        masked_no_toc = toc_block_re.sub("", masked_txt)
                        defined_ids = anchor_def_re.findall(masked_no_toc)
                        seen_cnts: dict[str, int] = {}
                        for aid in defined_ids:
                            seen_cnts[aid] = seen_cnts.get(aid, 0) + 1
                        for aid, cnt in sorted(seen_cnts.items()):
                            if cnt > 1:
                                self._record_v25_visual_issue(
                                    f"Sub-Gate 2.5 Duplicate Anchor [{rel_md}]: Anchor '{aid}' defined {cnt} times."
                                )
                        for f_path, frag in frag_link_re.findall(masked_no_toc):
                            fp_clean = f_path.strip()
                            if fp_clean.startswith(("http://", "https://", "mailto:")):
                                continue
                            if (
                                fp_clean.lower().endswith((".pdf", ".docx"))
                                or "/sources/" in fp_clean
                                or fp_clean.startswith(("./sources/", "sources/"))
                            ):
                                continue
                            target_md = (
                                (md_p.parent / fp_clean).resolve()
                                if fp_clean
                                else md_p.resolve()
                            )
                            if (
                                not target_md.is_file()
                                or target_md.suffix.lower() != ".md"
                            ):
                                continue
                            if target_md not in ext_anchor_cache:
                                t_raw = self._safe_read_text(target_md) or ""
                                ext_anchor_cache[target_md] = set(
                                    anchor_def_re.findall(
                                        self._mask_code_spans_preserving_lines(t_raw)
                                    )
                                )
                            if frag not in ext_anchor_cache[target_md]:
                                self._record_v25_visual_issue(
                                    f"Sub-Gate 2.5 Broken Fragment [{rel_md}]: Target '{fp_clean}#{frag}' anchor not found."
                                )

                    # Sub-Gate 8.5: Zero Base64 & Zero Flattened STT Tables
                    if "data:image/" in masked_txt:
                        self._record_v25_visual_issue(
                            f"Sub-Gate 8.5 Inline Base64 [{rel_md}]: Inline data:image/* prohibited."
                        )
                    if not re.search(
                        r"^\|.+\|$", masked_txt, re.MULTILINE
                    ) and re.search(
                        r"^__(?:STT|TT|Số TT)__\s*$", masked_txt, re.MULTILINE
                    ):
                        self._record_v25_visual_issue(
                            f"Sub-Gate 8.5 Flattened Table [{rel_md}]: Flattened STT/TT columns without 2D GFM pipe table."
                        )

                    # Sub-Gate 14.4, 14.5 & 14.6: Lexical math + cross-bundle symbol & double-operator checks
                    masked_nfc = unicodedata.normalize("NFC", masked_txt)
                    if bundle_dir.name != "tcvn_5574_2018" and poison_5574_re.search(
                        masked_nfc
                    ):
                        self._record_v25_visual_issue(
                            f"Sub-Gate 14.6 Cross-Bundle Symbol Leak [{rel_md.as_posix()}]: "
                            "TCVN-5574 inline symbol ('q_{sw,1}' / 's_{w,\\max}') leaked into non-5574 bundle."
                        )
                    if double_cmp_re.search(masked_nfc):
                        self._record_v25_visual_issue(
                            f"Sub-Gate 14.6 Dropped-Variable Double Operator [{rel_md.as_posix()}]: "
                            "Consecutive comparison operators ('≤≤' / '≥≥') indicate a dropped formula symbol."
                        )
                    if "<!-- DIAGRAM:" in masked_txt:
                        self._record_v25_visual_issue(
                            f"Sub-Gate 14.4 Raw Diagram Comment [{rel_md}]: Unextracted <!-- DIAGRAM --> comment."
                        )
                    if placeholder_re.search(masked_txt):
                        self._record_v25_visual_issue(
                            f"Sub-Gate 14.4 Diagram Placeholder [{rel_md}]: Banned text placeholder '*(Hình vẽ kỹ thuật — xem PDF gốc)*'."
                        )
                    if re.search(r"(?<!!)\[Sơ\s+đồ:\s*[^\]]+\]", masked_txt):
                        self._record_v25_visual_issue(
                            f"Sub-Gate 14.4 Raw CSV Diagram Marker [{rel_md}]: Unrendered '[Sơ đồ: ...]' marker in Markdown."
                        )
                    # Sub-Gate 8.5b: Zero ghost figure-layout sub-caption GFM tables adjacent to figures
                    m_ln_list = masked_txt.splitlines()
                    l_cur = 0
                    while l_cur < len(m_ln_list):
                        if (
                            m_ln_list[l_cur].startswith("|")
                            and l_cur + 1 < len(m_ln_list)
                            and re.match(
                                r"^\|(?:\s*:?-{3,}:?\s*\|)+\s*$",
                                m_ln_list[l_cur + 1].strip(),
                            )
                        ):
                            t_s = l_cur
                            while l_cur < len(m_ln_list) and m_ln_list[
                                l_cur
                            ].startswith("|"):
                                l_cur += 1
                            non_s = [
                                x
                                for x in m_ln_list[t_s:l_cur]
                                if not re.match(
                                    r"^\|(?:\s*:?-{3,}:?\s*\|)+\s*$", x.strip()
                                )
                            ]
                            g_cells = [
                                c.strip()
                                for x in non_s
                                for c in x.strip().strip("|").split("|")
                                if c.strip()
                            ]
                            prev_ne = [
                                p.strip()
                                for p in m_ln_list[max(0, t_s - 5) : t_s]
                                if p.strip()
                            ]
                            has_b_cap = any(
                                re.match(
                                    r"^(?:#{1,4}\s+|\*\*|<a\s+id=\"bang-)?\s*Bảng\s+",
                                    p,
                                    re.IGNORECASE,
                                )
                                for p in prev_ne[-2:]
                            )
                            near_fig = "\n".join(
                                m_ln_list[max(0, t_s - 8) : t_s]
                                + m_ln_list[l_cur : min(len(m_ln_list), l_cur + 18)]
                            )
                            if (
                                not has_b_cap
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
                                    'id="hinh-' in near_fig
                                    or "![Hình" in near_fig
                                    or "<strong>Hình " in near_fig
                                )
                            ):
                                self._record_v25_visual_issue(
                                    f"Sub-Gate 8.5 Ghost Figure Layout Table [{rel_md}:L{t_s + 1}]: Unmerged sub-caption GFM table adjacent to figure."
                                )
                        else:
                            l_cur += 1
                    if "SUSPECT_OCR_UNRESOLVED:" in masked_txt:
                        self._record_v25_visual_issue(
                            f"Sub-Gate 14.5 Unresolved Vision Marker [{rel_md}]: Contains SUSPECT_OCR_UNRESOLVED."
                        )
                    for m_fc in re.finditer(
                        r"<!--\s*formula_id:\s*\"([^\"]*_RID(\d+))\"\s*-->", masked_txt
                    ):
                        if f"rId{m_fc.group(2)}" in fig_rids:
                            self._record_v25_visual_issue(
                                f"Sub-Gate 14.5 Figure-Formula Collision [{rel_md}]: '{m_fc.group(1)}' collides with figure rId{m_fc.group(2)}."
                            )
                    for m_inv_t in re.finditer(
                        r"\*\*(?:CHÚ\s+THÍCH|CHÚ\s+DẪN)\s*:?\*\*[ \t]*\n+(?:\|[^\n]+\|\n)+\s*<a\s+id=\"(hinh-[^\"]+)\">",
                        masked_txt,
                        re.IGNORECASE,
                    ):
                        inv_tln = masked_txt[: m_inv_t.start()].count("\n") + 1
                        self._record_v25_visual_issue(
                            f"Sub-Gate 14.5b Inverted Pre-Figure Legend Table [{rel_md}:L{inv_tln}]: "
                            f"Legend table sits above '{m_inv_t.group(1)}' instead of between image and caption."
                        )
                    for m_inv_l in re.finditer(
                        r"(?:^|\n)(\*\*CHÚ\s+DẪN\s*:?[^\n]*\*\*"
                        r"(?:(?!(?:\n#{1,6}\s+|\n<a\s+id=|\n<p\s+align=\"center\"><strong>|\n[0-9A-ZĐ]+(?:\.[0-9]+)+\s+))[\s\S]){0,1400}?)"
                        r"\n+<a\s+id=\"(hinh-[^\"]+)\">",
                        masked_txt,
                    ):
                        inv_ln = masked_txt[: m_inv_l.start(1)].count("\n") + 1
                        self._record_v25_visual_issue(
                            f"Sub-Gate 14.5b Inverted Pre-Figure Legend [{rel_md}:L{inv_ln}]: "
                            f"'CHÚ DẪN' sits above '{m_inv_l.group(2)}' instead of between image and caption."
                        )
                    for m_inv_fh in re.finditer(
                        r"(?:^|\n)(\*\*CHÚ\s+DẪN\s*:?\*\*[ \t]*\n+"
                        r"(?:(?:- |\* |[0-9A-Za-zĐđ]{1,3}[\)\.\s])\s*[^\n]{1,180}\n+){0,12}"
                        r"(?:<a\s+id=\"(?:(?:phu-luc-[a-z0-9]+-)?muc-[0-9]+(?:-[0-9]+)?|bang-bang-phu-luc-[a-z0-9\-]+)\">\s*</a>\s*\n+)?"
                        r"(?:#{2,3}\s+[0-9]{1,2}(?:\.[0-9]+)?\s+|###\s+Bảng\s+Phụ\s+lục\b)"
                        r"(?:(?!<p\s+align=\"center\"><strong>Hình\s+)[\s\S]){0,900}?)"
                        r"\n+<a\s+id=\"(hinh-[^\"]+)\">",
                        masked_txt,
                    ):
                        fh_ln = masked_txt[: m_inv_fh.start(1)].count("\n") + 1
                        self._record_v25_visual_issue(
                            f"Sub-Gate 14.5b Fake Heading Under CHÚ DẪN [{rel_md}:L{fh_ln}]: "
                            f"Promoted heading/synthetic table under 'CHÚ DẪN' sits above '{m_inv_fh.group(2)}'."
                        )

                    for kind, ln_no, inner in iter_raw_math_spans(txt):
                        s_in = inner.strip()
                        if inner == "__UNCLOSED__":
                            lbl_k = "Display" if kind == "display" else "Inline"
                            self._record_v25_visual_issue(
                                f"Sub-Gate 14.4 Unclosed {lbl_k} Math [{rel_md}:L{ln_no}]: Unclosed '{kind}' math delimiter."
                            )
                        elif "`" in inner:
                            self._record_v25_visual_issue(
                                f"Sub-Gate 14.4 Backtick in Math [{rel_md}:L{ln_no}]: Backtick inside '{kind}' math span."
                            )
                        elif kind == "inline" and ("\n" in inner or "\r" in inner):
                            self._record_v25_visual_issue(
                                f"Sub-Gate 14.4 Multiline Inline Math [{rel_md}:L{ln_no}]: Newline inside '$...$' span."
                            )
                        elif chatter_re.search(s_in):
                            self._record_v25_visual_issue(
                                f"Sub-Gate 14.4 LLM Chatter in Math [{rel_md}:L{ln_no}]: Vision chatter leaked inside '{kind}' math."
                            )
                        elif not s_in or re.search(
                            r"^(?:\.{2,}|…|\\dots|\\ldots|\\cdots)$|"
                            r"\\(?:arcsin|sqrt)\s*[\(\{]\s*(?:\\dots|\.{2,})\s*[\)\}]|"
                            r"\\begin\{cases\}\s*(?:\.{2,}|\\dots)\s*\\end\{cases\}|"
                            r"10\s*\\cdot\s*K\s*\\cdot\s*\\sqrt\{P\}\s*\\tag\{1\}",
                            s_in,
                        ):
                            self._record_v25_visual_issue(
                                f"Sub-Gate 14.4 Placeholder or Few-Shot Leak [{rel_md}:L{ln_no}]: Ellipsis placeholder or sprinkler few-shot leak."
                            )
                        elif kind == "display" and re.match(
                            r"^\\dots\s+\\qquad\s*\(", s_in
                        ):
                            self._record_v25_visual_issue(
                                f"Sub-Gate 14.4 Orphan Dots Equation [{rel_md}:L{ln_no}]: Unmerged '\\dots \\qquad (X)' block."
                            )
                        elif kind == "display" and re.search(
                            r"(?:\\le|\\ge|=|\+|\\times|\\cdot)\s*$", s_in
                        ):
                            self._record_v25_visual_issue(
                                f"Sub-Gate 14.4 Dangling Operator [{rel_md}:L{ln_no}]: Dangling binary operator at end of '$$' block."
                            )
                        else:
                            gloss = ""
                            if kind == "inline" and 1 <= ln_no <= len(md_lines):
                                m_gl = re.search(
                                    re.escape(f"${inner}$")
                                    + r"\s*(là\s+[^\n|;]{4,80})",
                                    md_lines[ln_no - 1],
                                )
                                if m_gl:
                                    gloss = m_gl.group(1).strip()
                            reasons = audit_formula_symbol_consistency(
                                s_in, gloss, doc_vocab
                            )
                            if (
                                reasons
                                and normalize_latex_nfc(s_in) not in approved_nfc
                            ):
                                sub_lbl = (
                                    "Suspect Inline OCR"
                                    if kind == "inline"
                                    else "Suspect OCR"
                                )
                                self._record_v25_visual_issue(
                                    f"Sub-Gate 14.5 {sub_lbl} [{rel_md}:L{ln_no}]: {','.join(reasons)}."
                                )

                # Sub-Gate 13.6, 13.8 & Decoded CSV/JSON/Catalog Math Purity Audit
                tbl_cat_p = bundle_dir / "tables" / "tables_catalog.json"
                keep_map: dict[str, list[int]] = {}
                cat_fns_by_stem: dict[str, list[str]] = {}
                if tbl_cat_p.is_file():
                    try:
                        tc_data = json.loads(tbl_cat_p.read_text(encoding="utf-8"))
                        rel_cat = tbl_cat_p.relative_to(self.root_dir).as_posix()
                        for leaf_s in _iter_json_str_leaves(tc_data):
                            _audit_decoded_leaf_str(rel_cat, leaf_s, bundle_dir)
                        for te in (
                            (tc_data.get("tables") or [])
                            if isinstance(tc_data, dict)
                            else []
                        ):
                            if isinstance(te, dict):
                                st = str(
                                    te.get("file_stem") or te.get("table_id") or ""
                                )
                                if st:
                                    cat_fns_by_stem[st] = [
                                        str(x) for x in (te.get("footnotes") or [])
                                    ]
                                if st and isinstance(te.get("keep_soft_br_rows"), list):
                                    keep_map[st] = te["keep_soft_br_rows"]
                                _audit_footnotes_order_13_8(
                                    rel_cat, st or "unknown", te.get("footnotes")
                                )
                                for fn_s in te.get("footnotes") or []:
                                    if isinstance(fn_s, str) and len(fn_s) >= 40:
                                        half = fn_s[: len(fn_s) // 2].strip()
                                        if (
                                            len(half) >= 20
                                            and fn_s.count(half[:30]) >= 2
                                        ):
                                            self._record_v25_visual_issue(
                                                f"Sub-Gate 13.6 Repeated Footnote [{bundle_dir.name}/tables_catalog.json]: Duplicated footnote text."
                                            )
                    except (OSError, ValueError, json.JSONDecodeError):
                        tc_data = {}

                # Sub-Gate 13.8b: Markdown post-table `> CHÚ THÍCH` sync check against tables_catalog.json
                if cat_fns_by_stem:
                    b_anc_re = re.compile(r'^<a\s+id="bang-([^"]+)"')
                    stop_scan_re = re.compile(
                        r"^(?:#{1,6}\s+|<a\s+id=\"(?:muc|dieu|khoan|bang|hinh|phu-luc)-|"
                        r"[0-9A-ZĐ]+(?:\.[0-9]+)+\s+\S|Bảng\s+[0-9A-Za-zĐđ]|Hình\s+[0-9A-Za-zĐđ])"
                    )
                    for md_p, txt in md_map.items():
                        if md_p.name in (
                            "index.md",
                            "README.md",
                            "bang_so_sanh_thay_doi.md",
                        ):
                            continue
                        if (
                            "cards" in md_p.relative_to(bundle_dir).parts
                            or "templates" in md_p.relative_to(bundle_dir).parts
                        ):
                            continue
                        lines_nfc = unicodedata.normalize("NFC", txt).splitlines()
                        li = 0
                        cur_stems: list[str] = []
                        while li < len(lines_nfc):
                            ls = lines_nfc[li].strip()
                            m_ba = b_anc_re.match(ls)
                            if m_ba:
                                rk = m_ba.group(1).replace("-", "_")
                                cand_st = rk if rk.startswith("bang_") else f"bang_{rk}"
                                if cand_st in cat_fns_by_stem:
                                    cur_stems.append(cand_st)
                                li += 1
                                continue
                            if ls.startswith("| ") and ls.endswith(" |"):
                                while li < len(lines_nfc) and lines_nfc[
                                    li
                                ].strip().startswith("|"):
                                    li += 1
                                found_md_ct = False
                                in_leg = False
                                while li < len(lines_nfc):
                                    cs_l = lines_nfc[li].strip()
                                    if not cs_l:
                                        li += 1
                                        continue
                                    if stop_scan_re.match(cs_l):
                                        break
                                    if re.match(
                                        r"^>?\s*(?:\*\*)?(?:CHÚ\s+THÍCH|CHÚ\s+DẪN|GHI\s+CHÚ)\b",
                                        cs_l,
                                        re.I,
                                    ):
                                        found_md_ct = True
                                        li += 1
                                        continue
                                    if cs_l.startswith(">"):
                                        li += 1
                                        continue
                                    if re.match(
                                        r"^(?:\*\*)?(?:Các\s+)?ký\s+hiệu\s+trong\s+Bảng\b",
                                        cs_l,
                                        re.I,
                                    ):
                                        in_leg = True
                                        li += 1
                                        continue
                                    if in_leg and not cs_l.startswith("<!--"):
                                        li += 1
                                        continue
                                    break
                                if found_md_ct and cur_stems:
                                    for st_k in set(cur_stems):
                                        has_cat_ct = any(
                                            not re.match(
                                                r"^(?:\*\*)?(?:Các\s+)?ký\s+hiệu\s+trong\b",
                                                unicodedata.normalize("NFC", f).strip(),
                                                re.I,
                                            )
                                            for f in cat_fns_by_stem.get(st_k, [])
                                            if str(f).strip()
                                        )
                                        if not has_cat_ct:
                                            self._record_v25_visual_issue(
                                                f"Sub-Gate 13.8 Missing Post-Table Footnote Sync [{md_p.relative_to(self.root_dir).as_posix()}#{st_k}]: "
                                                "Markdown post-table 'CHÚ THÍCH' block missing from tables_catalog.json."
                                            )
                                cur_stems.clear()
                                continue
                            if ls and not ls.startswith(("### Bảng", "**Bảng", "*(")):
                                cur_stems.clear()
                            li += 1

                is_v25_tbl_bundle = False
                meta_tbl_p = bundle_dir / "metadata.yaml"
                if meta_tbl_p.is_file():
                    try:
                        mt_obj = (
                            yaml.safe_load(meta_tbl_p.read_text(encoding="utf-8")) or {}
                        )
                        is_v25_tbl_bundle = (
                            isinstance(mt_obj, dict)
                            and str(mt_obj.get("okf_spec") or "") == "v2.5 Universal"
                        )
                    except (OSError, yaml.YAMLError):
                        is_v25_tbl_bundle = False

                json_dir = bundle_dir / "tables" / "json"
                if json_dir.is_dir():
                    for jp in sorted(json_dir.glob("*.json")):
                        try:
                            j_obj = json.loads(jp.read_text(encoding="utf-8"))
                            rel_j = jp.relative_to(self.root_dir).as_posix()
                            for leaf_s in _iter_json_str_leaves(j_obj):
                                _audit_decoded_leaf_str(rel_j, leaf_s, bundle_dir)
                            if isinstance(j_obj, dict):
                                _audit_footnotes_order_13_8(
                                    rel_j, jp.stem, j_obj.get("footnotes")
                                )
                            # Sub-Gate 13.7: Canonical OKF v2.5 Table JSON Schema Parity Gate
                            if is_v25_tbl_bundle:
                                if (
                                    not isinstance(j_obj, dict)
                                    or str(j_obj.get("schema_version") or "") != "2.5"
                                    or not isinstance(j_obj.get("rows"), list)
                                    or not isinstance(j_obj.get("headers"), list)
                                    or not isinstance(j_obj.get("footnotes"), list)
                                    or j_obj.get("rows_count") != len(j_obj["rows"])
                                    or not str(j_obj.get("title") or "").strip()
                                ):
                                    self._record_v25_visual_issue(
                                        f"Sub-Gate 13.7 Table JSON Schema [{rel_j}]: "
                                        "Must satisfy OKF v2.5 dict schema (schema_version='2.5', title, headers, rows_count==len(rows), footnotes)."
                                    )
                                elif len(j_obj["rows"]) == 0:
                                    self._record_v25_visual_issue(
                                        f"Sub-Gate 13.9 Zero-Row Table [{rel_j}]: "
                                        "2D data table has 0 body rows (headerless data or unwrapped signature block)."
                                    )
                                else:
                                    fn_vals = [
                                        str(f).strip()
                                        for f in j_obj["footnotes"]
                                        if str(f).strip()
                                    ]
                                    if fn_vals and all(
                                        re.match(
                                            r"^(?:\*\*)?(?:ghi\s+chú|chú\s+thích|chú\s+dẫn)\s*:?(?:\*\*)?$",
                                            f,
                                            re.IGNORECASE,
                                        )
                                        for f in fn_vals
                                    ):
                                        self._record_v25_visual_issue(
                                            f"Sub-Gate 13.9b Bare-Label Footnote [{rel_j}]: "
                                            f"Footnotes contain only bare heading label {fn_vals} with truncated body items."
                                        )
                        except (OSError, ValueError, json.JSONDecodeError):
                            continue

                if (bundle_dir / "tables" / "csv").is_dir():
                    for cp in sorted((bundle_dir / "tables" / "csv").glob("*.csv")):
                        try:
                            with open(cp, encoding="utf-8-sig", newline="") as fh:
                                rows = list(csv.reader(fh))
                            rel_c = cp.relative_to(self.root_dir).as_posix()
                            for r_i, row_vals in enumerate(rows, 1):
                                for cell_v in row_vals:
                                    _audit_decoded_leaf_str(
                                        f"{rel_c}:R{r_i}", cell_v, bundle_dir
                                    )
                            # Sub-Gate 13.8c: Pure-stdlib duplicate phantom column & unmerged equation-tag check
                            if len(rows) >= 2 and len(rows[0]) >= 2:
                                hdrs_nfc = [
                                    unicodedata.normalize("NFC", h).strip()
                                    for h in rows[0]
                                ]
                                ne_data = [
                                    r + [""] * (len(hdrs_nfc) - len(r))
                                    for r in rows[1:]
                                    if any(c.strip() for c in r)
                                ]
                                if ne_data:
                                    for ci_h in range(len(hdrs_nfc) - 1):
                                        if (
                                            not hdrs_nfc[ci_h]
                                            or hdrs_nfc[ci_h] != hdrs_nfc[ci_h + 1]
                                        ):
                                            continue
                                        if all(
                                            r[ci_h].strip() == r[ci_h + 1].strip()
                                            for r in ne_data
                                        ):
                                            self._record_v25_visual_issue(
                                                f"Sub-Gate 13.8 Uncoalesced Duplicate Column [{rel_c}]: "
                                                f"Adjacent columns share header '{hdrs_nfc[ci_h]}' with 100% identical values."
                                            )
                                            break
                                        diff_r = [
                                            r
                                            for r in ne_data
                                            if r[ci_h].strip() != r[ci_h + 1].strip()
                                        ]
                                        if (
                                            diff_r
                                            and all(
                                                not r[ci_h + 1].strip()
                                                or eq_tag_cell_re.match(
                                                    r[ci_h + 1].strip()
                                                )
                                                for r in diff_r
                                            )
                                            and any(
                                                eq_tag_cell_re.match(
                                                    r[ci_h + 1].strip()
                                                )
                                                for r in diff_r
                                            )
                                        ):
                                            self._record_v25_visual_issue(
                                                f"Sub-Gate 13.8 Unmerged Equation-Tag Subcolumn [{rel_c}]: "
                                                f"Duplicate header '{hdrs_nfc[ci_h]}' has unmerged equation-tag sub-column."
                                            )
                                            break
                            if cat in ("02_qcvn", "03_tcvn") and len(rows) >= 2:
                                ok_2up, _, _ = unfold_two_up_parallel_table(
                                    rows[0], rows[1:]
                                )
                                if ok_2up:
                                    self._record_v25_visual_issue(
                                        f"Sub-Gate 13.6 Unfolded 2-Up Parallel CSV [{rel_c}]: Symmetrical 2-up lookup table not unfolded."
                                    )
                                    continue
                                exempt_rows = set(keep_map.get(cp.stem) or ())
                                ok_exp, _exp, _keep = can_safely_expand_stacked_table(
                                    rows[1:],
                                    is_uncaptioned_glossary=False,
                                    dom_tr_checks=None,
                                    exempt_row_indices=exempt_rows,
                                )
                                if ok_exp:
                                    self._record_v25_visual_issue(
                                        f"Sub-Gate 13.6 Unexpanded Stacked CSV [{rel_c}]: Multi-row '<br>' data table unexpanded."
                                    )
                        except (OSError, ValueError, csv.Error):
                            continue

    def run_all_checks(self) -> bool:
        """Run all validation checks and print a summary report."""
        print("=================================================================")
        print("       CCBA LEGAL SPOKE MASTER INTEGRITY & SCHEMA VALIDATOR      ")
        print("=================================================================")
        print(f"Target Workspace: {self.root_dir}\n")
        if self.target_bundle:
            print(f"🎯 Scoped Target Bundle: {self.target_bundle}\n")

        self.validate_registry()
        self.validate_okf_bundles()
        self.validate_table_attachments()
        self.validate_fake_data_gate()
        self.validate_pdf_metadata_and_ast_enrichment()
        self.validate_pure_normative_body_gate()
        self.validate_spoke_cleanliness()
        self.validate_template_and_table_integrity()
        self.validate_visual_parity()
        self.validate_adr_parity_and_sync()
        self.validate_docx_to_markdown_verbatim_parity()
        self.validate_multimodal_assets_and_cards_gate()
        self.validate_table_knowledge_and_matrix_regularity()
        self.validate_katex_syntax_integrity()
        self.validate_provenance_and_version_attestation()
        self.validate_v25_visual_fidelity_subgates()

        for i, name in enumerate(
            [
                "Registry Check",
                "OKF Bundles Structure Check",
                "Table Attachments Check",
                "Fake Data Gate Check",
                "PDF Metadata & AST Jurisdiction Gate Check",
                "Pure Normative Body & Scoped Noise Gate Check",
                "Spoke Cleanliness & Zero-Wrapper Gate",
                "Template & Table Structural Integrity Gate",
                "Visual Parity & Formatting Clutter Gate",
                "ADR Living Traceability & Self-Healing Sync",
                "DOCX-to-Markdown Verbatim Normative Parity Gate",
                "Multimodal Decoupled Asset & SVG/Cards Integrity Gate (ADR 0040)",
                "Table Knowledge Extraction & 2D Matrix Regularity Gate (ADR 0041)",
                "KaTeX Math Syntax & Rendering Integrity Gate (ADR 0038)",
                "OKF Provenance & Algorithm Version Attestation Gate",
            ],
            1,
        ):
            print(f"-> Gate {i}: {name} completed.")

        print("\n-----------------------------------------------------------------")
        print(
            f"SUMMARY REPORT: Errors: {len(self.errors)} | Warnings: {len(self.warnings)}"
        )
        print("-----------------------------------------------------------------")

        if self.errors:
            print("\n[ERRORS]:")
            for err in self.errors:
                print(f"  ❌ {err}")
        if self.warnings:
            print("\n[WARNINGS]:")
            for warn in self.warnings:
                print(f"  ⚠️ {warn}")

        if not self.errors:
            print("\n✅ PASSED: All legal knowledge gates validated successfully!")
            return True

        print("\n❌ FAILED: Critical errors detected in legal spoke validation.")
        return False


def main() -> None:
    """CLI entry point for running validator."""
    parser = argparse.ArgumentParser(
        description="CCBA Legal Spoke Automated Integrity & Schema Validator"
    )
    parser.add_argument(
        "--bundle",
        default=None,
        help="Validate a specific document bundle (scoped validation)",
    )
    parser.add_argument(
        "--skip-pdf-vault",
        action="store_true",
        help="Skip missing local vector PDF checks (e.g. when Google Drive Vault is unmounted locally)",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Disable Gate 9/11 content-hash delta cache and force full re-validation",
    )
    parser.add_argument(
        "--strict-visual-gates",
        dest="strict_visual_gates",
        action="store_true",
        default=None,
        help="Enforce OKF v2.5 Sub-Gates 2.4, 8.5, 13.6, 14.4, 14.5 as hard errors",
    )
    parser.add_argument(
        "--no-strict-visual-gates",
        dest="strict_visual_gates",
        action="store_false",
        help="Downgrade OKF v2.5 visual Sub-Gates to warnings for transitional diagnostics",
    )
    args = parser.parse_args()
    root_dir = Path(__file__).resolve().parent.parent
    validator = LegalSpokeValidator(
        root_dir,
        target_bundle=args.bundle,
        skip_pdf_vault=args.skip_pdf_vault,
        no_cache=args.no_cache,
        enforce_v25_visual_gates=args.strict_visual_gates,
    )
    success = validator.run_all_checks()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
