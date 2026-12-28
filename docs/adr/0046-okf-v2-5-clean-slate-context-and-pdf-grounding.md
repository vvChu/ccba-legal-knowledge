---
pillar: 1
---
# ADR 0046: Kiến Trúc OKF v2.5 Clean-Slate — Tiền Xử Lý 5-Zone OpenXML, Đối Chứng PDF Số Hóa 4 Hạng & Ngữ Cảnh Quan Hệ 1-Hop

## 1. Trạng Thái (Status)
**ACCEPTED & ADOPTED** (2026-12-28)  
*Hội tụ qua Quy trình Kiểm chứng Đối kháng 2 Vòng (`/plan`), Phỏng vấn Thiết kế (`/ccba-grilling`) và Kiểm toán Ngang hàng Độc lập (`ccba-peer` `ADR-0067`).*

---

## 2. Bối Cảnh (Context)
Khi mở rộng kho tri thức pháp lý `ccba-legal-knowledge` lên **117 gói văn bản** (`114` văn bản quy phạm và tiêu chuẩn kỹ thuật, `1.131` bảng CSV/JSON, `226` biểu mẫu hành chính), quá trình kiểm toán pháp y toàn kho đã phát hiện 5 điểm nghẽn kiến trúc của chuẩn OKF v2.4:
1. **Nhiễu Cấu Trúc OpenXML Đặc Thù Từ Nguồn TVPL:** `95/111` tệp `.docx` chứa hơn `3.800` thẻ `<w:bookmarkStart/End>` chẻ nhỏ `<w:r>`, `103` bảng chữ ký `Nơi nhận:` nằm giữa tài liệu trước `PHỤ LỤC`, `73` tệp dùng `<w:br/>` trong ô bảng, `7` tệp có `<mc:Fallback>` nhân đôi nội dung, và bảng khung biểu mẫu tràn sang ngăn kéo `tables/`.
2. **Lỗi Nhân Ba Chuỗi Ô Bảng (`Cell Text Triplication`) & Xung Đột Lược Đồ Catalog:** `142/1.131` bảng CSV/JSON trên `17` gói bị nhân ba chữ do lỗi lịch sử `CT_Tc.itertext()`; regex tiêu đề `"Bảng số XX"` bắt nhầm chữ `"s"` ghi đè thành `bang_s.csv`; `tables_catalog.json` tồn tại song song 2 lược đồ (`list` và `dict`).
3. **Nhiễu Định Danh Biểu Mẫu Hành Chính:** Bộ bóc tách biểu mẫu đọc nhầm ô góc trái Quốc hiệu (`NHÀ THẦU THẨM TRA`, `TÊN CƠ QUAN, TỔ CHỨC`) làm tên tệp có dấu tiếng Việt và thiếu danh mục chuẩn `templates_catalog.json`.
4. **Điểm Mù Nguồn Gốc PDF Công Báo vs PDF Số Hóa Ký Số:** Tệp PDF Công báo thường là bản scan ảnh rỗng lớp chữ (trước đây được chấm khống `100.0%` Text Parity), trong khi `48` tệp PDF số hóa gốc (gồm `20` bản ký số PKCS#7 `/ByteRange` VGCA và `28` bản vector gốc) chưa được tách bạch để làm trọng tài đối chứng 3 chiều độc lập.
5. **Chi Phí Lượt Gọi Công Cụ Của AI Agent:** `index.md` chỉ có 18 dòng tĩnh, `clauses.json` thiếu đường dẫn phân cấp (`breadcrumb`), thiếu tọa độ trang PDF (`pdf_page_start/end`) và thiếu cạnh liên kết 1-hop (`Điều khoản ↔ Bảng ↔ Biểu mẫu`), buộc Agent phải đọc mò nhiều tệp.

---

## 3. Quyết Định Thiết Kế (Decision)

Hệ thống ban hành tiêu chuẩn **OKF v2.5 Universal Clean-Slate (Zero Legacy Shims)** với 5 bất biến kỹ thuật bắt buộc:

### A. Tiền Xử Lý Nguồn 2 Tầng & Phân Vùng 5-Zone (`DocxCanonicalSanitizer v2.0`)
1. **Tầng 0 (`Format Gate`):** Mọi tệp `.doc` cổ điển (`OLE2` hoặc HTML giả danh `.doc` từ TVPL) bắt buộc qua kiểm tra allowlist magic-bytes, từ chối symlink, lưu trữ nguyên bản tại `sources/<slug>_raw.doc`, chuyển đổi sang `.docx` qua `ccba_ooxml:run_soffice` với `-env:UserInstallation` cô lập (tắt macro), và chặn fail-closed các tệp dùng bảng mã font phi Unicode (`.Vn*`, `VNI-*`).
2. **Tầng 1A & 1B (`Safe OpenXML Hygiene & 5-Zone DOM Partitioner` — 100% In-Memory):**
   - Gỡ bỏ banner đính kèm TVPL, gỡ vỏ hyperlink `thuvienphapluat.vn`, xóa `<w:bookmarkStart/End>` nằm ngoài complex field trước khi gộp run, cắt `<mc:Fallback>` khi `<mc:Choice>` có nội dung, và chuyển `<w:br/>` mềm trong `<w:tc>` thành `\n`; bảo vệ tuyệt đối `w:object`, `m:oMath`, `w:drawing`, `w:instrText`, `w:fldChar`, `w:footnoteReference`.
   - Phân vùng toàn bộ `<w:body>` thành 5 vùng: `ADMIN_HEADER`, `NORMATIVE_BODY`, `ADMIN_SIGNATURE` (thu hoạch tự động `signer` ở mọi vị trí), `TECHNICAL_ANNEX`, và `FORM_TEMPLATES` (cấm `table_extractor` trích bảng khung đơn hành chính và cấm giải nén bảng bố cục trong vùng biểu mẫu).

### B. Từ Điển 4 Hạng `pdf_origin` & Trọng Tài Đối Chứng PDF Số Hóa Ký Số
1. Mọi gói văn bản quy phạm bắt buộc định danh `pdf_origin` thuộc đúng 1 trong 4 hạng:
   - `born_digital_signed_pdf`: PDF số hóa gốc có chữ ký số PKCS#7 (`/ByteRange`, `/Type /Sig`).
   - `born_digital_vector_pdf`: PDF số hóa vector gốc không nhúng chữ ký số PKCS#7.
   - `docx_vector_rendered`: PDF vector kết xuất song song từ DOCX chuẩn kèm `sources/<slug>_raw_scan.pdf` (ADR 0043).
   - `gazette_scan_pdf`: PDF Công báo bản scan ảnh (chỉ dùng khi không có PDF số hóa gốc; kiểm chứng qua `sha256_scan_only` với `text_parity_rate: null`, nghiêm cấm trả khống `100.0%`).
2. Chỉ sử dụng nhóm `born_digital_*` làm **Trọng tài Đối chứng Độc lập 3 Chiều** (`PDF ↔ DOCX ↔ Markdown/CSV`); đồng thời ánh xạ tọa độ `pdf_page_start` / `pdf_page_end` trên toàn bộ các gói có lớp chữ vector.

### C. Lược Đồ Catalog Duy Nhất v2.5 & Định Danh ASCII Thuần Khiết
1. **Hợp nhất `tables/tables_catalog.json`:** Bắt buộc dùng duy nhất lược đồ `dict` (`schema_version: "2.5"`, khóa chuẩn `csv_path`, `json_path`, `title_source`, `referenced_by_clauses`); áp dụng đọc ô bảng trực tiếp theo phạm vi `<w:tc>` và kiểm định **Sub-Gate 13.5** chặn 100% lỗi nhân ba chuỗi ô.
2. **Chuẩn hóa `templates/templates_catalog.json` & ASCII Slug:** Loại bỏ khung Quốc hiệu / Tên cơ quan (`NĐ 30/2020/NĐ-CP`) khi trích tiêu đề biểu mẫu; 100% tên tệp biểu mẫu bắt buộc khớp biểu thức chính quy `^[a-z0-9_]+\.md$` (**Sub-Gate 8.4**).

### D. Cây Ngữ Cảnh Quan Hệ 1-Hop, Bản Đồ `index.md` & MCP Nguyên Tử Tất Định
1. **Giữ gốc `clauses.json` là `list[dict]`**, bổ sung vào từng node các trường tất định: `breadcrumb` (`Văn bản > Chương > Điều`), `pdf_page_start`, `pdf_page_end`, và `adjacency` hai chiều (`tables`, `templates`, `internal_refs`, `external_refs`); tiêm tiền tố `[NGỮ CẢNH: {breadcrumb}]` in-memory khi nạp chỉ mục Hybrid RAG.
2. **Nâng cấp `index.md` ($\le 120$ dòng)** thành Bản đồ Định vị Giao diện cho Agent có mục lục tọa độ dòng `[Lstart–Lend]` và đồ thị quan hệ 1-hop.
3. **Mở rộng 4 MCP Tools Nguyên Tử Tất Định** (`get_legal_clause`, `get_legal_table`, `get_legal_template`, `list_bundle_assets`) với kiểm soát chống symlink/CWE-22 hai tầng, không rò rỉ `bundle_path` tuyệt đối, quét Maskara fail-closed hai chiều và cảnh báo hiệu lực `RULE-3.1`.

### E. Giao Dịch Cutover Không Phá Hủy & Ranh Giới Spoke `formulas/`
1. Quá trình nâng cấp hàng loạt (`spoke_cli.py upgrade-v25`) bắt buộc thực thi theo giao dịch 4 bước (`.staging_v25/` $\to$ sao lưu $\to$ hoán đổi nguyên tử & kiểm định 15-Gate $\to$ tự động rollback nếu lỗi), khóa bảo vệ tuyệt đối thân chữ quy phạm `<slug>.md`, `figures/`, `annexes/` và `bang_so_sanh_thay_doi.md`.
2. Giữ nguyên 11 module giải toán tham số trong `formulas/` tại Spoke theo đúng **ADR 0020** (gắn chặt với dữ liệu bảng CSV cục bộ của TCVN/QCVN), không đẩy ngược dữ liệu chuyên ngành lên Hub.

---

## 4. Hệ Quả & Tác Động (Consequences)
- Triệt tiêu 100% lỗi nhân ba chuỗi ô bảng trên toàn kho, xóa sạch nợ kỹ thuật dual-schema và tên tệp biểu mẫu phi chuẩn.
- Giảm đáng kể số lượt gọi công cụ và lượng token tiêu thụ của AI Agent nhờ truy xuất nguyên tử tất định kết hợp đồ thị lân cận 1-hop và tọa độ trang PDF chính xác.

---
*Biên soạn bởi CCBA Agent Architecture Council.*
