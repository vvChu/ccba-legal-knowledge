# Bản Đồ Định Vị Gói Tri Thức OKF v2.5 Universal: QCVN 01:2020/BCT

> [!NOTE]
> **Văn bản:** QCVN 01:2020/BCT — Quy chuẩn kỹ thuật quốc gia về Yêu cầu thiết kế cửa hàng xăng dầu
> **Cơ quan ban hành:** Bộ Công Thương (Người ký: Đỗ Thắng Hải).
> **Hiệu lực:** 2021-01-01 (`status: active`).
> **Mỏ neo PDF Công báo Scan (`gazette_scan_pdf`):** [qcvn_01_2020_bct.pdf](./sources/qcvn_01_2020_bct.pdf) *(SHA-256: `ad62a4417b9a598dd82c2e55cff72080babeeb24ac05d3f778bafc847f22ec20`)*. 

---

## 1. Thành Phần Giao Diện Agent (OKF v2.5 Universal Compartments)

- [Toàn văn Quy phạm](./qcvn_01_2020_bct.md) — Thân quy phạm nguyên văn có thẻ neo `#dieu-X`.
- [Metadata & Đồ thị Pháp lý](./metadata.yaml) — Thuộc tính hiệu lực, nguồn gốc 4 hạng `pdf_origin` và quan hệ.
- [Cây Điều Khoản AST & Ngữ Cảnh Lân Cận](./clauses.json) — `20` nodes kèm `breadcrumb`, `pdf_page` và `adjacency` 1-hop.
- [Bộ Kiểm Chuẩn Hỏi Đáp](./qa_benchmark.json) — `20` cặp đối soát.
- [Bảng Tra Cứu Số Liệu 2D](./tables/) — `6` bảng CSV/JSON chuẩn hóa ([tables_catalog.json](./tables/tables_catalog.json)).
- [Phụ Lục Kỹ Thuật Chuyên Đề](./annexes/) — `2` phụ lục quy phạm độc lập.
- [Danh Mục Sơ Đồ & Thẻ Thị Giác](./figures/figures_catalog.yaml) — Sơ đồ SVG/PNG 300 DPI & thẻ tham số.

## 2. Bản Đồ Tọa Độ Cấu Trúc (`[Lstart–Lend]`)

- [2  CÁC THƯƠNG NHÂN CÓ HOẠT ĐỘNG KINH DOANH XĂNG DẦU](./qcvn_01_2020_bct.md#muc-2) `[L68–L69]`
- [3  CÁC TỔ CHỨC, CÁ NHÂN KHÁC CÓ LIÊN QUAN](./qcvn_01_2020_bct.md#muc-3) `[L72–L85]`
- [4  CÁC HẠNG MỤC XÂY DỰNG KHÁC](./qcvn_01_2020_bct.md#muc-4) `[L94–L97]`
- [5  ĐẢO BƠM](./qcvn_01_2020_bct.md#muc-5) `[L100–L103]`
- [6  ĐƯỜNG ỐNG CÔNG NGHỆ](./qcvn_01_2020_bct.md#muc-6) `[L106–L111]`
- [7  VAN THỞ](./qcvn_01_2020_bct.md#muc-7) `[L114–L117]`
- [8  NHẬP KÍN](./qcvn_01_2020_bct.md#muc-8) `[L120–L123]`
- [9  NƯỚC THẢI CỦA CỬA HÀNG XĂNG DẦU BAO GỒM:](./qcvn_01_2020_bct.md#muc-9) `[L126–L131]`
- [10  HỆ THỐNG THU HỒI HƠI XĂNG DẦU](./qcvn_01_2020_bct.md#muc-10) `[L134–L173]`
- [Bảng 1 - Phân cấp cửa hàng xăng dầu](./qcvn_01_2020_bct.md#bang-bang-01) `[L176–L195]`
- [Bảng 2 - Khoảng cách tối thiểu giữa các hạng mục xây dựng trong cửa hàng](./qcvn_01_2020_bct.md#bang-bang-02) `[L206–L230]`
- [Bảng 3 - Phân cấp vùng nguy hiểm cháy nổ](./qcvn_01_2020_bct.md#bang-bang-03) `[L247–L315]`
- [Bảng 4 - Khoảng cách an toàn từ bể chứa và cột bơm đến công trình bên ngoài cửa hàng](./qcvn_01_2020_bct.md#bang-bang-04) `[L318–L350]`
- [Bảng 5 - Khoảng cách an toàn đối với cửa hàng xăng dầu trên mặt nước đến các hạng mục xây dựng](./qcvn_01_2020_bct.md#bang-bang-05) `[L353–L368]`
- [Bảng 6 - Số lượng phương tiện, dụng cụ chữa cháy ban đầu](./qcvn_01_2020_bct.md#bang-bang-06) `[L493–L511]`

## 3. Bảng Tra Cứu Trọng Tâm (`6` bảng)

- [`bang_01`](./tables/csv/bang_01.csv): Bảng 1 - Phân cấp cửa hàng xăng dầu
- [`bang_02`](./tables/csv/bang_02.csv): Bảng 2 - Khoảng cách tối thiểu giữa các hạng mục xây dựng trong cửa hàng
- [`bang_03`](./tables/csv/bang_03.csv): Bảng 3 - Phân cấp vùng nguy hiểm cháy nổ
- [`bang_04`](./tables/csv/bang_04.csv): Bảng 4 - Khoảng cách an toàn từ bể chứa và cột bơm đến công trình bên ngoài cửa hàng
- [`bang_05`](./tables/csv/bang_05.csv): Bảng 5 - Khoảng cách an toàn đối với cửa hàng xăng dầu trên mặt nước đến các hạng mục xây dựng
- [`bang_06`](./tables/csv/bang_06.csv): Bảng 6 - Số lượng phương tiện, dụng cụ chữa cháy ban đầu

## 5. Đồ Thị Quan Hệ Pháp Lý 1-Hop

- **Thay thế / Bãi bỏ:** `QCVN 01:2013/BCT`, `QCVN 10:2015/BCT`
