# Bản Đồ Định Vị Gói Tri Thức OKF v2.5 Universal: 06/2021/TT-BXD

> [!NOTE]
> **Văn bản:** Thông tư số 06/2021/TT-BXD quy định về phân cấp công trình xây dựng và hướng dẫn áp dụng trong quản lý hoạt động đầu tư xây dựng
> **Cơ quan ban hành:** Bộ Xây dựng (Người ký: Thứ trưởng Lê Quang Hùng).
> **Hiệu lực:** 2021-08-15 (`status: superseded`).
> **Mỏ neo PDF Công báo Scan (`gazette_scan_pdf`):** [thong_tu_06_2021_tt_bxd.pdf](./sources/thong_tu_06_2021_tt_bxd.pdf) *(SHA-256: `5e64b48bcfa9660ac17df2019c6b9c95e01d49e181bbe650c9fbd9eed33ce817`)*. 

> [!WARNING]
> **CẢNH BÁO HIỆU LỰC (HẾT HIỆU LỰC / EXPIRED — RULE-3.1):** Văn bản này hiện có trạng thái `superseded`. Thay thế bởi: `['34/2026/TT-BXD']`.

---

## 1. Thành Phần Giao Diện Agent (OKF v2.5 Universal Compartments)

- [Toàn văn Quy phạm](./thong_tu_06_2021_tt_bxd.md) — Thân quy phạm nguyên văn có thẻ neo `#dieu-X`.
- [Metadata & Đồ thị Pháp lý](./metadata.yaml) — Thuộc tính hiệu lực, nguồn gốc 4 hạng `pdf_origin` và quan hệ.
- [Cây Điều Khoản AST & Ngữ Cảnh Lân Cận](./clauses.json) — `39` nodes kèm `breadcrumb`, `pdf_page` và `adjacency` 1-hop.
- [Bộ Kiểm Chuẩn Hỏi Đáp](./qa_benchmark.json) — `39` cặp đối soát.
- [Bảng Tra Cứu Số Liệu 2D](./tables/) — `6` bảng CSV/JSON chuẩn hóa ([tables_catalog.json](./tables/tables_catalog.json)).
- [Kho Biểu Mẫu Nguyên Tử](./templates/) — `3` biểu mẫu ASCII sạch ([templates_catalog.json](./templates/templates_catalog.json)).
- [Phụ Lục Kỹ Thuật Chuyên Đề](./annexes/) — `3` phụ lục quy phạm độc lập.
- [Danh Mục Sơ Đồ & Thẻ Thị Giác](./figures/figures_catalog.yaml) — Sơ đồ SVG/PNG 300 DPI & thẻ tham số.

## 2. Bản Đồ Tọa Độ Cấu Trúc (`[Lstart–Lend]`)

- [Điều 1. Phạm vi điều chỉnh và đối tượng áp dụng](./thong_tu_06_2021_tt_bxd.md#dieu-1) `[L30–L31]`
- [Điều 2. Nguyên tắc xác định cấp công trình](./thong_tu_06_2021_tt_bxd.md#dieu-2) `[L44–L45]`
- [Điều 3. Áp dụng cấp công trình trong quản lý các hoạt động đầu tư xây dựng](./thong_tu_06_2021_tt_bxd.md#dieu-3) `[L72–L73]`
- [Điều 4. Quy định về chuyển tiếp](./thong_tu_06_2021_tt_bxd.md#dieu-4) `[L127–L128]`
- [Điều 5. Hiệu lực thi hành](./thong_tu_06_2021_tt_bxd.md#dieu-5) `[L141–L142]`

## 3. Bảng Tra Cứu Trọng Tâm (`6` bảng)

- [`bang_02`](./tables/csv/bang_02.csv): Bảng 2. Phân cấp công trình xây dựng theo quy mô kết cấu
- [`bang_1_1`](./tables/csv/bang_1_1.csv): Bảng 1.1 Phân cấp công trình sử dụng cho mục đích dân dụng (công trình dân dụng)
- [`bang_1_2`](./tables/csv/bang_1_2.csv): Bảng 1.2 Phân cấp công trình sử dụng cho mục đích sản xuất công nghiệp (công trình công nghiệp)
- [`bang_1_3`](./tables/csv/bang_1_3.csv): Bảng 1.3 Phân cấp công trình cung cấp cơ sở, tiện ích hạ tầng kỹ thuật (công trình hạ tầng kỹ t
- [`bang_1_4`](./tables/csv/bang_1_4.csv): Bảng 1.4 Phân cấp công trình phục vụ giao thông vận tải (công trình giao thông)
- [`bang_1_5`](./tables/csv/bang_1_5.csv): Bảng 1.5 Phân cấp công trình phục vụ nông nghiệp và phát triển nông thôn (công trình nông nghiệ

## 4. Biểu Mẫu Hành Chính (`3` mẫu)

- [phu_luc_i](./templates/phu_luc_i.md): PHÂN CẤP CÔNG TRÌNH XÂY DỰNG THEO MỨC ĐỘ QUAN TRỌNG HOẶC QUY MÔ CÔNG SUẤT
- [phu_luc_ii](./templates/phu_luc_ii.md): PHÂN CẤP CÔNG TRÌNH XÂY DỰNG THEO QUY MÔ KẾT CẤU
- [phu_luc_iii](./templates/phu_luc_iii.md): VÍ DỤ XÁC ĐỊNH CẤP CÔNG TRÌNH

## 5. Đồ Thị Quan Hệ Pháp Lý 1-Hop

- **Thay thế / Bãi bỏ:** `03/2016/TT-BXD`, `07/2019/TT-BXD`
- **Căn cứ ban hành:** `luật_xây_dựng_ngày_18_tháng_6_năm_2014`, `luật_kiến_trúc_ngày_13_tháng_6_năm_2019`, `nghi_dinh_06_2021_nd_cp`, `nghi_dinh_15_2021_nd_cp`, `nghị_định_số_81_2017_nđ_cp_ngày_17_tháng_7_năm_201`
