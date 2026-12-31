# Bản Đồ Định Vị Gói Tri Thức OKF v2.5 Universal: TCVN 10304:2014

> [!NOTE]
> **Văn bản:** TCVN 10304:2014 Móng cọc - Tiêu chuẩn thiết kế
> **Cơ quan ban hành:** Bộ Khoa học và Công nghệ.
> **Hiệu lực:** 2014-12-29 (`status: active`).
> **Mỏ neo PDF Vector Kết xuất Song song (Dual-PDF) (`docx_vector_rendered`):** [tcvn_10304_2014.pdf](./sources/tcvn_10304_2014.pdf) *(SHA-256: `6aa781e27949748eb06ea62962c5bd4c7f3f8e8e73d35dda02c5457e5b21c31e`)*. 

---

## 1. Thành Phần Giao Diện Agent (OKF v2.5 Universal Compartments)

- [Toàn văn Quy phạm](./tcvn_10304_2014.md) — Thân quy phạm nguyên văn có thẻ neo `#dieu-X`.
- [Metadata & Đồ thị Pháp lý](./metadata.yaml) — Thuộc tính hiệu lực, nguồn gốc 4 hạng `pdf_origin` và quan hệ.
- [Cây Điều Khoản AST & Ngữ Cảnh Lân Cận](./clauses.json) — `296` nodes kèm `breadcrumb`, `pdf_page` và `adjacency` 1-hop.
- [Bộ Kiểm Chuẩn Hỏi Đáp](./qa_benchmark.json) — `296` cặp đối soát.
- [Bảng Tra Cứu Số Liệu 2D](./tables/) — `26` bảng CSV/JSON chuẩn hóa ([tables_catalog.json](./tables/tables_catalog.json)).
- [Phụ Lục Kỹ Thuật Chuyên Đề](./annexes/) — `7` phụ lục quy phạm độc lập.
- [Danh Mục Sơ Đồ & Thẻ Thị Giác](./figures/figures_catalog.yaml) — Sơ đồ SVG/PNG 300 DPI & thẻ tham số.

## 2. Bản Đồ Tọa Độ Cấu Trúc (`[Lstart–Lend]`)

- [1  PHẠM VI ÁP DỤNG](./tcvn_10304_2014.md#muc-1) `[L57–L62]` *(tr. 1)*
- [2  TÀI LIỆU VIỆN DẪN](./tcvn_10304_2014.md#muc-2) `[L65–L106]` *(tr. 1)*
- [3  THUẬT NGỮ VÀ ĐỊNH NGHĨA](./tcvn_10304_2014.md#muc-3) `[L109–L112]` *(tr. 1)*
- [3.1  Cọc (Pile):](./tcvn_10304_2014.md#muc-3-1) `[L115–L118]` *(tr. 1)*
- [3.2  Cọc treo (Friction pile):](./tcvn_10304_2014.md#muc-3-2) `[L121–L124]` *(tr. 2)*
- [3.3  Cọc chống (End bearing pile):](./tcvn_10304_2014.md#muc-3-3) `[L127–L130]` *(tr. 2)*
- [3.4  Cọc đơn (Single pile):](./tcvn_10304_2014.md#muc-3-4) `[L133–L136]` *(tr. 2)*
- [3.5  Nền cọc (Pile ground base):](./tcvn_10304_2014.md#muc-3-5) `[L139–L142]` *(tr. 2)*
- [3.6  Nhóm cọc (Pile group):](./tcvn_10304_2014.md#muc-3-6) `[L145–L148]` *(tr. 2)*
- [3.7  Bãi cọc (Large pile group):](./tcvn_10304_2014.md#muc-3-7) `[L151–L154]` *(tr. 2)*
- [3.8  Móng cọc (Pile foundation):](./tcvn_10304_2014.md#muc-3-8) `[L157–L160]` *(tr. 2)*
- [3.9  Móng cọc - bè hỗn hợp (Piled raft foundation):](./tcvn_10304_2014.md#muc-3-9) `[L163–L166]` *(tr. 2)*
- [3.10  Đài cọc (Pile cap):](./tcvn_10304_2014.md#muc-3-10) `[L169–L172]` *(tr. 2)*
- [3.11  Sức chịu tải của cọc (Bearing resistance of a single pile):](./tcvn_10304_2014.md#muc-3-11) `[L175–L178]` *(tr. 2)*
- [3.12  Lực ma sát âm (Negative skin friction):](./tcvn_10304_2014.md#muc-3-12) `[L181–L184]` *(tr. 2)*
- [3.13  Tải trọng tác dụng lên cọc (Load acting on a pile):](./tcvn_10304_2014.md#muc-3-13) `[L187–L190]` *(tr. 2)*
- *(… và 232 điều/mục khác trong `clauses.json`)*

## 3. Bảng Tra Cứu Trọng Tâm (`26` bảng)

- [`bang_01`](./tables/csv/bang_01.csv): Bảng 1 - Hệ số giảm cường độ $K_{s}$ trong nền đá,
- [`bang_02`](./tables/csv/bang_02.csv): Bảng 2 - Cường độ sức kháng của đất dưới mũi cọc đóng hoặc ép $q_{b}$
- [`bang_03`](./tables/csv/bang_03.csv): Bảng 3 - Cường độ sức kháng trên thân cọc đóng hoặc ép $f_{i}$
- [`bang_04`](./tables/csv/bang_04.csv): Bảng 4 - Các hệ số điều kiện làm việc của đất $_{cq}$ và $_{cf}$ cho cọc đóng hoặc ép
- [`bang_05`](./tables/csv/bang_05.csv): Bảng 5 - Hệ số điều kiện làm việc của cọc trong đất $_{cf}$
- [`bang_06`](./tables/csv/bang_06.csv): Bảng 6 - Các hệ số 1, 2 , 3 và 4 trong công thức (13) & (14)
- [`bang_07`](./tables/csv/bang_07.csv): Bảng 7 - Cường độ sức kháng $q_{b}$, của đất dính dưới mũi cọc nhồi
- [`bang_08`](./tables/csv/bang_08.csv): Bảng 8 - Hệ số điều kiện làm việc $_{c}$ của đất nền đối với cọc xoắn vít
- [`bang_09`](./tables/csv/bang_09.csv): Bảng 9 - Các hệ số không thứ nguyên $_{1}$, $_{2}$ trong công thức (17)
- [`bang_10`](./tables/csv/bang_10.csv): Bảng 10 - Hệ số h của vật liệu làm cọc
- *(Xem đầy đủ `26` bảng tại [tables_catalog.json](./tables/tables_catalog.json))*

## 5. Đồ Thị Quan Hệ Pháp Lý 1-Hop

- **Thay thế / Bãi bỏ:** `TCXD 205:1998`
