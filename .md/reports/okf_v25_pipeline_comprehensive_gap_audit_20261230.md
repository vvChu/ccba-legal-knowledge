# Báo Cáo Rà Soát Toàn Diện & Lộ Trình Chuẩn Hóa Triệt Để Quy Trình Bóc Tách, Xử Lý & Phục Vụ Dữ Liệu Tri Thức OKF v2.5

- **Ngày thực hiện:** `2026-12-30`
- **Phạm vi kiểm toán:** Toàn trình 6 tầng từ Hub (`ccba-agent-platform/packages/ccba-legal-intel`) đến Spoke (`ccba-legal-knowledge`, `117` bundles: `63` `01_vbpl`, `17` `02_qcvn`, `34` `03_tcvn`, `3` `04_appendices` `[đo thực tế]`) và tầng phục vụ RAG / MCP (`ccba-legal-rag`) / NotebookLM / Visual Diff.
- **Phương pháp luận:** Double-Pass Adversarial Review (Vòng 1: Code-First Research đọc trực tiếp mã nguồn thực thi; Vòng 2: Self-Adversarial Review đo kiểm thực nghiệm và phản biện giả định trên dữ liệu sống).

---

## 1. Bản Đồ Kiến Trúc Thực Tế & Bức Tranh Tổng Thể 6 Tầng

```mermaid
flowchart LR
    A["Tầng 1: Thu thập & Tiền xử lý\nTVPLCrawler / Vault\nDocxCanonicalSanitizer v2.0 (5-Zone)"] --> B1["Tầng 2A: Nhánh VBPL_ADMIN\nMammoth + table_extractor.py\n+ _vbpl_appendix_renderer.py"]
    A --> B2["Tầng 2B: Nhánh TECHNICAL_TCVN/QCVN\nstrategy.py + heading/table/formula/figure\n+ exporter.py"]
    B1 -. "CHỈ chạy khi gọi thủ công\nspoke_cli upgrade-v25 --visual-rehydrate" .-> C1["Tầng 3A: _vbpl_primary_body_rehydrator.py\n(Tách Base64, khôi phục bảng __STT__)"]
    B2 -. "CHỈ chạy khi gọi thủ công\nspoke_cli upgrade-v25 --visual-rehydrate" .-> C2["Tầng 3B: _standard_visual_rehydrator.py\n(Unfold bảng 2-up, Hard Fence hình, Đơn vị)"]
    B1 --> D["Tầng 4: Đóng gói AST & Catalog\nast_qa_generator.py + index_builder.py"]
    B2 --> D
    C1 --> D
    C2 --> D
    D --> E["Tầng 5: Kiểm định 15-Gate CI\nvalidate_legal_spoke.py\n+ render_bundle_visual_diff.py"]
    E --> F["Tầng 6: Phục vụ Hạ nguồn\nLegalKnowledgeEngine + FederatedLegalEngine\n+ MCP ccba-legal-rag + NotebookLM"]
```

Dù toàn bộ `117/117` bundle hiện tại đều vượt qua `validate_legal_spoke.py --no-cache` với `Errors: 0 | Warnings: 0` `[đo thực tế]`, việc rà soát xuyên suốt 6 tầng cho thấy các lỗi hiển thị từng phải xử lý lẻ tẻ thời gian qua (bảng bị gộp, `CHÚ DẪN` đảo vị trí, dòng chú dẫn/đơn vị bị thăng cấp `##`, mất `MissingUnits` khi chạy `upgrade-v25` thiếu cờ `--visual-rehydrate`) đều bắt nguồn từ **7 khoảng trống kiến trúc hệ thống** dưới đây.

---

## 2. Bảy Khoảng Trống & Bất Đồng Bộ Cốt Lõi (Kèm Số Liệu `[đo thực tế]`)

### GAP-01 (Nghiêm trọng nhất — Mất mát tri thức RAG): Rơi âm thầm `1.133` điều khoản do va chạm định danh `<a id="...">` & Cắt cụt `997` điều khoản do lẫn Anchor tài sản vào AST
- **Bằng chứng mã nguồn:**
  - `heading_handler.py:249,291` sinh anchor `<a id="muc-1">`, `<a id="muc-1-1">` mà **không gắn tiền tố `ctx.current_part` (`p01..p10`)** cho văn bản đa phần (trái ngược với ADR-0044 đã gắn `bang_p01_01` cho bảng biểu) và không gắn tiền tố phụ lục cho các mục đánh số `1.1` bên trong `annexes/*.md`.
  - `ast_qa_generator.py:256-271` quét **mọi thẻ `<a id="...">`** (kể cả `formula-*`, `hinh-*`, `bang-*`) làm ranh giới điều khoản AST và bỏ qua toàn bộ anchor trùng qua tập `seen_anchors` toàn cục (`if anc_id in seen_anchors: continue`).
