# Bản Đồ Định Vị Gói Tri Thức OKF v2.5 Universal: QCVN 26:2025/BNNMT

> [!NOTE]
> **Văn bản:** QCVN 26:2025/BNNMT — Quy chuẩn kỹ thuật quốc gia về Tiếng ồn
> **Cơ quan ban hành:** Bộ Nông nghiệp và Môi trường (Người ký: Lê Công Thành).
> **Hiệu lực:** 2025-11-14 (`status: active`).
> **Mỏ neo PDF Công báo Scan (`gazette_scan_pdf`):** [qcvn_26_2025_bnnmt.pdf](./sources/qcvn_26_2025_bnnmt.pdf) *(SHA-256: `834b612ff96c3e6752052f508671881e25f101cf36b581db19d3452dcefc253f`)*. 

---

## 1. Thành Phần Giao Diện Agent (OKF v2.5 Universal Compartments)

- [Toàn văn Quy phạm](./qcvn_26_2025_bnnmt.md) — Thân quy phạm nguyên văn có thẻ neo `#dieu-X`.
- [Metadata & Đồ thị Pháp lý](./metadata.yaml) — Thuộc tính hiệu lực, nguồn gốc 4 hạng `pdf_origin` và quan hệ.
- [Cây Điều Khoản AST & Ngữ Cảnh Lân Cận](./clauses.json) — `123` nodes kèm `breadcrumb`, `pdf_page` và `adjacency` 1-hop.
- [Bộ Kiểm Chuẩn Hỏi Đáp](./qa_benchmark.json) — `123` cặp đối soát.
- [Bảng Tra Cứu Số Liệu 2D](./tables/) — `6` bảng CSV/JSON chuẩn hóa ([tables_catalog.json](./tables/tables_catalog.json)).
- [Phụ Lục Kỹ Thuật Chuyên Đề](./annexes/) — `1` phụ lục quy phạm độc lập.
- [Danh Mục Sơ Đồ & Thẻ Thị Giác](./figures/figures_catalog.yaml) — Sơ đồ SVG/PNG 300 DPI & thẻ tham số.

## 2. Bản Đồ Tọa Độ Cấu Trúc (`[Lstart–Lend]`)

- [1  QUY ĐỊNH CHUNG](./qcvn_26_2025_bnnmt.md#muc-p01-1) `[L56–L57]`
- [1.1  Phạm vi điều chỉnh](./qcvn_26_2025_bnnmt.md#muc-p01-1-1) `[L60–L67]`
- [1.2  Đối tượng áp dụng](./qcvn_26_2025_bnnmt.md#muc-p01-1-2) `[L70–L73]`
- [1.3  Giải thích thuật ngữ](./qcvn_26_2025_bnnmt.md#muc-p01-1-3) `[L76–L77]`
- [1.3.1  Tiếng ồn trong quy chuẩn này được hiểu là các âm thanh lớn phát ra từ việc sử dụng các thiết bị, m…](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-1) `[L80–L81]`
- [1.3.2  Khu vực bị ảnh hưởng là khu vực thực hiện việc đo đạc, quan trắc và kiểm soát tiếng ồn.](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-2) `[L84–L85]`
- [1.3.3  Cơ sở sản xuất, kinh doanh, dịch vụ và hoạt động dân sinh có khả năng gây tiếng ồn quy định trong…](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-3) `[L88–L89]`
- [1.3.3.1  Các cơ sở sản xuất, kinh doanh, dịch vụ và hoạt động dân sinh có sử dụng thiết bị, máy móc, công…](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-3-1) `[L92–L93]`
- [1.3.3.2  Các cơ sở sản xuất, kinh doanh, dịch vụ và hoạt động dân sinh khác không sử dụng thiết bị, máy m…](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-3-2) `[L96–L97]`
- [1.3.4  Mức ồn nền là mức ồn đo được tại vị trí đo của khu vực bị ảnh hưởng khi không có tiếng ồn phát sin…](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-4) `[L100–L101]`
- [1.3.5  Phân loại tiếng ồn](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-5) `[L104–L115]`
- [1.3.6  Khoảng thời gian đo là khoảng thời gian mà phép đo được thực hiện liên tục và được sử dụng làm kho…](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-6) `[L118–L119]`
- [1.3.7  Mức áp suất âm theo trọng số tần số (LA) là mười lần logarit cơ số 10 của tỷ số giữa bình phương m…](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-7) `[L122–L130]`
- [1.3.8  Mức áp suất âm liên tục tương đương ($L_{eq,T}$) là mười lần logarit cơ số 10 của tỷ số giữa trung…](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-8) `[L133–L147]`
- [1.3.9  Mức áp suất âm vượt 90 phần trăm ($L_{90}$) là mức áp suất âm mà tại đó giá trị quan trắc vượt quá…](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-9) `[L150–L151]`
- [1.3.10  Mức tiếp xúc âm ($L_{E}$) được tính là mười lần logarit cơ số 10 của tỷ số giữa âm tiếp xúc (E) v…](./qcvn_26_2025_bnnmt.md#muc-p01-1-3-10) `[L154–L165]`
- *(… và 53 điều/mục khác trong `clauses.json`)*

## 3. Bảng Tra Cứu Trọng Tâm (`6` bảng)

- [`bang_01`](./tables/csv/bang_01.csv): Bảng 1 - Giá trị tối đa cho phép của các thông số trong trầm tích
- [`bang_02`](./tables/csv/bang_02.csv): Bảng 2 - Phương pháp lấy mẫu và xác định giá trị các thông số chất lượng trầm tích
- [`bang_03`](./tables/csv/bang_03.csv): Bảng 3 - Giá trị tối đa cho phép đối với mức rung phát sinh từ các nguồn khác
- [`bang_04`](./tables/csv/bang_04.csv): Bảng 4 - Giá trị điều chỉnh ngưỡng quy định theo thời gian phát ra độ rung vào ban ngày từ các…
- [`bang_05`](./tables/csv/bang_05.csv): Bảng 5 - Giá trị tối đa cho phép đối với mức rung phát sinh từ phương tiện giao thông
- [`bang_06`](./tables/csv/bang_06.csv): Bảng 6 - Giá trị hiệu chỉnh kết quả đo theo mức rung nền

## 5. Đồ Thị Quan Hệ Pháp Lý 1-Hop

- **Thay thế / Bãi bỏ:** `QCVN 26:2010/BTNMT`
