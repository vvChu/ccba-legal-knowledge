# Bản Đồ Định Vị Gói Tri Thức OKF v2.5 Universal: TCVN 6379:2024

> [!NOTE]
> **Văn bản:** Thiết bị chữa cháy — Trụ nước chữa cháy
> **Cơ quan ban hành:** Bộ Khoa học và Công nghệ (Người ký: Bộ Khoa học và Công nghệ).
> **Hiệu lực:** 2024-12-16 (`status: active`).
> **Mỏ neo PDF Vector Kết xuất Song song (Dual-PDF) (`docx_vector_rendered`):** [tcvn_6379_2024.pdf](./sources/tcvn_6379_2024.pdf) *(SHA-256: `c087cd9b8ece3446466cd9451d3abaf1e46f789bbdaf13d6dbe006002401c70b`)*. 

---

## 1. Thành Phần Giao Diện Agent (OKF v2.5 Universal Compartments)

- [Toàn văn Quy phạm](./tcvn_6379_2024.md) — Thân quy phạm nguyên văn có thẻ neo `#dieu-X`.
- [Metadata & Đồ thị Pháp lý](./metadata.yaml) — Thuộc tính hiệu lực, nguồn gốc 4 hạng `pdf_origin` và quan hệ.
- [Cây Điều Khoản AST & Ngữ Cảnh Lân Cận](./clauses.json) — `50` nodes kèm `breadcrumb`, `pdf_page` và `adjacency` 1-hop.
- [Bộ Kiểm Chuẩn Hỏi Đáp](./qa_benchmark.json) — `50` cặp đối soát.
- [Bảng Tra Cứu Số Liệu 2D](./tables/) — `2` bảng CSV/JSON chuẩn hóa ([tables_catalog.json](./tables/tables_catalog.json)).
- [Phụ Lục Kỹ Thuật Chuyên Đề](./annexes/) — `4` phụ lục quy phạm độc lập.
- [Danh Mục Sơ Đồ & Thẻ Thị Giác](./figures/figures_catalog.yaml) — Sơ đồ SVG/PNG 300 DPI & thẻ tham số.

## 2. Bản Đồ Tọa Độ Cấu Trúc (`[Lstart–Lend]`)

- [1  PHẠM VI ÁP DỤNG](./tcvn_6379_2024.md#muc-1) `[L58–L61]` *(tr. 1)*
- [2  TÀI LIỆU VIỆN DẪN](./tcvn_6379_2024.md#muc-2) `[L64–L81]` *(tr. 1)*
- [3  THUẬT NGỮ VÀ ĐỊNH NGHĨA](./tcvn_6379_2024.md#muc-3) `[L84–L87]` *(tr. 2)*
- [3.1  Trụ nước chữa cháy (fire hydrant)](./tcvn_6379_2024.md#muc-3-1) `[L90–L93]` *(tr. 2)*
- [3.1.1  Trụ nổi (hydrant, pillar)](./tcvn_6379_2024.md#muc-3-1-1) `[L96–L99]` *(tr. 2)*
- [3.1.2  Trụ ngầm (hydrant, ground)](./tcvn_6379_2024.md#muc-3-1-2) `[L102–L105]` *(tr. 2)*
- [3.2  Cột lấy nước chữa cháy (hydrant stand pipe)](./tcvn_6379_2024.md#muc-3-2) `[L108–L111]` *(tr. 2)*
- [3.3  Lượng nước đọng lại trong trụ nước (amount of water remaining in the fire hydrant)](./tcvn_6379_2024.md#muc-3-3) `[L114–L117]` *(tr. 2)*
- [4  THÔNG SỐ VÀ KÍCH THƯỚC CƠ BẢN](./tcvn_6379_2024.md#muc-4) `[L120–L141]` *(tr. 2)*
- [5  YÊU CẦU KỸ THUẬT](./tcvn_6379_2024.md#muc-5) `[L144–L145]` *(tr. 2)*
- [5.1  Trụ nước được chế tạo phù hợp với tiêu chuẩn này.](./tcvn_6379_2024.md#muc-5-1) `[L148–L149]` *(tr. 2)*
- [5.2  Trụ nước phải chịu được áp suất thử bền bằng 1,5 lần áp suất làm việc. Khi thử theo 6.10, trụ nước k…](./tcvn_6379_2024.md#muc-5-2) `[L152–L153]` *(tr. 2)*
- [5.3  Sau khi lắp ráp trụ nước phải đảm bảo áp suất thử kín bằng áp suất làm việc. Khi áp suất thử bằng áp…](./tcvn_6379_2024.md#muc-5-3) `[L156–L157]` *(tr. 2)*
- [5.4  Trụ nước phải có bộ phận xả nước đọng tự động khi đóng kín van chính. Lượng nước đọng lại trong trụ…](./tcvn_6379_2024.md#muc-5-4) `[L160–L161]` *(tr. 2)*
- [5.5  Lỗ xả nước đọng của trụ nước phải tự động đóng kín khi van chính mở.](./tcvn_6379_2024.md#muc-5-5) `[L164–L165]` *(tr. 2)*
- [5.6  Khớp nối của họng chờ trụ nước và khớp nối cột lấy nước phải kín khít khi thử theo 6.11.](./tcvn_6379_2024.md#muc-5-6) `[L168–L169]` *(tr. 2)*
- *(… và 30 điều/mục khác trong `clauses.json`)*

## 3. Bảng Tra Cứu Trọng Tâm (`2` bảng)

- [`bang_01`](./tables/csv/bang_01.csv): Bảng 1 - Thông số và kích thước cơ bản của trụ nước chữa cháy
- [`bang_02`](./tables/csv/bang_02.csv): Bảng 2 - Cơ tính cơ bản của hợp kim đồng