- **Hệ quả định lượng `[đo thực tế]`:**
  1. **`1.133` điều khoản/mục có anchor bị rơi hoàn toàn khỏi `clauses.json` trên `47` bundle** (chia theo 3 nguyên nhân gốc: `643` mục cùng file trong QCVN/TCVN đa phần hoặc lặp mục lục; `255` mục va chạm xuyên file giữa thân chính và `annexes/`; `235` khoản trích dẫn sửa đổi trong `01_vbpl` như `nghi_dinh_35_2023_nd_cp`, `luat_57_2024_qh15`).
  2. Điển hình: `qcvn_07_2023_bxd` (gồm 10 quy chuẩn thành phần `QCVN 07-1..07-10`) bị rơi **`487` mục** — khiến **9/10 phần (`QCVN 07-2` đến `QCVN 07-10`, như Chiếu sáng đô thị, Chất thải rắn, Cấp điện...)** trả về **`0` kết quả** trên `FederatedLegalEngine` RAG `[đo thực tế]`.
  3. **`1.827` anchor phi điều khoản** (`734` `bang-*`, `636` `formula-*`, `457` `hinh-*`) bị nạp nhầm làm "điều khoản" trong `clauses.json`, làm **`997` điều khoản quy phạm bị cắt cụt `line_end` ngay trước công thức/bảng/hình của chính điều khoản đó** trong chunk BM25/Embedding RAG, đồng thời sinh ra **`1.097` câu hỏi rác** trong `qa_benchmark.json` (ví dụ: `"Quy định tại ![Hình 1](figures/images/hinh_1.png) của QCVN 07:2023/BXD... là gì?"`, `"Quy định tại $$L_{CV} = ...$$ ... là gì?"`) `[đo thực tế]`.

### GAP-02 (Nghiêm trọng — Đứt gãy tầng phục vụ MCP/Engine): `LegalKnowledgeEngine.get_clause` trả về `None` hoặc crash `ValueError` trên 100% điều khoản thuộc `271` tệp `annexes/*.md`
- **Bằng chứng mã nguồn:**
  - `engine.py:76-81` (`canonicalize_clause_id`): regex `m_muc` chỉ nhận chữ số `[0-9]+`, không nhận ký tự chữ cái đầu mục phụ lục (`A.1`, `D.6.1`, `I.1.1.1`). Khi truyền `"I.1.1.1"`, hàm trả về `"i.1.1.1"` (còn dấu chấm `.`), dẫn tới `engine.py:674-675` ném lỗi giả `ValueError: Path traversal detected in canonical clause_id: 'i.1.1.1'` `[đo thực tế]`.
  - `engine.py:680-687` (`get_clause`): chỉ cắt văn bản trên `bundle_data["md_text"]` (tệp `<slug>.md` gốc), **bỏ qua hoàn toàn trường `source_file: "annexes/..."`** đã có trong `clauses.json`! Khi truyền `"muc-i-1-1-1"` của `tcvn_5575_2024`, hàm trả về `None` `[đo thực tế]`.
  - `engine.py:710`: `get_clause` vẫn rò rỉ đường dẫn tuyệt đối máy chủ `"bundle_path": str(bundle_dir)`, bất nhất với hợp đồng bảo mật zero-host-path tại `_bundle_assets.py:8`.

