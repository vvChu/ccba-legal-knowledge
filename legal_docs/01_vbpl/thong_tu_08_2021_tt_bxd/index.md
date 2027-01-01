# Bản Đồ Định Vị Gói Tri Thức OKF v2.5 Universal: 08/2021/TT-BXD

> [!NOTE]
> **Văn bản:** Thông tư số 08/2021/TT-BXD hướng dẫn phương pháp xác định chi phí lập và tổ chức thực hiện quy chế quản lý kiến trúc
> **Cơ quan ban hành:** Bộ Xây dựng (Người ký: Bùi Hồng Minh).
> **Hiệu lực:** 2021-09-17 (`status: active`).
> **Mỏ neo PDF Công báo Scan (`gazette_scan_pdf`):** [thong_tu_08_2021_tt_bxd.pdf](./sources/thong_tu_08_2021_tt_bxd.pdf) *(SHA-256: `63723fea05200b2670d4ebac2abc3f27c5f02aa3a16b26d2d64e07061e85537b`)*. 

---

## 1. Thành Phần Giao Diện Agent (OKF v2.5 Universal Compartments)

- [Toàn văn Quy phạm](./thong_tu_08_2021_tt_bxd.md) — Thân quy phạm nguyên văn có thẻ neo `#dieu-X`.
- [Metadata & Đồ thị Pháp lý](./metadata.yaml) — Thuộc tính hiệu lực, nguồn gốc 4 hạng `pdf_origin` và quan hệ.
- [Cây Điều Khoản AST & Ngữ Cảnh Lân Cận](./clauses.json) — `25` nodes kèm `breadcrumb`, `pdf_page` và `adjacency` 1-hop.
- [Bộ Kiểm Chuẩn Hỏi Đáp](./qa_benchmark.json) — `25` cặp đối soát.
- [Bảng Tra Cứu Số Liệu 2D](./tables/) — `4` bảng CSV/JSON chuẩn hóa ([tables_catalog.json](./tables/tables_catalog.json)).
- [Phụ Lục Kỹ Thuật Chuyên Đề](./annexes/) — `2` phụ lục quy phạm độc lập.
- [Danh Mục Sơ Đồ & Thẻ Thị Giác](./figures/figures_catalog.yaml) — Sơ đồ SVG/PNG 300 DPI & thẻ tham số.

## 2. Bản Đồ Tọa Độ Cấu Trúc (`[Lstart–Lend]`)

- [Điều 1. Phạm vi điều chỉnh và đối tượng áp dụng](./thong_tu_08_2021_tt_bxd.md#dieu-1) `[L27–L28]`
- [Điều 2. Phương pháp xác định chi phí lập và tổ chức thực hiện quy chế quản lý kiến trúc](./thong_tu_08_2021_tt_bxd.md#dieu-2) `[L37–L38]`
- [Điều 3. Xác định chi phí lập, thẩm định và tổ chức thực hiện quy chế quản lý kiến trúc](./thong_tu_08_2021_tt_bxd.md#dieu-3) `[L89–L90]`
- [Điều 4. Quy định chuyển tiếp](./thong_tu_08_2021_tt_bxd.md#dieu-4) `[L117–L118]`
- [Điều 5. Hiệu lực thi hành](./thong_tu_08_2021_tt_bxd.md#dieu-5) `[L127–L132]`

## 3. Bảng Tra Cứu Trọng Tâm (`4` bảng)

- [`bang_01`](./tables/csv/bang_01.csv): Bảng 1 : Định mức chi phí lập quy chế quản lý kiến trúc đô thị
- [`bang_02`](./tables/csv/bang_02.csv): Bảng 2: Định mức chi phí lập quy chế quản lý kiến trúc điểm dân cư nông thôn
- [`bang_03`](./tables/csv/bang_03.csv): Bảng 3: Định mức chi phí lập danh mục công trình kiến trúc có giá trị
- [`bang_04`](./tables/csv/bang_04.csv): Bảng 04 (PHỤ LỤC II)

## 5. Đồ Thị Quan Hệ Pháp Lý 1-Hop

- **Căn cứ ban hành:** `luat_kien_truc_2019_40_2019_qh14`, `nghi_dinh_85_2020_nd_cp`
