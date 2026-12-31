# Bản Đồ Định Vị Gói Tri Thức OKF v2.5 Universal: TCVN 9411:2012

> [!NOTE]
> **Văn bản:** Tiêu chuẩn quốc gia TCVN 9411:2012 về Nhà ở liên kế - Tiêu chuẩn thiết kế
> **Cơ quan ban hành:** Bộ Khoa học và Công nghệ (Người ký: Nguyễn Quân).
> **Hiệu lực:** 2012-12-28 (`status: active`).
> **Mỏ neo PDF Công báo Scan (`gazette_scan_pdf`):** [tcvn_9411_2012.pdf](./sources/tcvn_9411_2012.pdf) *(SHA-256: `f6bcc3778b5c23c8a0b2ae805633cb6eaa5e09abc0165e7051b51db44cc754ff`)*. 

---

## 1. Thành Phần Giao Diện Agent (OKF v2.5 Universal Compartments)

- [Toàn văn Quy phạm](./tcvn_9411_2012.md) — Thân quy phạm nguyên văn có thẻ neo `#dieu-X`.
- [Metadata & Đồ thị Pháp lý](./metadata.yaml) — Thuộc tính hiệu lực, nguồn gốc 4 hạng `pdf_origin` và quan hệ.
- [Cây Điều Khoản AST & Ngữ Cảnh Lân Cận](./clauses.json) — `9` nodes kèm `breadcrumb`, `pdf_page` và `adjacency` 1-hop.
- [Bộ Kiểm Chuẩn Hỏi Đáp](./qa_benchmark.json) — `9` cặp đối soát.
- [Bảng Tra Cứu Số Liệu 2D](./tables/) — `3` bảng CSV/JSON chuẩn hóa ([tables_catalog.json](./tables/tables_catalog.json)).
- [Danh Mục Sơ Đồ & Thẻ Thị Giác](./figures/figures_catalog.yaml) — Sơ đồ SVG/PNG 300 DPI & thẻ tham số.

## 2. Bản Đồ Tọa Độ Cấu Trúc (`[Lstart–Lend]`)

- [1  PHẠM VI ÁP DỤNG](./tcvn_9411_2012.md#muc-1) `[L58–L61]`
- [2  TÀI LIỆU VIỆN DẪN](./tcvn_9411_2012.md#muc-2) `[L64–L93]`
- [3  THUẬT NGỮ VÀ ĐỊNH NGHĨA](./tcvn_9411_2012.md#muc-3) `[L96–L123]`
- [4  QUY ĐỊNH CHUNG](./tcvn_9411_2012.md#muc-4) `[L126–L169]`
- [5  YÊU CẦU VỀ QUY HOẠCH](./tcvn_9411_2012.md#muc-5) `[L172–L335]`
- [6  YÊU CẦU VỀ KIẾN TRÚC](./tcvn_9411_2012.md#muc-6) `[L337–L598]`
- [7  YÊU CẦU VỀ HỆ THỐNG KỸ THUẬT VÀ VỆ SINH MÔI TRƯỜNG](./tcvn_9411_2012.md#muc-7) `[L601–L707]`
- [8  YÊU CẦU VỀ PHÒNG CHÁY](./tcvn_9411_2012.md#muc-8) `[L710–L721]`
- [9  YÊU CẦU VỀ CÔNG TÁC HOÀN THIỆN VÀ CẢNH QUAN ĐÔ THỊ](./tcvn_9411_2012.md#muc-9) `[L724–L759]`

## 3. Bảng Tra Cứu Trọng Tâm (`3` bảng)

- [`bang_01`](./tables/csv/bang_01.csv): Bảng 1 - Kích thước vạt góc tính từ điểm giao nhau với các lộ giới
- [`bang_02`](./tables/csv/bang_02.csv): Bảng 2 - Độ vươn tối đa của ban công
- [`bang_03`](./tables/csv/bang_03.csv): Bảng 3 - Giới hạn tiện nghi vi khí hậu bên trong nhà ở