### GAP-03 (Kiến trúc Pipeline — Phân mảnh 2 pha "Convert vs Rehydrate"): Chuyển đổi gốc (`ingest` / `convert`) không tự chạy Rehydrator và không đồng nhất với `upgrade-v25`
- **Bằng chứng mã nguồn:**
  - `docx_converter.py:98-115` gọi `process_technical_standard_strategy` (`strategy.py` -> `exporter.py`) và `process_vbpl_bundle` (`vbpl_admin.py`), nhưng **cả hai hàm này đều không gọi `rehydrate_standard_visual_fidelity` hay `rehydrate_vbpl_primary_markdown`** `[đo thực tế]`.
  - Do đó, bất kỳ văn bản mới nào nạp qua `spoke_cli.py ingest` hoặc `ccba_legal convert` đều sẽ tái diễn lỗi Mammoth Base64 inline, bảng `__STT__` bị trải phẳng, bảng 2-up chưa unfold, hoặc `CHÚ DẪN` chưa qua Hard Fence cho đến khi có người nhớ chạy thêm lệnh thủ công `spoke_cli.py upgrade-v25 --visual-rehydrate`.
  - Ngược lại, nếu chạy `spoke_cli.py upgrade-v25` **không kèm** `--visual-rehydrate`, `_stage_clean_tables` / `classify_and_extract_tables` có thể làm lệch `MissingUnits` (như thực tế đo được `MissingUnits=7` trên `tcvn_5575_2024` trước khi chạy lại kèm `--visual-rehydrate` `[đo thực tế]`).
  - `exporter.py:79,152,215-218` vẫn chứa các giá trị hardcode di sản: `"timestamp": "2026-08-26T00:00:00Z"` (còn tồn tại trong **`24` bundle** `[đo thực tế]`), dòng chân trang `[Danh Mục Sơ Đồ Khí Động](figures/figures_catalog.yaml)` của TCVN 2737 (còn tồn tại trong **`31` bundle** QCVN/TCVN không liên quan đến khí động `[đo thực tế]`), và `setdefault("issued_date", today)` vi phạm `RULE-1.5` (cấm bịa ngày ban hành/hiệu lực).

### GAP-04 (Phân mảnh Lược đồ Dữ liệu Bảng): Tồn tại `4` trình xuất bảng song song và `4` biến thể schema trong `tables/json/*.json`
- **Bằng chứng mã nguồn & Số liệu `[đo thực tế]`:**
  - Hiện có **4 module xử lý bảng riêng rẽ** trong Hub: `table_extractor.py` (cho `01_vbpl`), `standard/handlers/table_handler.py` (cho `02_qcvn`/`03_tcvn`), `_vbpl_appendix_renderer.py` (cho phụ lục VBPL), và `modernize.py` / `table_cleaner.py` (di sản).
  - Trong khi `tables_catalog.json` đã được hợp nhất lên schema `dict` v2.5 (ADR-0046), các tệp dữ liệu con `tables/json/*.json` (`1.053` bảng `[đo thực tế]`) không được Gate 13 kiểm tra schema và đang bị phân mảnh thành **4 định dạng khác nhau**:
    1. `dict` dùng khóa `table_title` + `headers` + `rows`: **`663` bảng** (`505` TCVN, `158` QCVN) `[đo thực tế]`.
    2. `dict` dùng khóa `title` + `columns`/`rows`: **`326` bảng** (`250` VBPL, `71` QCVN, `5` TCVN) `[đo thực tế]`.
    3. `dict` thiếu cả `title` lẫn `table_title`: **`59` bảng** (`49` QCVN, `10` TCVN) `[đo thực tế]`.
    4. Raw JSON `list` `[...]` (không có object gốc): **`5` bảng** (`3` VBPL, `2` QCVN) `[đo thực tế]`.
  - Ngoài ra có **`156` bảng** lệch trường `footnotes` giữa `tables_catalog.json` và `tables/json/<id>.json` `[đo thực tế]`.

### GAP-05 (Nhận diện Cấu trúc QCVN lai Điều–Khoản & Liên kết `#anchor`): `81` dòng danh mục/khoản bị thăng cấp nhầm thành `## <num> IN HOA` và `87` liên kết `#anchor` đứt
- **Bằng chứng mã nguồn & Số liệu `[đo thực tế]`:**
  - Một số QCVN (như `qcvn_01_2020_bct`, `qcvn_26_2025_bnnmt`) được soạn thảo theo cấu trúc hành chính `Điều 1 / Khoản 1., 2., 3.` hoặc danh sách liệt kê `1. Máy ép...;` (`qcvn_12_2014_bxd` `Phụ lục E`: `1 Dây PE;`, `2 Dây dẫn...;`). Khi đi qua `heading_handler.py`, các dòng này bị thăng cấp nhầm thành Heading cấp chương `## 1 MÁY ÉP...;` IN HOA. Toàn kho hiện còn **`81` dòng `## <num>` nghi vấn** (kết thúc bằng `;`, `:`, hoặc dài `> 18` từ) `[đo thực tế]`.
  - Toàn kho hiện có **`87` liên kết `#anchor` nội bộ bị đứt** `[đo thực tế]`, gồm:
    - **`55` bookmark chú thích chân trang Word** (`#_ftn2..#_ftn50`, `#_Toc...`) do Mammoth rò rỉ trong các bản VBHN/VBPL (như `14_vbhn_bgddt.md`), chưa được `DocxCanonicalSanitizer` hoặc `normalize_docx_markdown` bóc sạch.
    - **`32` liên kết mục lục/tham chiếu chéo** trong `qcvn_06_2022_bxd` (`#phu-luc-a..i` nằm ở tệp `annexes/` thay vì tệp gốc) và `thong_tu_09_2023_tt_bxd` trỏ sang `qcvn_06_2022_bxd.md#muc-a-2-3` (lẽ ra phải trỏ vào `annexes/phu_luc_a_...md#muc-a-2-3` sau khi tách modular annexes!). Gate 2 hiện mới kiểm tra sự tồn tại của tệp đích, chưa kiểm tra `#fragment` bên trong tệp đích.

### GAP-06 (Đồng bộ 4 Ngăn Kéo Chuyên Biệt & Tầng Tìm Kiếm RAG/MCP):
- **Biểu mẫu `templates/` (`211` biểu mẫu `[đo thực tế]`):**
  - **`0 / 211` biểu mẫu** có mặt trong `FederatedLegalEngine` (`template_chunks_in_federated_rag = 0` `[đo thực tế]`): khi người dùng tìm kiếm nội dung chỉ nằm trong mẫu đơn/biên bản qua `search_legal_corpus`, hệ thống RAG hoàn toàn mù thông tin (chỉ tra được nếu đã biết trước `doc_id` và `template_id` để gọi `get_legal_template`).
  - Vẫn tồn tại **3 kiểu header tệp biểu mẫu** (`199` tệp có YAML frontmatter `---`, `9` tệp chỉ có callout `# Phụ lục... ---`, `3` tệp raw không header `[đo thực tế]`).
  - Nhánh `TECHNICAL_TCVN`/`TECHNICAL_QCVN` (`exporter.py:259`) hiện gán cứng `templates_count: 0`, chưa tách các phụ lục biểu mẫu hành chính/phiếu kiểm tra trong QCVN/TCVN sang `templates/`.
- **Hình ảnh `figures/` (`487` mục catalog, `486` thẻ card, `333` ảnh chưa đăng ký `[đo thực tế]`):**
  - `8` bundle (`4` QCVN, `4` TCVN) có `figures_catalog.yaml` chưa mang `schema_version` v2.5; lệch `1` thẻ card (`487` catalog vs `486` card) `[đo thực tế]`.
  - `333` tệp ảnh đang được tham chiếu hợp lệ trong bảng/văn bản (`189` hình phác họa ô bảng `tbl_*`, `5` ảnh inline VBPL, `139` sơ đồ/media khác `[đo thực tế]`) chưa được ghi nhận vào `figures_catalog.yaml` (thậm chí `ensure_minimal_figures_catalog` ghi `total_figures: 0` dù vừa trích xuất `64` ảnh inline trong `thong_tu_37_2026_tt_bxd`).
  - MCP server `ccba-legal-rag` (`mcp_server.py:26-37`) đã có `get_legal_clause`, `get_legal_table`, `get_legal_template`, `get_legal_annex` nhưng **thiếu `get_legal_figure`** để truy xuất thẻ thị giác `figures/cards/*.md` & `figures_catalog.yaml`.
- **Phụ lục `annexes/` (`271` tệp `[đo thực tế]`):**
  - Là ngăn kéo duy nhất trong 4 ngăn kéo (ADR-0036) **chưa có `annexes_catalog.json`** để lưu `annex_id`, `title`, `normative_status` (`Quy định` / `Tham khảo`), `pdf_page_start/end`, `sha256`, và `referenced_by_clauses`.

### GAP-07 (Mã Di Sản & Độ Lệch Công Cụ Kiểm Định):
- **Mã di sản mâu thuẫn ADR trong Hub:** `modernize.py:216` (`MathEquationConverter`) vẫn sinh `\tag{...}` (vi phạm ADR-0038/0044 yêu cầu `\qquad (X)` cho môi trường đa dòng); `gold_standard/processor.py` vẫn ghi docstring/logic OKF v2.2; trong Spoke `scripts/sync_notebooklm_knowledge.py:296` đang có lỗi `F821 Undefined name 're'` `[đo thực tế]`.
- **Độ lệch nhẹ Metadata ↔ Registry:** Chỉ còn `2` bundle lệch trường `issued_by` giữa `metadata.yaml` và `legal_registry.yaml` (`meta_reg_drift={'issued_by': 2}` `[đo thực tế]`).
- **Visual Diff Inspector (`.md/tools/render_bundle_visual_diff.py`):** Đang đặt ở `.md/tools/` và lặp lại một phần biểu thức regex của Sub-Gate 14.4/14.5 thay vì import chung bộ rule kiểm toán DOM từ một module thư viện duy nhất tại Hub (`ccba_legal.visual_parity`).

---

## 3. Báo Cáo Phản Biện Vòng 2 (Self-Adversarial Review — Kiểm Chứng 5 Giả Định)

Theo Quy tắc #8 (Double-Pass Adversarial Review), 5 giả định kỹ thuật đã được kiểm chứng thực nghiệm trước khi đưa ra đề xuất; trong đó **2 giả định ban đầu đã bị bác bỏ hoàn toàn** nhờ dữ liệu thực:

| # | Giả định ban đầu | Phép thử thực nghiệm trên 117 bundle | Kết luận Vòng 2 |
| :-: | :--- | :--- | :--- |
| **A1** | *"39,5% điều khoản thiếu `pdf_page_start` là do chưa tải PDF từ Google Drive Vault về đĩa cục bộ."* | Quét toàn bộ `sources/*.pdf` đối chiếu `pdf_origin` trên `25.164` điều khoản. | **BÁC BỎ & LOẠI BỎ.** Có **`0`** điều khoản thiếu PDF cục bộ `[đo thực tế]`. Trong `9.928` mục `null`: `7.062` mục (`71,1%`) thuộc `gazette_scan_pdf` (tuân thủ đúng ADR-0046 cấm gán trang giả trên bản scan không có lớp chữ); `1.185` mục (`11,9%`) là anchor `formula-/hinh-/bang-` nạp nhầm vào `clauses.json`; chỉ còn `1.681` mục (`6,7%` tổng kho) là miss thực sự trên Vector PDF do ký hiệu toán học/thứ tự monotonic. |
| **A2** | *"333 tệp ảnh trong `figures/images/` không nằm trong `figures_catalog.yaml` là ảnh rác mồ côi cần xóa."* | Quét đối chiếu toàn bộ `333` tên tệp ảnh với toàn bộ `*.md` trong từng bundle. | **BÁC BỎ & LOẠI BỎ.** **`333/333` (`100%`) tệp ảnh đều đang được tham chiếu sống** trong bảng và thân văn bản (`189` ảnh ô bảng `tbl_*`, `139` sơ đồ, `5` ảnh inline VBPL) `[đo thực tế]`. Xóa chúng sẽ gây vỡ `333` hình minh họa! Giải pháp đúng là **đăng ký bổ sung phân loại `role`** vào `figures_catalog.yaml`. |
| **A3** | *"Việc nạp `<a id='formula-...'>`, `<a id='hinh-...'>`, `<a id='bang-...'>` vào `clauses.json` làm cắt cụt nội dung điều khoản cha."* | Đo khoảng cách `line_start..line_end` trên `clauses.json` và `FederatedLegalEngine._chunks`. | **XÁC NHẬN ĐÚNG (`997` điều khoản bị cắt cụt `[đo thực tế]`).** `FederatedLegalEngine` cắt lát văn bản theo `line_start..line_end` của `clauses.json`, khiến điều khoản quy phạm bị đứt ngay trước công thức/bảng/hình của chính nó. |
| **A4** | *"Thiếu tiền tố `part_id` trên anchor `muc-*` làm mất các phần 2..10 của văn bản đa phần trên hệ thống tìm kiếm RAG."* | Khởi chạy `FederatedLegalEngine` thực tế và truy vấn nội dung Phần 7 & Phần 9 của `QCVN 07:2023/BXD`. | **XÁC NHẬN ĐÚNG (`0` hit cho Phần 7 và Phần 9; `487` mục bị rơi riêng tại `QCVN 07` `[đo thực tế]`).** |
| **A5** | *"MCP `get_legal_clause` đọc được các mục trong `annexes/*.md` vì `clauses.json` đã lưu `source_file`."* | Gọi trực tiếp `LegalKnowledgeEngine.get_clause("tcvn_5575_2024", "I.1.1.1")` và `"muc-i-1-1-1"`. | **BÁC BỎ GIẢ ĐỊNH AN TOÀN — PHÁT HIỆN LỖI MỚI.** `"I.1.1.1"` ném `ValueError` giả hiệu CWE-22, còn `"muc-i-1-1-1"` trả về `None` do `get_clause` chỉ đọc `<slug>.md` gốc `[đo thực tế]`. |

---

## 4. Phân Loại Hiện Trạng & Ma Trận Lộ Trình Chuẩn Hóa (`Giá trị × Độ phức tạp × Rủi ro × KISS`)

### 4.1. Phân loại rạch ròi 3 nhóm năng lực
1. **Nhóm `"đã tồn tại"` (Giữ nguyên & Tái sử dụng 100%, không viết lại):**
   - Tiền xử lý OpenXML 5-Zone (`DocxCanonicalSanitizer v2.0`, `_docx_zones.py`), giải mã MathType OLE nhị phân MTEF (`mtef_parser.py`, `omml.py`), chuyển đổi WMF/EMF sang PNG/SVG, ghép dọc sơ đồ đa tầng (`_figure_zone_helpers.py`), Hard Fence `CHÚ DẪN`/`CHÚ THÍCH` (`_standard_figure_fence.py`), unfold bảng song song 2-up & tách stacked `<br>` 4-Key (`_vision_tiny_preprocessor.py`, `_standard_dom_rehydrator.py`), bảo vệ symlink CWE-22 (`_bundle_assets.py`), và bộ khung Pstack 5-Block (`verify_legal_harness.py`, ngân sách `15/15` script tại `scripts/`).
2. **Nhóm `"cần thay đổi code hiện có"` (Hợp nhất & Vá lỗi đồng bộ trên module sẵn có):**
   - **Hợp nhất Pipeline 1-Pha (Idempotent Single-Pass Convert):** Gọi trực tiếp bước rehydrate thị giác bên trong `export_standard_bundle` (`exporter.py`) và `process_vbpl_bundle` (`vbpl_admin.py`); gỡ bỏ chuỗi hardcode `"Danh Mục Sơ Đồ Khí Động"`, `"2026-08-26T00:00:00Z"`, và `setdefault("issued_date", today)` (dọn sạch `31` + `24` bundle bị ảnh hưởng).
   - **Chuẩn hóa Định danh AST Không Va Chạm & Tách Rạch Ròi Anchor Tài Sản:**
     - Gắn tiền tố `part_id` (`muc-p02-1-1`) cho văn bản đa phần, tiền tố `annex` (`phu-luc-a-muc-1-1`) cho mục đánh số thuần chữ số trong phụ lục, và ngữ cảnh khoản trích dẫn sửa đổi trong `01_vbpl` — khôi phục toàn bộ **`1.133` điều khoản** bị rơi.
     - Trong `ast_qa_generator.py`: chỉ coi anchor cấu trúc quy phạm (`phan-*`, `chuong-*`, `muc-*`, `dieu-*`, `phu-luc-*`) là nút `clauses.json` (loại `1.827` anchor `formula-*`/`hinh-*`/`bang-*` khỏi danh sách cắt lát điều khoản cha, chuyển chúng vào `adjacency.formulas` / `adjacency.figures` / `adjacency.tables` của điều khoản cha!). Một thay đổi ~35 dòng code giải quyết đồng thời **3 lỗi lớn**: hết cắt cụt `997` điều khoản cha, hết `1.097` câu hỏi QA rác, và loại bỏ `1.185` mục `pdf_page_start=null` ảo!
   - **Sửa `LegalKnowledgeEngine.get_clause` & `FederatedLegalEngine`:**
     - Mở rộng `canonicalize_clause_id` nhận đầu mục phụ lục (`A.1`, `I.1.1.1`, `p02-1.1`), cho `get_clause` đọc đúng tệp `matched_node["source_file"]` (`annexes/*.md`) và bỏ trường rò rỉ `"bundle_path"` tuyệt đối.
     - Cho `FederatedLegalEngine._load_corpus` nạp bổ sung các chunk từ `templates_catalog.json` (`211` biểu mẫu) và `tables_catalog.json` (tiêu đề + headers) để tìm kiếm toàn diện 4 ngăn kéo.
   - **Chuẩn hóa Schema `tables/json/*.json` & `templates/*.md` & `figures_catalog.yaml`:**
     - Thống nhất 1 hàm ghi `write_table_json_v25` dùng chung cho cả `table_extractor.py` và `table_handler.py` (đồng bộ khóa `table_id`, `title`, `headers`, `rows`, `footnotes`, `unit`), nâng cấp `1.053` tệp `tables/json/*.json` về 1 schema duy nhất.
     - Chuẩn hóa `12` tệp `templates/` còn thiếu YAML frontmatter về cùng chuẩn frontmatter với `199` tệp còn lại; cập nhật `8` `figures_catalog.yaml` thiếu `schema_version` và đăng ký `333` ảnh `table_cell_sketch` / `inline_diagram` vào `figures_catalog.yaml`.
   - **Chống thăng cấp nhầm `## <num>` trong QCVN kiểu Điều–Khoản & Bóc sạch link `#_ftn` / sửa `re`:**
     - Trong `heading_handler.py`: khi văn bản đang ở ngữ cảnh `Điều X` (hoặc dòng kết thúc bằng `:` / `;`), định tuyến `1. ...` làm khoản/mục liệt kê thay vì `## 1 IN HOA` (xử lý `81` dòng nghi vấn).
     - Gỡ thẻ `<a href="#_ftn...">` của Mammoth (`55` link) và cập nhật `32` link `#phu-luc-*` / `#muc-a-*` trỏ đúng sang `annexes/phu_luc_*.md#...`; thêm `import re` tại `scripts/sync_notebooklm_knowledge.py:15`; dọn `modernize.py` không sinh `\tag{...}`.
3. **Nhóm `"cần triển khai mới"` (Bổ sung các mảnh ghép còn khuyết với thiết kế tinh gọn KISS):**
   - **`annexes/annexes_catalog.json`** (hoàn thiện mảnh ghép catalog cuối cùng của 4 ngăn kéo ADR-0036 cho `271` phụ lục).
   - **MCP Tool `get_legal_figure`** trong `ccba-legal-intel/mcp_server.py` (truy xuất thẻ thị giác `figures/cards/*.md` + metadata `figures_catalog.yaml` an toàn CWE-22).
   - **3 Sub-Gate CI Mới trong `validate_legal_spoke.py`** (không tăng số lượng file trong `scripts/`, giữ nguyên trần `15/15`):
     - *Sub-Gate 2.4 (Internal & Cross-Bundle `#anchor` Target Integrity):* Chặn mọi liên kết `#fragment` trỏ tới `id` không tồn tại và chặn **100% duplicate `<a id="...">` trong cùng một tệp Markdown**.
     - *Sub-Gate 5.4 (AST Purity & Zero Dropped Clauses):* Chặn anchor `formula-/hinh-/bang-` lọt vào `clauses.json` và đối soát số lượng anchor quy phạm trong Markdown khớp 1:1 với `clauses.json` (`0` dropped clauses).
     - *Sub-Gate 13.6 (`tables/json/*.json` Schema & Catalog Parity):* Cưỡng chế 100% tệp `tables/json/*.json` tuân thủ schema `dict` v2.5 và khớp `unit`/`footnotes`/`rows_count` với `tables_catalog.json`.

---

### 4.2. Ma trận Đánh giá & Thứ tự Ưu tiên Thực thi (`Giá trị × Độ phức tạp × Rủi ro × KISS`)

| Đợt (Wave) | Hạng mục Chuẩn hóa Trọng tâm | Phân loại | Giá trị | Độ phức tạp | Rủi ro | Điểm KISS & Lý do |
| :-: | :--- | :---: | :---: | :---: | :---: | :--- |
| **Wave A (P0 — Cốt lõi AST & RAG/MCP)** | 1) Tách `formula-/hinh-/bang-` khỏi `clauses.json` (`997` điều hết cụt, xóa `1.097` QA rác);<br>2) Định danh `part_id`/`annex` chống trùng anchor (khôi phục `1.133` điều khoản, mở khóa `QCVN 07-2..10`);<br>3) Sửa `get_clause` đọc `annexes/*.md` + `A.1`/`I.1.1.1` + nạp `templates/` vào `FederatedLegalEngine`;<br>4) Mở *Sub-Gate 5.4*. | Thay đổi code hiện có + Sub-Gate mới | **Rất cao (10/10)** — Khôi phục trực tiếp độ chính xác truy xuất RAG & MCP cho AI Agent | **Trung bình** (~120 dòng tại `ast_qa_generator.py`, `heading_handler.py`, `engine.py`, `federated_rag.py`) | **Thấp** (Giữ tương thích ngược alias `muc-1-1` cho Phần 1) | **Cao** — Sửa đúng tại nút thắt cổ chai `ast_qa_generator` & `get_clause`, không sinh thêm lớp trừu tượng mới. |
| **Wave B (P1 — Hợp nhất Pipeline 1-Pha & Sửa Link/Heading)** | 1) Tích hợp trực tiếp Rehydrator vào `convert_docx_to_okf_bundle` (xóa độ lệch `convert` vs `upgrade-v25`);<br>2) Xóa hardcode `"Sơ Đồ Khí Động"` (`31` file), `"2026-08-26"` (`24` file), `setdefault(today)`;<br>3) Hạ cấp `81` dòng `## <num>` giả trong QCVN kiểu Điều–Khoản & dọn `87` link `#anchor` đứt + `import re` NotebookLM;<br>4) Mở *Sub-Gate 2.4*. | Thay đổi code hiện có + Sub-Gate mới | **Cao (9/10)** — Đảm bảo nạp mới 1 lệnh đạt chuẩn 100% Visual Diff ngay từ đầu | **Trung bình** (~90 dòng tại `exporter.py`, `vbpl_admin.py`, `heading_handler.py`) | **Thấp–TB** (Cần kiểm tra kỹ các QCVN có `Điều` thật vs `Mục` số) | **Cao** — Loại bỏ thao tác vá hậu kỳ thủ công, đúng tinh thần Automation-First (ADR-0058). |
| **Wave C (P1 — Đồng bộ 100% Lược đồ 4 Ngăn kéo)** | 1) Hợp nhất 1 schema v2.5 duy nhất cho `1.053` tệp `tables/json/*.json` & đồng bộ `156` `footnotes` (*Sub-Gate 13.6*);<br>2) Chuẩn hóa `12` biểu mẫu thiếu frontmatter; nâng cấp `8` `figures_catalog.yaml` & đăng ký `333` ảnh `table_cell_sketch`/`inline_diagram`;<br>3) Đồng bộ `2` bundle lệch `issued_by`. | Thay đổi code hiện có + Sub-Gate mới | **Cao (8,5/10)** — Đạt tính chính tắc tuyệt đối trên mọi tệp JSON/YAML con cho máy đọc | **Thấp–TB** (~80 dòng hợp nhất serializer + chạy `upgrade-v25` toàn kho) | **Rất thấp** (Chỉ chuẩn hóa cấu trúc JSON/frontmatter, không đổi văn bản quy phạm) | **Rất cao** — Dùng lại 1 hàm serializer duy nhất thay vì 4 nhánh tự ghi JSON khác nhau. |
| **Wave D (P2 — Hoàn thiện Hệ sinh thái 4 Ngăn kéo & Công cụ)** | 1) Bổ sung `annexes/annexes_catalog.json` (`271` phụ lục) & MCP tool `get_legal_figure`;<br>2) Rút lõi rule DOM của `render_bundle_visual_diff.py` về `ccba_legal.visual_parity` để dùng chung 1:1 với Gate 14;<br>3) Cải thiện `locate_pdf_page_spans` cho `1.681` điều khoản chứa KaTeX trên Vector PDF & thu hồi mã chết `\tag{}` trong `modernize.py`. | Triển khai mới + Dọn di sản | **Trung bình–Cao (7,5/10)** — Khép kín 4/4 catalog ngăn kéo & đồng nhất công cụ Visual Diff | **Trung bình** (~140 dòng mới tại Hub + test MCP) | **Rất thấp** (Bổ sung thêm metadata & read-only MCP tool) | **Cao** — Tái sử dụng nguyên mẫu `_bundle_assets.py` (CWE-22) có sẵn cho `get_legal_figure`. |
