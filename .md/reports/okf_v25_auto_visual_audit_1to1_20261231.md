# Báo Cáo Kiểm Toán Thị Giác & Ngữ Nghĩa 1-1 Tự Động (OKF v2.5 — 10 Bundle Mẫu Phân Tầng)

- **Thời điểm xuất**: `2026-12-31T07:29:00.091470+00:00`
- **Chế độ an toàn**: `Read-Only` tuyệt đối trên `legal_docs/` (`0` tệp nguồn bị sửa tự động).
- **Tầng 1 (Deterministic 1:1 Page-Slice Scan)**: Đã quét **`4523` / `4523` mục (`100%`)** `[đo thực tế]`, phát hiện `2` tín hiệu chuyển lên Tầng 2.
- **Cổng Hiệu Chuẩn Độc Lập (`Outside Check` — 25 Thẻ Mù)**: **`PASSED`** — Recall lỗi cấy = **`90.0%`** (`18/20`, ngưỡng `>= 90%`), Specificity mẫu sạch = **`80.0%`** (`4/5`, ngưỡng `>= 80%`) `[đo thực tế]`.
- **Tầng 2 (Multimodal Side-by-Side Visual Judge `@165 DPI`)**: Đã đối chiếu trực quan **`192` cặp thẻ PDF ↔ OKF HTML**, kết quả: **`91` mục Đạt (`✅`)** | **`101` mục Gắn cờ (`🚩`)** `[đo thực tế]`.

## 1. Thống Kê Theo Từng Bundle Mẫu Phân Tầng

| Bundle Mẫu | Tầng 1 Quét (`100%`) | Tín Hiệu Tầng 1 | Tầng 2 Chấm Thị Giác | Đạt (`✅`) | Gắn Cờ (`🚩`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `14_vbhn_bgddt` | `148` | `0` | `13` | `3` | **`10`** |
| `luat_57_2024_qh15` | `95` | `0` | `10` | `7` | **`3`** |
| `nghi_dinh_217_2026_nd_cp` | `525` | `0` | `13` | `10` | **`3`** |
| `qcvn_06_2022_bxd` | `798` | `0` | `23` | `9` | **`14`** |
| `qcvn_07_2023_bxd` | `1032` | `0` | `12` | `7` | **`5`** |
| `qcvn_12_2014_bxd` | `433` | `0` | `22` | `12` | **`10`** |
| `tcvn_2737_2023` | `326` | `2` | `24` | `7` | **`17`** |
| `tcvn_5575_2024` | `922` | `0` | `32` | `12` | **`20`** |
| `thong_tu_03_2024_tt_bkhdt` | `72` | `0` | `16` | `10` | **`6`** |
| `thong_tu_36_2026_tt_bxd` | `172` | `0` | `27` | `14` | **`13`** |

## 1.5. Tổng Hợp 7 Hình Mẫu Lỗi Hệ Thống (Systemic Defect Clusters) & Đối Chiếu 15 Mục Lịch Sử `tcvn_5575_2024`

> [!IMPORTANT]
> Toàn bộ `15/15` Cổng CI Regex tự động của Spoke hiện đang báo `0 Errors | 0 Warnings`. Việc đối chiếu thị giác đa phương thức 1-1 (`@165 DPI` PDF ↔ Playwright Render) đã bóc trần **7 nhóm lỗi ngữ nghĩa/thị giác sâu** mà bộ kiểm định văn bản thuần túy không nhìn thấy:

1. **Nhóm A — Rớt/Biến dạng Ký hiệu Đơn vị, Công thức Toán & Toán tử trong Bảng/Phụ lục (`katex_math` / `dropped_text` — Mức độ: Rất cao):**
   - `qcvn_12_2014_bxd :: bang_g_1` (tr.64): Rớt ký tự Hy Lạp `μ` làm `chiều dày 50 μm` biến thành `chiều dày 50 m` (sai số 1.000.000 lần); `phu_luc_b` (tr.46): `60°` biến thành `600`.
   - `tcvn_2737_2023 :: phu_luc_e` (tr.25): Công thức `(E.1)` trên PDF là `G_f = 0,85 + h / 2840` nhưng Markdown ghi `G_f = 0,8 + h / 1200`; `muc-10-2-2` (tr.16): `W_k` thành `W_K`.
   - `tcvn_5575_2024`: `bang_24` rò HTML thô `1<sub>uf,1</sub>` thay cho `\bar{\lambda}_{uf,1}`; `bang_32` sai `p_1 + p_2` $\to$ `p_2 + p_2` và biến `∞` $\to$ `=`; `bang_d_6` đảo dấu trừ thành cộng (`4(3 - η)` $\to$ `4(3 + η)`); `bang_23` sai ký hiệu chân bảng (`c\varphi_y` $\to$ `Ccr`, `\tau` $\to$ `\chi`); `bang_22` rò thẻ `<br>` thô.
   - `thong_tu_36_2026_tt_bxd :: bang_27` (Bảng 3.8, tr.53): Cột `CÁCH TÍNH` rớt sạch 3 công thức tổng $\sum_{i=1}^n Q_i \times D_i^{vl/nc/m}$; `phu_luc_i, ii, v`: các dòng `Trong đó:` bị rơi ký hiệu biến trước dấu `:` xuống thành dòng mồ côi.
   - `14_vbhn_bgddt :: bang_01` (tr.38): PDF gốc ghi `1,50m²/trẻ em` (Khu sinh hoạt chung) và `Nhóm phòng nuôi dưỡng...` (dòng 1.1), bản bóc tách ghi `1,0m2/trẻ em` và lặp tên mục 1.

2. **Nhóm B — Trượt Cột Bảng Gộp Ô (`gridSpan`), Đẩy Dòng Dữ Liệu Lên `<thead>` & Cột Mồ Côi (`table_grid` — Mức độ: Cao):**
   - Bảng không có tiêu đề cột hoặc bảng chữ ký không viền bị đẩy dòng dữ liệu đầu lên `<thead>`: `luat_57_2024_qh15 :: bang_01` (`0×2`), `thong_tu_03_2024_tt_bkhdt :: bang_10`, `thong_tu_36_2026_tt_bxd :: bang_01` & `bang_03` (khối chữ ký `NGƯỜI LẬP | NGƯỜI CHỦ TRÌ` bị biến thành bảng `0×2`).
   - Trượt/nhân cột trên bảng kỹ thuật phức tạp: `tcvn_5575_2024 :: bang_f_1` (dư cột mồ côi `col_9`, cụt `2,25 + 0,07+`), `bang_d_2` (nhân đôi cột `0,1 ≤ m ≤ 5` thành 8 cột thay vì 7), `bang_07` (đẩy tiêu đề phụ `α, β` xuống hàng `a`); `tcvn_2737_2023 :: bang_f_1, bang_f_6, bang_f_9, bang_g_4` (mất ô gộp ngang làm trượt các cột `A..D`, `I..N`, `c_{e3}..c_{e4}`); `qcvn_06_2022_bxd :: bang_11` (dòng tiêu đề nhóm `3. Phòng câu lạc bộ...` bị tống xuống chú thích chân bảng làm dòng con gộp nhầm vào mục 2) & `Bảng E.4a` (mất ô `6,1` làm trượt 19 cột giá trị).

3. **Nhóm C — Thẻ Hình Độc Lập (`figures/cards/`) & Bảng Biểu Rớt Chú Dẫn / Lặp Đôi Chú Thích (`dropped_text` / `figure_sketch`):**
   - Thẻ hình độc lập chỉ trích ảnh + tiêu đề, bỏ sót khối `CHÚ DẪN` / `CHÚ THÍCH` / `GHI CHÚ` ngay dưới hình: `qcvn_07_2023_bxd :: FIG_2`, `qcvn_12_2014_bxd :: FIG_H_1, FIG_DD_1, FIG_E_1`, `tcvn_2737_2023 :: FIG_C_1A, FIG_C_1B`.
   - Mất sơ đồ con trong hình ghép / ô bảng: `tcvn_2737_2023 :: FIG_F_1` (chỉ giữ 1/3 sơ đồ mặt đứng) và `bang_f_15` (mất 3/4 sơ đồ độ mảnh hiệu dụng).
   - Thiếu hoặc lặp đôi chú thích chân bảng: `14_vbhn_bgddt :: bang_01..04` (thiếu chú thích VBHN `[55]..[68]`), `thong_tu_03_2024_tt_bkhdt :: bang_01_3, bang_01_4` (chỉ còn `• Ghi chú:` rỗng, mất `(1)–(12)` và ô `Mẫu số 06`), `tcvn_5575_2024 :: bang_h_1` (thiếu `CHÚ THÍCH`), `qcvn_12_2014_bxd :: bang_i_1, bang_m_1` (nhân đôi 2 lần khối footnotes `(a), (b), (c)`).

4. **Nhóm D — Ranh Giới Tách Biểu Mẫu Nguyên Tử & Cắt Phụ Lục (`clause_slice` trên Markdown):**
   - Gộp dính 2 biểu mẫu liền kề vào 1 file: `nghi_dinh_217_2026_nd_cp :: mau_01` bị dính trọn `Mẫu số 02` (tr.79–82); `thong_tu_36_2026_tt_bxd :: mau_03` bị dính trọn `Mẫu số 04` + rò `*****`; `thong_tu_03_2024_tt_bkhdt :: mau_06` bị dính `PHẦN 2. YÊU CẦU THỰC HIỆN DỰ ÁN`, `dieu-1` bị cụt 3 khoản sau chữ `gồm:`.
   - Phụ lục dài bị cắt thiếu phần đuôi trong Markdown: `qcvn_06_2022_bxd :: phu_luc_a` (dừng ở `A.2.10`), `phu_luc_e` (mất `Bảng E.1`), `tcvn_2737_2023 :: phu_luc_f` (dừng ở `F.4.2.3`), `tcvn_5575_2024 :: phu_luc_b` (dừng giữa `Bảng B.9`) & `phu_luc_d` (vỡ GFM `Bảng D.4`, thiếu `D.5–D.8`).

5. **Nhóm E — Độ Giãn `pdf_page_end` Quá Rộng trên Phụ Lục & Mục Lục Cuối Sách (`clause_slice` trên Bộ Định Vị PDF):**
   - Trên tài liệu nhiều phụ lục (`14_vbhn_bgddt`, `thong_tu_36_2026_tt_bxd`, `qcvn_06_2022_bxd`), `pdf_page_end` của `annexes` kéo tràn sang các phụ lục kế tiếp; trên `thong_tu_36 :: mau_01..03`, trang `82` là danh mục **3 biểu mẫu** (nằm dưới ngưỡng lọc `>= 4 Mẫu số` hiện tại); trên `tcvn_2737_2023 :: phu_luc_a, b, c`, trang Mục lục cuối sách (`tr.57/57`) hút nhầm neo trang.

6. **Nhóm F — Lệch Phiên Bản Nguồn PDF Đối Chiếu trên Văn Bản Hợp Nhất (`source_defect` — `6` mục ở `qcvn_06_2022_bxd`):**
   - Nội dung OKF v2.5 của `qcvn_06_2022_bxd` đã hợp nhất **Sửa đổi 1:2023 (`09/2023/TT-BXD`)** (`A.1.3.12` bãi bỏ, `A.2.11, A.2.12, A.2.14, A.2.25.5, A.3.1.13` sửa đổi), nhưng tệp `sources/qcvn_06_2022_bxd.pdf` ở khung trái vẫn là bản gốc năm 2022 chưa kèm PDF `09/2023/TT-BXD`.

7. **Đối Chiếu Hậu Vá trên `15` Mục Bạn Đã Chấm Tay tại `tcvn_5575_2024` ([punchlist_tcvn_5575_2024.json](../../.md/reports/punchlist_tcvn_5575_2024.json)):**
   - **Đã khắc phục hoàn toàn & AI xác nhận `✅ Đạt` (`5` mục):** `bang_01` (đủ `CHÚ THÍCH 1–5` đúng thứ tự), `bang_08` (khớp lưới + công thức `11–16`), `bang_09` (đủ 7 hàng + `\bar{\lambda}_{uw}`), `bang_10` (đủ 4 hàng + ký hiệu), `bang_g_7` (đủ 11×6 + sơ đồ).
   - **Đã hết lỗi cũ nhưng AI phát hiện sâu thêm lỗi tầng 2 còn sót (`10` mục):** `bang_23` (hết lặp dòng 1, nhưng chân bảng còn sai `c\varphi_y \to Ccr`, `\tau \to \chi`), `bang_32` (đã có `CHÚ THÍCH`, nhưng dòng Tầng dưới cùng ghi `p_2 + p_2` thay vì `p_1 + p_2` và `∞ \to =`), `bang_d_2` (còn dư cột 8 nhân đôi `0,1 ≤ m ≤ 5`), `bang_f_1` (còn cột mồ côi `col_9` + `2,25 + 0,07+`), `bang_m_3` (ghép dư `— nhỏ nhất` ở cột 2), `bang_07` (tiêu đề phụ `α, β` rớt xuống hàng `a`), `bang_22` (rò `<br>` thô ở hàng 4 cột 6), `bang_g_8` (thiếu `tr.131` + `LL_2 \to L_1 L_2`), `bang_h` & `bang_h_1` (trùng bảng trích & thiếu `tr.135` / `CHÚ THÍCH`).

## 2. Danh Sách Chi Tiết Các Mục Bị Gắn Cờ `🚩` Cần Chuyên Gia Duyệt Nghiệm Thu

### 1. 🚩 `14_vbhn_bgddt` — `dieu-1` (Điều 1. Ban hành kèm theo Thông tư này Quy định tiêu chuẩn cơ sở vật chất các trường mầm non, tiểu học, trung học cơ sở, trung học phổ thông và trường phổ thông có nhiều cấp học.)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `2` | **Tệp**: `14_vbhn_bgddt.md` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__clause_dieu-1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.96] Trên PDF Trang 2/50 ghi nguyên văn `Điều 1. Ban hành kèm theo Thông tư này...`, nhưng tại Cột Phải xuất hiện ký tự định dạng thừa `__` ngay sau tên điều (`Điều 1.__ Ban hành kèm theo...`).

### 2. 🚩 `14_vbhn_bgddt` — `phu_luc_i_dinh_muc_dien_tich_san_xay_dung_cac_hang` (ĐỊNH MỨC DIỆN TÍCH SÀN XÂY DỰNG CÁC HẠNG MỤC CÔNG TRÌNH TRƯỜNG MẦM NON)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `12,13,14,15,16,17,18,19,20` | **Tệp**: `annexes/phu_luc_i_dinh_muc_dien_tich_san_xay_dung_cac_hang.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__annex_phu_luc_i_dinh_muc_dien_tich_san_xay_dung_cac_hang.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột Trái chỉ hiển thị Trang 12, 16, 19, 20 / 50 (nội dung Điều 9–Điều 14 thân văn bản), hoàn toàn không chứa các trang PDF của Phụ lục I nên không thể đối chiếu kiểm chứng bảng biểu với bản gốc. Ngoài ra, ở Cột Phải tại dòng `1.1[55]`, cột `Các hạng mục công trình` đang lặp lại tên mục `1` (`Khối phòng nuôi dưỡng, chăm sóc và giáo dục trẻ em`) cần kiểm tra đối chiếu lại với trang PDF gốc của Phụ lục I.

### 3. 🚩 `14_vbhn_bgddt` — `phu_luc_ii_dinh_muc_dien_tich_san_xay_dung_cac_hang` (ĐỊNH MỨC DIỆN TÍCH SÀN XÂY DỰNG CÁC HẠNG MỤC CÔNG TRÌNH TRƯỜNG TIỂU HỌC)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `12,13,14,15,16,17,18,19,20,21,22,23` | **Tệp**: `annexes/phu_luc_ii_dinh_muc_dien_tich_san_xay_dung_cac_hang.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__annex_phu_luc_ii_dinh_muc_dien_tich_san_xay_dung_cac_hang.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột Trái chỉ hiển thị Trang 12, 18, 22, 23 / 50 (nội dung Điều 9–Điều 15 thân văn bản), hoàn toàn không chứa các trang PDF của Phụ lục II nên không thể đối chiếu kiểm chứng toàn bộ bảng định mức Trường tiểu học với bản gốc.

### 4. 🚩 `14_vbhn_bgddt` — `phu_luc_iii_dinh_muc_dien_tich_san_xay_dung_cac_hang` (ĐỊNH MỨC DIỆN TÍCH SÀN XÂY DỰNG CÁC HẠNG MỤC CÔNG TRÌNH TRƯỜNG TRUNG HỌC CƠ SỞ)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `12,13,14,15,16,17,18,19,20,21,22,23,24` | **Tệp**: `annexes/phu_luc_iii_dinh_muc_dien_tich_san_xay_dung_cac_hang.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__annex_phu_luc_iii_dinh_muc_dien_tich_san_xay_dung_cac_hang.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột Trái chỉ hiển thị Trang 12, 18, 23, 24 / 50 (nội dung Điều 9–Điều 15 thân văn bản), hoàn toàn không chứa các trang PDF của Phụ lục III nên không thể đối chiếu kiểm chứng bảng định mức Trường THCS với bản gốc.

### 5. 🚩 `14_vbhn_bgddt` — `phu_luc_iv_dinh_muc_dien_tich_san_xay_dung_cac_hang` (ĐỊNH MỨC DIỆN TÍCH SÀN XÂY DỰNG CÁC HẠNG MỤC CÔNG TRÌNH TRƯỜNG TRUNG HỌC PHỔ THÔNG)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50` | **Tệp**: `annexes/phu_luc_iv_dinh_muc_dien_tich_san_xay_dung_cac_hang.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__annex_phu_luc_iv_dinh_muc_dien_tich_san_xay_dung_cac_hang.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.97] Lỗi cắt ranh giới và thiếu trang đối chiếu: (1) Cột Trái hiển thị Trang 12, 31 (thân văn bản, không liên quan) và thiếu trang đầu của Phụ lục IV (chỉ có Trang 49, 50 / 50); (2) Cột Phải sau dòng `5.7 Nhà văn hóa` bị dính toàn bộ khối chú thích cuối văn bản `[1]` đến `[43+]` của cả văn bản hợp nhất (từ lời nói đầu, Điều 2..Điều 31 và các phụ lục trước) vào trong `annex::phu_luc_iv`; (3) So với PDF Trang 50/50, các ô giá trị `-` ở hàng `4.3 Nhà đa năng` (cột Tối thiểu, Mức độ 1) và `5.7 Nhà văn hóa` (cột Tối thiểu) ở Cột Phải bị để trống, đồng thời `5.7` thiếu ký hiệu chú thích `[68]`.

### 6. 🚩 `14_vbhn_bgddt` — `phu-luc-iv` (Phụ lục IV — ĐỊNH MỨC DIỆN TÍCH SÀN XÂY DỰNG CÁC HẠNG MỤC CÔNG TRÌNH TRƯỜNG TRUNG HỌC PHỔ THÔNG)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50` | **Tệp**: `annexes/phu_luc_iv_dinh_muc_dien_tich_san_xay_dung_cac_hang.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__clause_phu-luc-iv.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.96] Lỗi cắt ranh giới mục (clause_slice) và thiếu chú thích: (1) Sau dòng cuối 5.7 [68] Nhà văn hóa của Phụ lục IV (Trang 50/50), Cột Phải bị lẫn sang toàn bộ phần cuối Thông tư 23/2024/TT-BGDĐT (chú thích [1], phần Căn cứ, Điều 3 Quy định chuyển tiếp, Điều 4 Điều khoản thi hành và các chú thích [3]..[43]); (2) Thiếu các chú thích chân bảng [66] (Trang 49/50) và [67], [68] (Trang 50/50) của chính Phụ lục IV; (3) Cột Trái ghép Trang 12, 31 không thuộc Phụ lục IV và thiếu Trang 48 là trang mở đầu Phụ lục IV.

### 7. 🚩 `14_vbhn_bgddt` — `bang_01` (Bảng 01 (PHỤ LỤC I))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `38,39,40,41,42` | **Tệp**: `tables/csv/bang_01.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.93] Phát hiện 3 vấn đề khi đối chiếu với Trang 38, 40/50 PDF gốc: (1) Mất hoàn toàn các chú thích chân bảng của Phụ lục I (cụ thể chú thích [55], [56] ở đáy Trang 38/50 và [57]–[59] ứng với các ký hiệu [55]..[59] trong bảng); (2) Tại dòng 2 (STT 1.1 [55]) cột 'Các hạng mục công trình', Trang 38/50 ghi 'Nhóm phòng nuôi dưỡng, chăm sóc và giáo dục trẻ' nhưng Cột Phải ghi sai thành 'Khối phòng nuôi dưỡng, chăm sóc và giáo dục trẻ em' (trùng lặp tên mục 1); (3) Cột Trái thiếu Trang 39/50 của Phụ lục I và ghép nhầm Trang 41, 42/50 của Phụ lục II.

### 8. 🚩 `14_vbhn_bgddt` — `bang_02` (Bảng 02 (PHỤ LỤC II))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `41,42,43,44,45,46,47,48` | **Tệp**: `tables/csv/bang_02.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_02.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.92] Phát hiện thiếu chú thích và sai trang đối chiếu: (1) Dưới đáy bảng trong Cột Phải thiếu chú thích chân bảng [60] (hiển thị rõ ở đáy Trang 41/50: sửa đổi theo khoản 39 Điều 1 Thông tư 23/2024/TT-BGDĐT) và các chú thích tiếp theo của Phụ lục II; (2) Cột Trái chỉ có Trang 41/50 là của Phụ lục II, còn Trang 45, 47 (Phụ lục III) và Trang 48 (Phụ lục IV) bị ghép nhầm, thiếu các trang 42–44 chứa phần thân sau và cuối bảng của Phụ lục II.

### 9. 🚩 `14_vbhn_bgddt` — `bang_03` (Bảng 03 (PHỤ LỤC III))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `41,42,43,44,45,46,47,48,49` | **Tệp**: `tables/csv/bang_03.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_03.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.92] Phát hiện thiếu chú thích và sai trang đối chiếu: (1) Trong bảng Cột Phải có đánh dấu [65] ở dòng 5.7 Nhà văn hóa và trên Trang 45/50 có chú thích chân bảng [62], nhưng bên dưới bảng ở Cột Phải bị mất toàn bộ các chú thích chân bảng ([62]..[65]) của Phụ lục III; (2) Cột Trái ghép nhầm Trang 41 (Phụ lục II) và Trang 48, 49 (Phụ lục IV), thiếu trang mở đầu (Trang 44) và trang kết thúc (Trang 47) của Phụ lục III nên không thể đối chiếu đầy đủ các dòng đầu và cuối bảng trên ảnh.

### 10. 🚩 `14_vbhn_bgddt` — `bang_04` (Bảng 04 (PHỤ LỤC IV))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `41,42,43,44,45,46,47,48,49` | **Tệp**: `tables/csv/bang_04.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_04.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Trang 49/50 dưới bảng có khối chú thích chân bảng số 66 ("66 Quy định tại số thứ tự này được sửa đổi theo quy định tại khoản 41 Điều 1 của Thông tư số 23/2024/TT-BGDĐT...") và hàng cuối 5.7[68] tham chiếu chú thích 68, nhưng Cột Phải không bóc tách khối chú thích chân bảng nào bên dưới bảng. Ngoài ra, Cột Trái đang ghép nhầm Trang 41, 45 (thuộc Phụ lục II) và thiếu Trang 50/50 (phần cuối của Phụ lục IV chứa các mục 4.2–5.7 và chú thích 68).

### 11. 🚩 `luat_57_2024_qh15` — `bang_04` (Bảng 04 (Điều 2. Sửa đổi, bổ sung một số điều của Luật Đầu tư))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `1` | **Tệp**: `tables/csv/bang_04.csv` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/luat_57_2024_qh15__table_bang_04.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.99] Sai trang PDF đối chiếu: Cột trái chỉ hiển thị Trang 1/38 (quốc hiệu, tiêu đề Luật và phần đầu Điều 1), hoàn toàn không chứa bảng sửa đổi STT 50 của Điều 2 (Luật Đầu tư: 'Hoạt động phát điện, truyền tải điện, phân phối điện, bán buôn điện, bán lẻ điện') đang hiển thị ở Cột phải.

### 12. 🚩 `luat_57_2024_qh15` — `bang_01` (Bảng 01 (Điều 1. Sửa đổi, bổ sung một số điều của Luật Quy hoạch))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `7` | **Tệp**: `tables/csv/bang_01.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/luat_57_2024_qh15__table_bang_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.96] Trang 7/38 mục 19 điểm a có bảng gồm 1 dòng dữ liệu ("26" | "Quy hoạch tổng thể hệ thống đô thị và nông thôn") không có dòng tiêu đề, nhưng Cột Phải ghi kích thước 0x2 (0 dòng thân bảng), đẩy nhầm dòng dữ liệu duy nhất lên làm hàng tiêu đề cột (<thead>) và biến "26" thành "26.".

### 13. 🚩 `luat_57_2024_qh15` — `dieu-2-khoan-8` (8. Bổ sung Điều 36a vào sau Điều 36 trong Mục 2 Chương IV như sau:)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `9,10,11` | **Tệp**: `luat_57_2024_qh15.md` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/luat_57_2024_qh15__clause_dieu-2-khoan-8.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Trang 10/38 khoản 5 Điều 36a trên PDF ghi "5. Trường hợp có từ 02 nhà đầu tư trở lên đề xuất dự án...", nhưng Cột Phải hiển thị "5. Trường hợp có từ hai nhà đầu tư trở lên đề xuất dự án..." (biến đổi số "02" thành chữ "hai"). Các khoản 1–4 và 6–12 còn lại trên Trang 9–11/38 khớp nguyên văn.

### 14. 🚩 `nghi_dinh_217_2026_nd_cp` — `phu_luc_i_mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha` (Tờ trình thẩm định Báo cáo nghiên cứu khả thi)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `76,77,78,79,80,81,82` | **Tệp**: `templates/phu_luc_i/mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/nghi_dinh_217_2026_nd_cp__template_phu_luc_i_mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột Phải của Mẫu số 01 bị gộp lẫn toàn bộ Mẫu số 02 ("Mẫu số 02. Bắt buộc đối với công trình phải thẩm tra theo quy định tại khoản 5 Điều 26 Luật Xây dựng năm 2025..." — Báo cáo kết quả thẩm tra thiết kế xây dựng, từ Trang 79 đến Trang 82 PDF) vào cuối file phu_luc_i_mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha.md thay vì tách thành biểu mẫu nguyên tử độc lập.

### 15. 🚩 `nghi_dinh_217_2026_nd_cp` — `phu_luc_i_mau_07_thong_bao_ket_qua_tham_dinh_bao_cao_nghien` (Thông báo kết quả thẩm định Báo cáo nghiên cứu khả thi của cơ quan/đơn vị được người quyết định đầu tư giao thẩm định (tham khảo))
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `95,96,97,98,99,100,101,102` | **Tệp**: `templates/phu_luc_i/mau_07_thong_bao_ket_qua_tham_dinh_bao_cao_nghien.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/nghi_dinh_217_2026_nd_cp__template_phu_luc_i_mau_07_thong_bao_ket_qua_tham_dinh_bao_cao_nghien.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.70] Lệch trang đối chiếu PDF ở Cột Trái so với Cột Phải: Cột Phải chứa Mẫu số 07 (khởi đầu tại Trang 95 với cơ quan ban hành "CƠ QUAN/ĐƠN VỊ ĐƯỢC NGƯỜI QUYẾT ĐỊNH ĐẦU TƯ GIAO THẨM ĐỊNH", nhận "Văn bản số ...", có "Căn cứ Văn bản số ... của (cơ quan chuyên môn về xây dựng)..." và kết thúc với 3 chú thích chân trang 1–3), nhưng Cột Trái lại hiển thị Trang 99, 101, 102 thuộc biểu mẫu kế tiếp ("CƠ QUAN/ĐƠN VỊ THẨM ĐỊNH¹", nhận "Tờ trình số ...", có 4 chú thích chân trang 1–4 tại Trang 102) và thiếu các trang 96–98 của Mẫu số 07 nên không thể kiểm chứng trọn vẹn phần giữa và cuối biểu mẫu.

### 16. 🚩 `nghi_dinh_217_2026_nd_cp` — `phu_luc_iii_phan_loai_du_an_dau_tu_xay_dung_theo_cong` (PHÂN LOẠI DỰ ÁN ĐẦU TƯ XÂY DỰNG THEO CÔNG NĂNG PHỤC VỤ VÀ TÍNH CHẤT CHUYÊN NGÀNH CỦA CÔNG TRÌNH)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `137,138,139,140,141,142,143,144` | **Tệp**: `annexes/phu_luc_iii_phan_loai_du_an_dau_tu_xay_dung_theo_cong.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/nghi_dinh_217_2026_nd_cp__annex_phu_luc_iii_phan_loai_du_an_dau_tu_xay_dung_theo_cong.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Ánh xạ trang PDF đối chiếu bị thiếu và lẫn mục: Phụ lục III ở Cột phải gồm đầy đủ Mục I đến Mục VIII, nhưng Cột trái chỉ hiển thị Trang 137/144 (đầu Mục I) và Trang 141/144 (cuối Mục VIII.2a-5 kèm đầu Phụ lục IV), thiếu toàn bộ các trang giữa 138-140 chứa Mục I.2a-VIII.1; đồng thời lại gắn nhầm Trang 143-144 (thuộc Phụ lục IV) và [RAW SCAN CÔNG BÁO] Trang 4/150 (thuộc Điều 5).

### 17. 🚩 `qcvn_06_2022_bxd` — `bang_11` (Bảng 11 - Số tia phun chữa cháy và lưu lượng nước tối thiểu đối với hệ thống họng nước chữa cháy trong nhà)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `43,44,45,46,47,48` | **Tệp**: `tables/csv/bang_11.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__table_bang_11.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Đối chiếu với Trang 73 [RAW SCAN CÔNG BÁO] (và Trang 43 [PDF CHUẨN]): Bảng 11 gốc có dòng tiêu đề nhóm mục '3. Phòng câu lạc bộ có sân khấu, nhà hát, rạp chiếu phim, phòng có trang bị thiết bị nghe nhìn (sinh hoạt, hội thảo và tương tự)' nằm giữa dòng '> 10 tầng và khối tích > 25 000 m³' (nhóm 2) và dòng '≤ 300 chỗ' (2 | 2,5). Trên Cột Phải (20x3), dòng nhóm mục 3 này bị cắt khỏi thân bảng khiến 2 dòng '≤ 300 chỗ' và '> 300 chỗ' bị gộp nhầm vào dưới '2. Nhà hành chính 1)', đồng thời dòng tiêu đề nhóm 3 lại bị đẩy xuống khối 'Chú thích chân bảng (footnotes)' thành một gạch đầu dòng chú thích.

### 18. 🚩 `qcvn_06_2022_bxd` — `phu_luc_a_quy_dinh_bo_sung_nhom_nha_cu_the` (PHỤ LỤC A)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `54,55,56,57,58,59,60,61,62,63,64,65,66` | **Tệp**: `annexes/phu_luc_a_quy_dinh_bo_sung_nhom_nha_cu_the.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__annex_phu_luc_a_quy_dinh_bo_sung_nhom_nha_cu_the.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.96] Cột Phải bị cắt cụt giữa chừng tại hết mục A.2.10 (không có băng lược hiển thị nội dung giữa), làm mất toàn bộ phần sau của Phụ lục A từ A.2.11 đến A.2.24 (bao gồm bảng giới hạn chịu lửa trên [PDF CHUẨN] Trang 60/119), toàn bộ mục A.3 (Trang 65/119) và toàn bộ mục A.4 cùng CHÚ THÍCH (Trang 66/119). Ngoài ra, đầu mục gắn sai cảnh báo '[WARNING: Đã bãi bỏ theo Sửa đổi 1:2023]' cho toàn phụ lục (TT 09/2023/TT-BXD chỉ sửa đổi/bãi bỏ một số điều lẻ như A.1.3.12) và mục A.1.3.7 có ghi chú biên tập '(phần tách)' chưa chuẩn.

### 19. 🚩 `qcvn_06_2022_bxd` — `muc-A-1-3-1-2` (A.1.3.12  Lỗ cửa sổ của nhà kho)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `57` | **Tệp**: `annexes/phu_luc_a_quy_dinh_bo_sung_nhom_nha_cu_the.md` | **Loại lỗi**: `source_defect`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-A-1-3-1-2.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Cột Trái ([PDF CHUẨN] Trang 57/119 và [RAW SCAN CÔNG BÁO] Trang 93/182) chỉ hiển thị bản gốc QCVN 06:2022/BXD còn nguyên nội dung điểm A.1.3.12 ("Các lỗ cửa sổ của nhà kho phải được đặt thêm tấm cửa mở lật lên trên..."), trong khi Cột Phải hiển thị trạng thái [Bãi bỏ bởi Thông tư 09/2023/TT-BXD (Sửa đổi 1:2023)]. Thẻ thiếu PDF nguồn của Thông tư 09/2023/TT-BXD nên không thể kiểm chứng đối soát 1-1.

### 20. 🚩 `qcvn_06_2022_bxd` — `muc-A-2-1-1` (A.2.11  Các sảnh thang máy)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `59` | **Tệp**: `annexes/phu_luc_a_quy_dinh_bo_sung_nhom_nha_cu_the.md` | **Loại lỗi**: `source_defect`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-A-2-1-1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Cột Trái ([PDF CHUẨN] Trang 59/119 và [RAW SCAN CÔNG BÁO] Trang 95/182) hiển thị A.2.11 bản gốc QCVN 06:2022/BXD ("...bằng các vách ngăn cháy có giới hạn chịu lửa theo quy định tại A.2.24."), khác với nội dung [Sửa đổi bởi Thông tư 09/2023/TT-BXD (Sửa đổi 1:2023)] ở Cột Phải ("...hoặc giải pháp ngăn cháy khác..., nếu các thang máy này có phục vụ tầng hầm, hoặc cửa giếng thang máy không phải là cửa ngăn cháy."). Thiếu PDF Thông tư 09/2023/TT-BXD để đối soát 1-1.

### 21. 🚩 `qcvn_06_2022_bxd` — `muc-A-2-1-2` (A.2.12  Thang máy chữa cháy trong các giếng thang riêng biệt)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `59` | **Tệp**: `annexes/phu_luc_a_quy_dinh_bo_sung_nhom_nha_cu_the.md` | **Loại lỗi**: `source_defect`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-A-2-1-2.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Cột Trái ([PDF CHUẨN] Trang 59/119 và [RAW SCAN CÔNG BÁO] Trang 95/182) hiển thị A.2.12 bản gốc QCVN 06:2022/BXD gồm 5 đoạn (có đoạn quy định cấu kiện cabin từ vật liệu không cháy/Ch1 và không bố trí qua sảnh chung), khác với bản [Sửa đổi bởi Thông tư 09/2023/TT-BXD (Sửa đổi 1:2023)] gồm 3 đoạn ở Cột Phải (bổ sung trường hợp bố trí chung giếng/sảnh thang, ngoại lệ sảnh chung). Thiếu PDF Thông tư 09/2023/TT-BXD để đối soát 1-1.

### 22. 🚩 `qcvn_06_2022_bxd` — `muc-A-2-1-4` (A.2.14  Phân chia hành lang thành các khoang)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `59` | **Tệp**: `annexes/phu_luc_a_quy_dinh_bo_sung_nhom_nha_cu_the.md` | **Loại lỗi**: `source_defect`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-A-2-1-4.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Cột Trái ([PDF CHUẨN] Trang 59/119 và [RAW SCAN CÔNG BÁO] Trang 95/182) hiển thị A.2.14 bản gốc QCVN 06:2022/BXD ("...bằng vách ngăn cháy loại 1. Cửa ngăn cháy lắp đặt trên các vách ngăn cháy này phải có cơ cấu tự đóng và các khe cửa phải được che kín (trừ phần chân)..."), khác với bản [Sửa đổi bởi Thông tư 09/2023/TT-BXD (Sửa đổi 1:2023)] ở Cột Phải ("...và cửa ngăn cháy loại 2 có cơ cấu tự đóng, hoặc bằng các vách ngăn khói, màn ngăn khói từ vật liệu không cháy có mép dưới cách sàn hành lang tối đa 2,5 m..."). Thiếu PDF Thông tư 09/2023/TT-BXD để đối soát 1-1.

### 23. 🚩 `qcvn_06_2022_bxd` — `bang_a_1` (Bảng A.1 - Giới hạn chịu lửa tối thiểu của các cấu kiện xây dựng)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `59,60,61,62,63,64,65,66` | **Tệp**: `tables/csv/bang_a_1.csv` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__table_bang_a_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.45] Cột Trái chỉ hiển thị Trang 59 (chỉ có tiêu đề cột và dòng 1), Trang 96 [RAW SCAN CÔNG BÁO] (đến dòng 2) và các trang 63, 65, 66 (nội dung A.2.29, A.3.1–A.4.10 không chứa Bảng A.1), bị thiếu Trang 60 là trang chứa phần lớn nội dung Bảng A.1 (các dòng 3 đến 9.12 và khối CHÚ THÍCH 1, CHÚ THÍCH 2, 1)). Do thiếu trang PDF đối chiếu cho 28/30 dòng bảng và toàn bộ chú thích nên không thể xác minh 1-1 (confidence < 0.85).

### 24. 🚩 `qcvn_06_2022_bxd` — `muc-A-2-25-5` (A.2.25.5  Lối vào từ trên cao)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `61` | **Tệp**: `annexes/phu_luc_a_quy_dinh_bo_sung_nhom_nha_cu_the.md` | **Loại lỗi**: `source_defect`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-A-2-25-5.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột Trái ([PDF CHUẨN] Trang 61/119 chỉ có A.2.25.1 đến A.2.25.4 rồi sang A.2.26; [RAW SCAN CÔNG BÁO] Trang 99/182 bắt đầu từ A.2.26) hoàn toàn không có mục A.2.25.5. Cột Phải hiển thị A.2.25.5 Lối vào từ trên cao [Sửa đổi bởi Thông tư 09/2023/TT-BXD (Sửa đổi 1:2023)]. Thẻ thiếu PDF Thông tư 09/2023/TT-BXD nên không thể đối soát 1-1.

### 25. 🚩 `qcvn_06_2022_bxd` — `muc-A-3-1-1-3` (A.3.1.13  Lối ra từ thang máy trong các tầng hầm)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `64,65` | **Tệp**: `annexes/phu_luc_a_quy_dinh_bo_sung_nhom_nha_cu_the.md` | **Loại lỗi**: `source_defect`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-A-3-1-1-3.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột Trái ([PDF CHUẨN] Trang 64/119 và [RAW SCAN CÔNG BÁO] Trang 104/182) tại mục A.3.1.13 ghi nội dung khác hoàn toàn ("Vật liệu hoàn thiện trần, tường, sàn trên các đường thoát nạn, trong sảnh thang máy, sảnh chung, tầng kỹ thuật phải là vật liệu không cháy."), không có nội dung về lối ra từ thang máy trong các tầng hầm trên Trang 64-65/119. Cột Phải hiển thị A.3.1.13 Lối ra từ thang máy trong các tầng hầm [Sửa đổi bởi Thông tư 09/2023/TT-BXD (Sửa đổi 1:2023)]. Thẻ thiếu PDF Thông tư 09/2023/TT-BXD để đối soát 1-1.

### 26. 🚩 `qcvn_06_2022_bxd` — `phu_luc_b_phan_loai_vat_lieu_xay_dung` (PHỤ LỤC B)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `67,68,69,70,71,72,73,74,75,76` | **Tệp**: `annexes/phu_luc_b_phan_loai_vat_lieu_xay_dung.md` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__annex_phu_luc_b_phan_loai_vat_lieu_xay_dung.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Lỗi kép về table_grid và clause_slice: (1) Ở Cột Phải, các bảng Bảng B.1, Bảng B.8 và Bảng B.9 không làm phẳng tiêu đề đa tầng bằng '—' ở <thead> mà lặp ngang tiêu đề tầng trên trong <thead> ('Các thông số cháy' lặp 4 cột ở Bảng B.1; 'Cấp nguy hiểm cháy của vật liệu' lặp 3 cột ở Bảng B.8 và 2 cột ở Bảng B.9), đồng thời các hàng tiêu đề con ('Nhóm cháy của vật liệu | Nhiệt độ khí...', 'Nhóm nguy hiểm cháy theo công năng... | Sử dụng cho tường và trần... | phủ sàn', 'Tiền sảnh...') bị rò rỉ vào dòng 1–2 của <tbody>. (2) Cột Trái hiển thị [PDF CHUẨN] Trang 72, 75, 76 / 119 là nội dung của Phụ lục C và Phụ lục D, không phải trang 68–69 chứa phần tiếp theo và kết thúc của Phụ lục B (Bảng B.4 đến Bảng B.9).

### 27. 🚩 `qcvn_06_2022_bxd` — `phu_luc_d_bao_ve_chong_khoi` (PHỤ LỤC D)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `72,73,74,75,76,77,78,79,80,81,82` | **Tệp**: `annexes/phu_luc_d_bao_ve_chong_khoi.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__annex_phu_luc_d_bao_ve_chong_khoi.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ranh giới trang PDF đối chiếu của Phụ lục D bị lệch sang các phụ lục khác: Cột Trái hiển thị [PDF CHUẨN] Trang 72, 77, 81, 82 / 119, trong đó Trang 81 và Trang 82 thực chất là nội dung của PHỤ LỤC E (E.3.2, Bảng E.3, Bảng E.4a, Bảng E.4b) và phần đầu PHỤ LỤC F, không phải trang kết thúc của Phụ lục D (trang 78), khiến phần cuối D.14.3–D.14.5 ở Cột Phải không có đúng trang PDF gốc để đối soát.

### 28. 🚩 `qcvn_06_2022_bxd` — `phu_luc_e_khoang_cach_pccc` (PHỤ LỤC E)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98` | **Tệp**: `annexes/phu_luc_e_khoang_cach_pccc.md` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__annex_phu_luc_e_khoang_cach_pccc.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Phát hiện nhiều lỗi nghiêm trọng: (1) dropped_text: Toàn bộ Bảng E.1 và các dòng CHÚ THÍCH 1–5 trên [PDF CHUẨN] Trang 79/119 bị mất/ghi đè hoàn toàn, chỉ còn khối '[NOTE] Sửa đổi, bổ sung CHÚ THÍCH 6 của Bảng E.1...'. (2) table_grid: Trong Bảng E.3, Bảng E.4a (nhãn 'Bảng 31 -') và Bảng E.4b (nhãn 'Bảng 32 -'), tiêu đề đa tầng bị nhân lặp ngang ở <thead> ('Khoảng cách phòng cháy chống cháy theo đường ranh giới, m' lặp 4 cột; 'Tổng diện tích tường ngoài, m2' lặp 19 cột) và đẩy hàng tiêu đề con ('>= 0 và <= 1,5'..., '9 | 14 | 19...') vào dòng 1 của <tbody>; đặc biệt tại Bảng E.4a ('Bảng 31 -'), hàng cuối cùng '6,1' bị mất ô đầu tiên '6,1' khiến toàn bộ 19 giá trị (100, 91, 70... 5) bị trượt lệch sang trái 1 cột và bỏ trống cột '>= 1860'. (3) clause_slice: Cột Trái hiển thị Trang 89, 97, 98 / 119 thuộc Phụ lục F và Phụ lục H thay vì các trang 80–82 của Phụ lục E.

### 29. 🚩 `qcvn_06_2022_bxd` — `muc-e-3-3` (E.3.3  Tỷ lệ tổng diện tích lớn nhất của các lỗ mở không được bảo vệ chống cháy)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98` | **Tệp**: `annexes/phu_luc_e_khoang_cach_pccc.md` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-e-3-3.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Lỗi nghiêm trọng ở cấu trúc bảng và trang đối chiếu: (1) Bảng E.3 lặp lại nguyên hàng tiêu đề phụ ở dòng 1 thân bảng ("Nhà thuộc nhóm... | ≥ 0 và ≤ 1,5 | ..."), cột 1 tiêu đề ghi sai thành "Nhóm thuộc nhóm..."; (2) Bảng E.4a và E.4b bị đổi tên thành "Bảng 31 -" và "Bảng 32 -", toàn bộ tiêu đề cột 2..20 bị lặp thành "Tổng diện tích tường ngoài, m2" còn hàng giá trị tiêu đề cột (9, 14, 19... ≥ 1800) bị đẩy xuống làm dòng 1 thân bảng; (3) Cột Trái thiếu trang 82 (phần còn lại của Bảng E.4a và Bảng E.4b) và gắn nhầm các trang 90, 97, 98 không liên quan.

### 30. 🚩 `qcvn_06_2022_bxd` — `muc-H-2-12-10` (H.2.12.10  Xác định chiều cao PCCC theo số tầng trên mặt đất)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `103` | **Tệp**: `annexes/phu_luc_h_bac_chiu_lua_va_khoang_chay.md` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-H-2-12-10.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Tại [PDF CHUẨN] Trang 103/119, Bảng H.8 (thuộc mục H.2.12.9) bị gộp vào mục H.2.12.10; đặc biệt CHÚ THÍCH 2 dưới Bảng H.8 bị gãy dòng thành danh sách đánh số ngay tại "(nhóm F1.1)" và "(nhóm F4.1) -" khiến dòng cuối bị hiển thị thành "1. ▪ không cho phép cao quá tầng 3." (mất ký tự ") -"), đồng thời câu bổ sung cuối CHÚ THÍCH 2 theo TT 09/2023/TT-BXD lại bị ghép vào cuối CHÚ THÍCH 3.

### 31. 🚩 `qcvn_07_2023_bxd` — `muc-p01-1` (1  QUY ĐỊNH CHUNG)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `3` | **Tệp**: `qcvn_07_2023_bxd.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_07_2023_bxd__clause_muc-p01-1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.92] Trang đối chiếu [PDF CHUẨN] Trang 3 / 71 bị lệch trang: trang này bắt đầu từ đoạn giữa mục '1.3 Tài liệu viện dẫn' và hiển thị mục '1.4 Giải thích từ ngữ' (1.4.1–1.4.10), hoàn toàn không chứa tiêu đề '1 QUY ĐỊNH CHUNG' (mục 1 bắt đầu ở Trang 8 / 130 trên [RAW SCAN CÔNG BÁO], tương ứng Trang 2 trên [PDF CHUẨN]). Đồng thời Cột Phải (L80..L81) chỉ chứa duy nhất dòng tiêu đề '1 QUY ĐỊNH CHUNG' mà không có nội dung thân mục.

### 32. 🚩 `qcvn_07_2023_bxd` — `muc-p01-1-1` (1.1  Phạm vi điều chỉnh)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `3` | **Tệp**: `qcvn_07_2023_bxd.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_07_2023_bxd__clause_muc-p01-1-1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] [PDF CHUẨN] Trang 3 / 71 không chứa mục "1.1 Phạm vi điều chỉnh" (trang 3 bắt đầu giữa mục 1.3 "Các tài liệu được viện dẫn dưới đây..." và kéo dài tới 1.4.10; mục 1.1 nằm ở trang 2 của PDF chuẩn, dù [RAW SCAN CÔNG BÁO] Trang 8 / 130 có hiển thị mục 1.1). Cột phải hiển thị đúng tiêu đề "1.1 Phạm vi điều chỉnh" (L84..L85), nhưng neo trang pdf_page của [PDF CHUẨN] bị lệch 1 trang (tr. 3 thay vì tr. 2).

### 33. 🚩 `qcvn_07_2023_bxd` — `FIG_1` (Sáu vùng ánh sáng của đường hầm)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `52` | **Tệp**: `figures/images/hinh_1.png` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_07_2023_bxd__figure_FIG_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.93] Hình ảnh trích xuất (figures/images/hinh_1.png) và tiêu đề "Hình 1 — Sáu vùng ánh sáng của đường hầm" khớp đúng nội dung sơ đồ trên [RAW SCAN CÔNG BÁO] Trang 97 / 130; tuy nhiên [PDF CHUẨN] Trang 52 / 71 được gắn neo ở cột trái chỉ có đoạn dẫn "(Hình 1)" ở cuối mục 2.3.3.1, còn Hình 1 thực tế nằm ở đầu [PDF CHUẨN] Trang 53 / 71 (lệch 1 trang PDF chuẩn).

### 34. 🚩 `qcvn_07_2023_bxd` — `FIG_2` (Đường cong giảm độ chói mặt đường vùng cửa vào hầm và vùng chuyển tiếp)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `54` | **Tệp**: `figures/images/hinh_2.png` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_07_2023_bxd__figure_FIG_2.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.99] Trên [PDF CHUẨN] Trang 54 / 71 và [RAW SCAN CÔNG BÁO] Trang 99 / 130, ngay dưới đồ thị và phía trên tiêu đề "Hình 2 - Đường cong giảm độ chói mặt đường vùng cửa vào hầm và vùng chuyển tiếp" có khối "CHÚ DẪN" gồm 3 mục ("1) Đoạn 50% chiều dài vùng cửa vào hầm, bằng 0,5 SD", "2) Toàn bộ chiều dài vùng cửa vào hầm, bằng SD", "3) Chiều dài vùng chuyển tiếp"), nhưng cột phải chỉ hiển thị ảnh đồ thị và tiêu đề Hình 2, bị mất hoàn toàn khối CHÚ DẪN này.

### 35. 🚩 `qcvn_07_2023_bxd` — `bang_p09_01` (Bảng 1 - Tỷ lệ sử dụng đất trong cơ sở xử lý chất thải rắn)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `62,63,64,65,66,67,68,69` | **Tệp**: `tables/csv/bang_p09_01.csv` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_07_2023_bxd__table_bang_p09_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Lỗi ánh xạ trang PDF đối chiếu (pages=Trang 62,66,68,69 / 71): trên cột trái, [PDF CHUẨN] Trang 62 chỉ hiển thị Bảng 1 từ mục 1 đến dòng 5.1 rồi ngắt trang; Trang 63 (chứa phần tiếp theo của bảng từ dòng 5.2 đến 6.4 cùng CHÚ THÍCH 1 và CHÚ THÍCH 2) bị thiếu hoàn toàn, thay vào đó lại gắn nhầm Trang 66, 68, 69 thuộc mục nhà vệ sinh công cộng và QCVN 07-10:2023/BXD (Nghĩa trang), khiến không thể đối chiếu xác nhận nửa sau bảng (34x2) và 2 chú thích ở cột phải.

### 36. 🚩 `qcvn_12_2014_bxd` — `FIG_H_1` (Xác định giới hạn thể tích trong tầm với)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `44` | **Tệp**: `figures/images/hinh_h_1.png` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__figure_FIG_H_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Trang PDF 44/76 kẹp giữa hình vẽ và tiêu đề "Hình H.1 - Xác định giới hạn thể tích trong tầm với" có dòng "CHÚ THÍCH: S là bề mặt có người hoạt động."; Cột Phải chỉ hiển thị ảnh và tiêu đề hình, bị mất dòng CHÚ THÍCH này.

### 37. 🚩 `qcvn_12_2014_bxd` — `phu_luc_b_cap_bao_ve_cua_thiet_bi_dien` (Cấp bảo vệ của thiết bị điện)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `45,46` | **Tệp**: `annexes/phu_luc_b_cap_bao_ve_cua_thiet_bi_dien.md` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__annex_phu_luc_b_cap_bao_ve_cua_thiet_bi_dien.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Sai số liệu đơn vị góc ở Trang 46/76: mục ví dụ IP23CS dòng '3' trên PDF ghi 'dòng nước mưa rơi nghiêng 60°;', nhưng Cột Phải bóc tách sai thành 'dòng nước mưa rơi nghiêng 600;' (ký hiệu độ ° bị biến thành số 0). Ngoài ra câu 'Vỏ bọc có ký hiệu IP23CS có nghĩa là:' bị gộp liền vào cuối dòng '4 - ...'.

### 38. 🚩 `qcvn_12_2014_bxd` — `phu_luc_c_chieu_sang_nhan_tao` (Chiếu sáng nhân tạo)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `47,48,49,50,51,52,53,54,55,56,57` | **Tệp**: `annexes/phu_luc_c_chieu_sang_nhan_tao.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__annex_phu_luc_c_chieu_sang_nhan_tao.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Lệch trang PDF đối chiếu: thẻ chỉ hiển thị Trang 47, 52, 56, 57 / 76, trong đó Trang 56 và 57 là của Phụ lục D (Bảng D.1), hoàn toàn lẫn sang phụ lục khác. Các trang PDF chứa phần cuối Bảng C.2 (mục 11.6–12.4 + CHÚ THÍCH) và toàn bộ Bảng C.3 (Trang 53–55) bị thiếu ở Cột Trái nên không thể đối chiếu xác thực với PDF gốc. (Ghi chú thêm: ở Bảng C.1 trang 47, ô dưới cột XXVIII bỏ trống khớp với bản PDF gốc).

### 39. 🚩 `qcvn_12_2014_bxd` — `FIG_D_1` (Sơ đồ bố trí đèn, bề mặt làm việc và mắt người làm việc)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `57` | **Tệp**: `figures/images/hinh_d_1.png` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__figure_FIG_D_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.99] Sai trang PDF đối chiếu: Trang 57 / 76 ở Cột Trái chỉ chứa phần cuối 'Bảng D.1 (kết thúc)' và dòng 'CHÚ THÍCH' của bảng (chỉ có chữ tham chiếu '(Hình D.1-c)' trong cột vị trí đặt đèn), hoàn toàn không chứa sơ đồ 'Hình D.1 — Sơ đồ bố trí đèn, bề mặt làm việc và mắt người làm việc' (gồm các hình con a, b, c) đang hiển thị ở Cột Phải.

### 40. 🚩 `qcvn_12_2014_bxd` — `FIG_DD_1` (Sơ đồ IT)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `60` | **Tệp**: `figures/images/hinh_dd_1.png` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__figure_FIG_DD_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Trang 60 / 76 bên trái ngay dưới 'Hình Đ.1 - Sơ đồ IT' có khối 'GHI CHÚ:' gồm 2 dòng đánh số ('1) Trên Hình Đ.1 không thể hiện trở kháng (có thể có) nối điểm trung tính của nguồn cấp điện với đất;' và '2) Trong sơ đồ IT không kéo dây trung tính, trừ trường hợp thiết bị sử dụng điện dùng điện áp pha, lúc đó cách điện của mỗi pha phải chịu được điện áp dây.'), nhưng Cột Phải của thẻ figure::FIG_DD_1 chỉ hiển thị hình (a, b) và chú thích 'Hình Đ.1 — Sơ đồ IT', thiếu toàn bộ khối GHI CHÚ này.

### 41. 🚩 `qcvn_12_2014_bxd` — `phu_luc_e_he_thong_noi_dat_va_day_dan_bao_ve` (Hệ thống nối đất và dây dẫn bảo vệ)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `62,63` | **Tệp**: `annexes/phu_luc_e_he_thong_noi_dat_va_day_dan_bao_ve.md` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__annex_phu_luc_e_he_thong_noi_dat_va_day_dan_bao_ve.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Trang 62 (Hình E.1 sắc nét và phần đầu CHÚ THÍCH M, C1, C2) khớp PDF, nhưng ở Trang 63/76 phần chú dẫn cuối mục 'Các điện cực nối đất bao gồm:' bị lỗi thăng cấp heading: 5 mục liệt kê thường ('1 dây PE;', '2 dây dẫn liên kết bảo vệ;', '3 dây dẫn liên kết bảo vệ bổ sung;', '4 dây dẫn xuống đất của LPS;', '5 dây dẫn nối đất.') trên PDF bị biến thành 5 tiêu đề lớn in hoa toàn bộ ('1 DÂY PE;' ... '5 DÂY DẪN NỐI ĐẤT.') ở Cột Phải.

### 42. 🚩 `qcvn_12_2014_bxd` — `FIG_E_1` (Hệ thống nối đất và dây dẫn bảo vệ)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `62` | **Tệp**: `figures/images/hinh_e_1.png` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__figure_FIG_E_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Trang PDF 62/76 dưới tiêu đề "Hình E.1 - Hệ thống nối đất và dây dẫn bảo vệ" có khối "CHÚ THÍCH:" giải thích các ký hiệu M, C1, C2, C3, C4, C5, C6, C7, B; Cột Phải chỉ hiển thị ảnh và tiêu đề hình, bị thiếu hoàn toàn khối CHÚ THÍCH này.

### 43. 🚩 `qcvn_12_2014_bxd` — `bang_g_1` (Bảng G.1 - Kích thước nhỏ nhất cho phép của các phần tử làm điện cực nối đất làm từ vật liệu thông thường có xét đến khả năng chịu ăn mòn và độ bền cơ)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `64` | **Tệp**: `tables/csv/bang_g_1.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__table_bang_g_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.97] Trang PDF 64/76 ở khối "CHÚ THÍCH:" mục (d) thứ hai ghi "...chiều dày 50 μm;", nhưng Cột Phải tại phần Chú thích chân bảng bị rớt ký tự "μ" thành "...chiều dày 50 m;" (sai lệch đơn vị đo từ μm thành m). Phần ma trận bảng 13x8 khớp đúng với PDF.

### 44. 🚩 `qcvn_12_2014_bxd` — `bang_i_1` (Bảng I.1 - Các quá điện áp tạm thời trong lưới hạ áp)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `67,68` | **Tệp**: `tables/csv/bang_i_1.csv` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__table_bang_i_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Bảng 10x5 và các công thức KaTeX (U_0^(a), U_0 + I_E.R_E, √3 U_0^(b), I_h.R_A^(b), I_d.R_A^(b)) ở Cột Phải khớp đúng với Trang 67/76 của PDF chuẩn. Tuy nhiên, phần 'Chú thích chân bảng (footnotes)' ở Cột Phải bị lặp đôi 2 lần: hiển thị (a), (b) rồi lặp lại nguyên văn '- ^(a) Không cần xem xét.' và '- ^(b) Khi tồn tại sự cố chạm đất tại thiết bị điện.' trong khi PDF Trang 67 chỉ có 1 bộ (a), (b).

### 45. 🚩 `qcvn_12_2014_bxd` — `bang_m_1` (Bảng M.1 - Vật liệu, cấu hình và tiết diện nhỏ nhất cho phép của dây thu sét, dây dẫn xuống đất của LPS)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `70` | **Tệp**: `tables/csv/bang_m_1.csv` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__table_bang_m_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Bảng 22x3 (Vật liệu, Cấu hình, Tiết diện nhỏ nhất cho phép) và các giá trị 50, 70, 176 cùng ký hiệu chú thích (a), (b), (c) khớp đúng với Trang 70/76 của PDF chuẩn. Tuy nhiên, phần 'Chú thích chân bảng (footnotes)' ở Cột Phải bị lặp đôi 2 lần: hiển thị 3 mục (a), (b), (c) rồi lặp lại nguyên văn 3 mục '- ^(a)', '- ^(b)', '- ^(c)' kèm KaTeX trong khi PDF Trang 70 chỉ có 1 bộ (a), (b), (c).

### 46. 🚩 `tcvn_2737_2023` — `bang_04` (Bảng 4 - Giá trị tiêu chuẩn của tải trọng tạm thời ngắn hạn phân bố đều $q_{k,t}$ lên sàn, mái, cầu thang bộ)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `9,10,11,12,13,14,15,16` | **Tệp**: `tables/csv/bang_04.csv` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_04.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] [PDF CHUẨN] chỉ hiển thị Trang 9/57 (chỉ có tiêu đề và dòng header Bảng 4), sau đó bỏ qua các trang 10, 11, 12 chứa toàn bộ thân bảng và chú thích của Bảng 4 mà cắt nhầm sang Trang 13, 15, 16/57 (Mục 8.5–8.7, Bảng 6, Mục 9, Mục 10); [RAW SCAN CÔNG BÁO] Trang 17/87 cũng chỉ có phần đầu bảng (A1–B2), nên không thể đối chiếu đầy đủ 40 dòng và các chú thích của Bảng 4. Ngoài ra, ở Cột Phải ghi nhận dòng chú thích `1) Tải trọng cho các khu vực này...` bị lặp lại ở cả hàng cuối trong thân bảng lẫn khối `Chú thích chân bảng` (kèm mục rỗng `Chú thích:`).

### 47. 🚩 `tcvn_2737_2023` — `muc-10-2-2` (10.2.2  Giá trị tiêu chuẩn của tải trọng gió $W_{K}$ tại độ cao tương đương $z_{e}$ được xác định theo công thức:)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `16` | **Tệp**: `tcvn_2737_2023.md` | **Loại lỗi**: `katex_math`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__clause_muc-10-2-2.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.92] Sai chữ hoa/thường chỉ số dưới trong ký hiệu tải trọng gió: trên [PDF CHUẨN] Trang 16/57 và [RAW SCAN CÔNG BÁO] Trang 27/87 ghi là "W_k" (chữ k thường) tại cả tiêu đề mục 10.2.2 và công thức (10), nhưng Cột Phải hiển thị thành "W_K" (chữ K in hoa). Các biến giải thích, công thức (10) và CHÚ THÍCH phía dưới khớp.

### 48. 🚩 `tcvn_2737_2023` — `FIG_TCVN2737_C_1A` (Mặt cao độ công trình quy ước z0 khi mặt đất có độ dốc 0,3 < i < 2)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `23` | **Tệp**: `figures/images/hinh_c_1a.png` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__figure_FIG_TCVN2737_C_1A.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Hình hinh_c_1a.png và tiêu đề khớp sơ đồ a) trên Trang 23/57 ([PDF CHUẨN]) và Trang 38/87 ([RAW SCAN CÔNG BÁO]), nhưng Cột Phải bị thiếu hoàn toàn khối chú dẫn kẹp dưới hình ở Trang 23/57: "CHÚ THÍCH: Bên trái điểm A: z0 = z1; Trên đoạn BC: z0 = H(2 - i)/1,7; Bên phải điểm D: z0 = z2; Trên đoạn AB và CD: z0 được xác định bằng nội suy tuyến tính."

### 49. 🚩 `tcvn_2737_2023` — `phu_luc_d_minh_hoa_cac_dang_dia_hinh` (PHỤ LỤC D  (Tham khảo)  MINH HỌA CÁC DẠNG ĐỊA HÌNH)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `24,25` | **Tệp**: `annexes/phu_luc_d_minh_hoa_cac_dang_dia_hinh.md` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__annex_phu_luc_d_minh_hoa_cac_dang_dia_hinh.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Cột Phải tự ý chèn thêm khối "CHÚ THÍCH:" gồm 3 mục (1. Dạng A, 2. Dạng B, 3. Dạng C) sau Hình D.3, trong khi trên cả [PDF CHUẨN] Trang 24-25/57 và [RAW SCAN CÔNG BÁO] Trang 39/87 Phụ lục D chỉ có tiêu đề và 3 hình D.1, D.2, D.3, hoàn toàn không có khối CHÚ THÍCH này.

### 50. 🚩 `tcvn_2737_2023` — `FIG_TCVN2737_C_1B` (Mặt cao độ công trình quy ước z0 khi mặt đất có độ dốc i >= 2)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `24` | **Tệp**: `figures/images/hinh_c_1b.png` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__figure_FIG_TCVN2737_C_1B.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Hình hinh_c_1b.png và tiêu đề khớp sơ đồ b) trên Trang 24/57 ([PDF CHUẨN]) và Trang 38/87 ([RAW SCAN CÔNG BÁO]), nhưng Cột Phải bị thiếu hoàn toàn khối chú dẫn kẹp dưới hình ở Trang 24/57: "CHÚ THÍCH: Bên trái điểm C: z0 = z1; Bên phải điểm D: z0 = z2; Trên đoạn CD: z0 được xác định bằng nội suy tuyến tính."

### 51. 🚩 `tcvn_2737_2023` — `phu_luc_e_mot_so_cong_thuc_don_gian_tinh_he_so_hieu_ung` (PHỤ LỤC E  (Tham khảo)  MỘT SỐ CÔNG THỨC ĐƠN GIẢN TÍNH HỆ SỐ HIỆU ỨNG GIẬT $G_f$ VÀ KÍCH THƯỚC TƯƠNG ĐƯƠNG CHO MỘT SỐ MẶT BẰNG PHỨC TẠP CỦA CÔNG TRÌNH)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `25,26` | **Tệp**: `annexes/phu_luc_e_mot_so_cong_thuc_don_gian_tinh_he_so_hieu_ung.md` | **Loại lỗi**: `katex_math`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__annex_phu_luc_e_mot_so_cong_thuc_don_gian_tinh_he_so_hieu_ung.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Sai công thức (E.1) tại mục E.1: trên [PDF CHUẨN] Trang 25/57 và [RAW SCAN CÔNG BÁO] Trang 40/87, công thức đối với nhà bê tông cốt thép là "G_f = 0,85 + h / 2840 (E.1)", nhưng Cột Phải hiển thị sai thành "G_f = 0,8 + h / 1200 (E.1)".

### 52. 🚩 `tcvn_2737_2023` — `phu_luc_f_he_so_khi_dong` (PHỤ LỤC F  (Quy định)  HỆ SỐ KHÍ ĐỘNG)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48` | **Tệp**: `annexes/phu_luc_f_he_so_khi_dong.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__annex_phu_luc_f_he_so_khi_dong.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Cột Phải bị cắt cụt nội dung từ mục F.4.2.3 (dừng ngay dưới hình "a) Sơ đồ chung"), thiếu toàn bộ các mục từ F.5 đến F.19 (trong đó có F.8, F.9 ở Trang 38/57; F.17.5, F.18 ở Trang 47/57; F.19 ở Trang 48/57 như hiển thị ở Cột Trái). Ngoài ra, tại Hình F.1 (Trang 27/57 và Raw Scan Trang 43/87), Cột Phải chỉ có 1 hình mặt đứng (Khi L > 4h) và thiếu 2 hình mặt đứng còn lại ứng với "Khi L <= 4h" và "Khi L <= 2h".

### 53. 🚩 `tcvn_2737_2023` — `FIG_TCVN2737_F_1` (Các vùng trên tường phẳng, hàng rào và kết cấu tương tự)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `28` | **Tệp**: `figures/images/hinh_f_1.png` | **Loại lỗi**: `figure_sketch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__figure_FIG_TCVN2737_F_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.97] Thiếu 2/3 sơ đồ con của Hình F.1: đối chiếu [RAW SCAN CÔNG BÁO] Trang 43/87 (và Bảng F.1 trên Trang 28/57), Hình F.1 đầy đủ gồm 3 trường hợp "Khi L > 4h" (vùng A, B, C, D), "Khi L <= 4h" (vùng A, B, C và sơ đồ "Không bẻ góc") và "Khi L <= 2h" (vùng A, B và sơ đồ "Có bẻ góc"). Trên [PDF CHUẨN] Trang 28/57 và ảnh hinh_f_1.png ở Cột Phải chỉ còn mỗi sơ đồ cuối (vùng A, B và "Có bẻ góc"), mất nhãn "Khi L <= 2h" và toàn bộ hai sơ đồ trên ("Khi L > 4h", "Khi L <= 4h", vùng C, D và "Không bẻ góc").

### 54. 🚩 `tcvn_2737_2023` — `bang_f_1` (Bảng F.1 - Hệ số $c_{x}$ cho các vùng trên tường phẳng, hàng rào và kết cấu tương tự (xem Hình F.1))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `28` | **Tệp**: `tables/csv/bang_f_1.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_f_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột Phải (7x7) sai cấu trúc lưới nghiêm trọng so với PDF Trang 28/57 (và Raw Scan Trang 44/87): (1) Dòng 1 thân bảng lặp lại tiêu đề cột (`Hệ số đặc | Tường | A | B | C | D`) và dư 1 cột trống không tên ở bên phải; (2) 3 dòng `Thẳng` (`L/h ≤ 3`, `L/h = 5`, `L/h ≥ 10`) bị trượt lệch sang phải 1 cột (`L/h` rơi vào cột `A`, đẩy giá trị vùng `A, B, C, D` sang `B, C, D` và cột 7 vô danh); (3) Dòng `φ = 0,8` trên PDF có giá trị `1,2` ở cả 4 vùng `A, B, C, D`, nhưng Cột Phải chỉ ghi `1,2` ở cột 3 và bỏ trống 3 ô còn lại; (4) Khối `Chú thích chân bảng` bị mất hoàn toàn dòng `CHÚ THÍCH: Với các giá trị trung gian của hệ số đặc φ, có thể xác định c_x bằng nội suy tuyến tính.` (chỉ giữ lại ghi chú `1)`).

### 55. 🚩 `tcvn_2737_2023` — `bang_f_6` (Bảng F.6 - Hệ số khí động áp lực ngoài $c_{e}$ cho mái dốc bốn phía)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `35,36,37` | **Tệp**: `tables/csv/bang_f_6.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_f_6.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Lỗi trượt cột, mất dữ liệu và thiếu chú thích so với PDF Trang 35/57 (và Raw Scan Trang 55/87): (1) Dòng 1 thân bảng lặp lại tiêu đề cột (`Góc dốc... | F | G | H | I | J | K | L | M | N`) thay vì nằm ở `<thead>`; (2) Ở 8/10 dòng dữ liệu (dòng 2 của góc `5` và `15`, cả 2 dòng của góc `30` và `45`, và các góc `60`, `75`), các giá trị trùng/gộp ngang ở cột `G` và/hoặc `H` bị mất khiến toàn bộ các giá trị ở cột `I..N` bị trượt lệch sang trái 1–2 cột và bỏ trống các cột cuối `M, N` (ví dụ: dòng 2 góc `5` mất `+0,0` ở `G, H`, kéo `-0,3..-0,4` vào `G..L`; góc `60` và `75` mất `+0,7` và `+0,8` ở `G, H`); (3) Khối `Chú thích chân bảng` bị mất hoàn toàn `CHÚ THÍCH 3: Góc dốc của mặt đón gió luôn ảnh hưởng tới hệ số khí động áp lực.`. (Ngoài ra cột trái còn gắn thêm Trang 36–37 không thuộc Bảng F.6).

### 56. 🚩 `tcvn_2737_2023` — `bang_f_9` (Bảng F.9 - Hệ số $c_{e}$ cho mái che)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `40,41,42` | **Tệp**: `tables/csv/bang_f_9.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_f_9.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.99] Phát hiện 2 lỗi lưới bảng ở Cột Phải so với PDF Trang 40-41 và Raw Scan Trang 63: (1) Dòng 1 của thân bảng (<tbody>) lặp lại hàng tiêu đề con (`Loại sơ đồ | α, ° | c_{e1} | c_{e2} | c_{e3} | c_{e4}`) thay vì làm phẳng vào <thead>. (2) Dữ liệu cột `c_{e3}` và `c_{e4}` bị mất/trượt cột: hàng `I | 20` trên PDF là `1,1 | 0,0 | 0,0 | -0,4` nhưng Cột Phải mất một ô `0,0` khiến `-0,4` trượt sang `c_{e3}` và để trống `c_{e4}`; các hàng `II | 20` và `II | 30` thiếu giá trị `0,0` và `0,4` ở `c_{e4}`; các hàng sơ đồ `III` và `IV` thiếu dấu `-` ở cột `c_{e4}`.

### 57. 🚩 `tcvn_2737_2023` — `bang_f_15` (Bảng F.15 - Độ mảnh hiệu dụng $\lambda_{e}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `48` | **Tệp**: `tables/csv/bang_f_15.csv` | **Loại lỗi**: `figure_sketch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_f_15.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Thiếu 3/4 sơ đồ kỹ thuật trong thân bảng so với PDF Trang 48/57 (và Raw Scan Trang 74/87): Cột Phải chỉ giữ được sơ đồ ở cột 2 (`λ_e = λ`); cột 1 (`λ_e = λ/2`) mất sơ đồ và bị thay bằng dòng chữ sai nghĩa `Công trình tự do 2 đầu (hoặc hở 2 đầu dòng khí)`; cột 3 (`λ_e = 2λ`) và cột 4 (`λ_e = ∞`) bị trống hoàn toàn không có sơ đồ. Ngoài ra, khối `Chú thích chân bảng` bị lặp 2 lần dòng `Các ký hiệu trong Bảng F.15` kèm ký tự lỗi `**` và thêm cụm `; λ = L/b .` không có trong chú thích dưới bảng trên PDF.

### 58. 🚩 `tcvn_2737_2023` — `bang_g_1` (Bảng G.1 - Độ võng đứng giới hạn $f_{u}$ và tải trọng tương ứng để xác định độ võng đứng f)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `50,51,52,53,54` | **Tệp**: `tables/csv/bang_g_1.csv` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_g_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] (1) Cột Trái (`Trang 50,52,53,54 / 57`) bị thiếu hoàn toàn Trang 51 / 57 (nơi chứa phần thân chính của Bảng G.1 và CHÚ THÍCH 1–5) và lại lấy lẫn Trang 53–54 (thuộc Bảng G.4). (2) Trên Cột Phải, mục `3. Các bộ phận của cầu thang bộ...` bị tách/đánh số sai ở dòng thứ hai thành `4. Các bộ phận của cầu thang bộ...`, gây trùng số thứ tự `4.` với dòng cuối `4. Lanh tô, tấm tường treo phía trên lỗ cửa sổ và cửa đi (xà và xà gồ vách kính)`; đồng thời khối `Các ký hiệu trong Bảng G.1` bị lặp lại dưới mục `Ký hiệu:`.

### 59. 🚩 `tcvn_2737_2023` — `bang_g_4` (Bảng G.4 - Độ võng đứng giới hạn $f_{u}$ và tải trọng tương ứng để xác định độ võng đứng f)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `53,54,55` | **Tệp**: `tables/csv/bang_g_4.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_g_4.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Trên PDF Trang 54 (và Raw Scan Trang 82), dòng `- tải trọng di chuyển trên ray:` thuộc mục 2c chỉ là tiêu đề nhánh để trống các cột `Giá trị f_u` và `Tải trọng...` (trước hai dòng con `+ khổ hẹp` L/400 và `+ khổ rộng` L/500). Tuy nhiên ở Cột Phải, dòng `- tải trọng di chuyển trên ray:` bị điền thừa/lệch giá trị `L/350` và `Giá trị bất lợi hơn trong hai giá trị: - 0,7 lần... - tải trọng do một xe xếp tải` sao chép từ dòng `- các tải trọng di chuyển, vật liệu...` ở ngay phía trên.

### 60. 🚩 `tcvn_2737_2023` — `phu_luc_a_trong_luong_don_vi_cua_vat_lieu` (PHỤ LỤC A  (Tham khảo)  TRỌNG LƯỢNG ĐƠN VỊ CỦA VẬT LIỆU)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `57` | **Tệp**: `annexes/phu_luc_a_trong_luong_don_vi_cua_vat_lieu.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__annex_phu_luc_a_trong_luong_don_vi_cua_vat_lieu.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] [PDF CHUẨN] ở Cột Trái hiển thị nhầm Trang 57/57 (trang Mục lục cuối tài liệu) thay vì trang nội dung Phụ lục A. Khi đối chiếu qua [RAW SCAN CÔNG BÁO] Trang 34/87 (trang in 36) bên dưới thì nội dung mục A.1, Bảng A.1 (5 dòng vật liệu và giá trị 27,0; 78,5; 24,0; 25,0; 25,0) và mục A.2 ở Cột Phải khớp chính xác với bản scan (chỉ bổ sung thêm đơn vị '(kN/m^3)' sau dòng đơn vị tính). Cần sửa lại ánh xạ trang pdf_page của [PDF CHUẨN].

### 61. 🚩 `tcvn_2737_2023` — `phu_luc_b_danh_muc_can_truc_theo_nhom_che_do_lam_viec_v` (PHỤ LỤC B  (Quy định)  DANH MỤC CẦN TRỤC THEO NHÓM CHẾ ĐỘ LÀM VIỆC VÀ TẢI TRỌNG VA CHẠM CỦA CẦN TRỤC VỚI GỐI CHẶN CUỐI ĐƯỜNG RAY)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `57` | **Tệp**: `annexes/phu_luc_b_danh_muc_can_truc_theo_nhom_che_do_lam_viec_v.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__annex_phu_luc_b_danh_muc_can_truc_theo_nhom_che_do_lam_viec_v.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] [PDF CHUẨN] ở Cột Trái hiển thị nhầm Trang 57/57 (trang Mục lục) thay vì nội dung Phụ lục B; đồng thời [RAW SCAN CÔNG BÁO] chỉ hiển thị 1 trang 35/87 (trang in 37) chứa mục B.1, Bảng B.1 (12 dòng + CHÚ THÍCH khớp Cột Phải), nhưng bị thiếu trang tiếp theo chứa toàn bộ mục B.2 (B.2.1, B.2.2, công thức B.1–B.3) và Bảng B.2 nên không thể kiểm chứng phần B.2 ở Cột Phải. Lưu ý thêm ở Cột Phải: dòng 4 Bảng B.2 gộp 2 mức 'Có móc mềm / Có móc cứng' (250 / 500) vào chung 1 hàng và mục B.2.1 các dòng '+ 0,1', '+ 0,2', '+ 0', '+ 1,0' đang render dấu '+' thành bullet list.

### 62. 🚩 `tcvn_2737_2023` — `phu_luc_c_phuong_phap_xac_dinh_moc_chuan` (PHỤ LỤC C  (Quy định)  PHƯƠNG PHÁP XÁC ĐỊNH MỐC CHUẨN)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `57` | **Tệp**: `annexes/phu_luc_c_phuong_phap_xac_dinh_moc_chuan.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__annex_phu_luc_c_phuong_phap_xac_dinh_moc_chuan.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] [PDF CHUẨN] ở Cột Trái hiển thị nhầm Trang 57/57 (trang Mục lục) thay vì trang nội dung Phụ lục C. Khi đối chiếu qua [RAW SCAN CÔNG BÁO] Trang 38/87 (trang in 40) bên dưới thì nội dung mục C.1 (a, b, c), hai sơ đồ Hình C.1a/C.1b sắc nét và hai đoạn CHÚ THÍCH kèm công thức z_0 = H(2-i)/1,7 ở Cột Phải khớp 100% với bản scan. Cần sửa lại ánh xạ trang pdf_page của [PDF CHUẨN].

### 63. 🚩 `tcvn_5575_2024` — `muc-1` (1  PHẠM VI ÁP DỤNG)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `4` | **Tệp**: `tcvn_5575_2024.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__clause_muc-1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Cột Trái chỉ hiển thị Trang 4/177 bắt đầu từ giữa đoạn 3 ('công trình thủy công), kết cấu nhà và công trình đặc thù...'), bị thiếu hoàn toàn Trang 3/177 nơi chứa tiêu đề '1 Phạm vi áp dụng', đoạn 1, đoạn 2 và nửa đầu đoạn 3; do đó chỉ đối chiếu được 5 dòng cuối đoạn 3 trên Trang 4/177, không đủ trang gốc để kiểm chứng phần đầu Mục 1 ở Cột Phải.

### 64. 🚩 `tcvn_5575_2024` — `FIG_1` (Các sơ đồ hệ kết cấu thép)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `10` | **Tệp**: `figures/images/hinh_1.png` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__figure_FIG_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Trang PDF đối chiếu bên trái là Trang 10 / 177 chỉ chứa danh mục ký hiệu (từ λ̄ đến ψ) và mục 4.1.1 - 4.1.2, hoàn toàn không có Hình 1 (Các sơ đồ hệ kết cấu thép) như hiển thị ở Cột Phải; sai ánh xạ trang PDF gốc nên không thể đối chiếu trực tiếp hình trên trang 10.

### 65. 🚩 `tcvn_5575_2024` — `bang_07` (Bảng 7 - Các hệ số α và β)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `19,20,21` | **Tệp**: `tables/csv/bang_07.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_07.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.97] Trang 19 PDF: hàng tiêu đề phụ `α` và `β` dưới `Giá trị` bị đẩy xuống làm nội dung hàng `a` trong thân bảng (`a | [hình] | α | β`, trong khi trên PDF hai ô giá trị của hàng `a` đang để trống), đồng thời tiêu đề bảng lặp hai cột `Giá trị | Giá trị` thay vì làm phẳng thành `Giá trị — α | Giá trị — β`. Phần CHÚ THÍCH 1–2 ở Trang 20 khớp đầy đủ.

### 66. 🚩 `tcvn_5575_2024` — `FIG_5` (Các sơ đồ hệ thanh bụng của cấu kiện tiết diện rỗng)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `21` | **Tệp**: `figures/images/hinh_5.png` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__figure_FIG_5.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.97] Sai ánh xạ trang PDF đối chiếu: Cột Trái là Trang 21 / 177 chỉ chứa Bảng 8, Các ký hiệu và CHÚ THÍCH của Bảng 8, không chứa Hình 5. Hình 5 — Các sơ đồ hệ thanh bụng của cấu kiện tiết diện rỗng thực tế nằm ở đầu Trang 22 / 177 của PDF chuẩn.

### 67. 🚩 `tcvn_5575_2024` — `bang_22` (Bảng 22 - Các hệ số α và β)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `46,47,48` | **Tệp**: `tables/csv/bang_22.csv` | **Loại lỗi**: `katex_math`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_22.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.97] Trang 46 PDF: tại hàng 4 cột 6 (`Giá trị các hệ số — \beta khi — \bar{\lambda}_y > 3,14`), Cột Phải bị rò thẻ HTML thô `<br>` hiển thị nguyên văn ngay trước biểu thức thứ hai (`<br>\beta = 1 khi \frac{I_2}{I_1} < 0,5`). Các hàng 1–3 forward-fill và phần `Các ký hiệu trong Bảng 22` còn lại khớp PDF.

### 68. 🚩 `tcvn_5575_2024` — `bang_23` (Bảng 23 - Độ mảnh quy ước giới hạn của bản bụng cấu kiện chịu nén lệch tâm (hoặc nén uốn) $\lambda _{uw}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `49,50,51,52` | **Tệp**: `tables/csv/bang_23.csv` | **Loại lỗi**: `katex_math`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_23.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Sai lệch ký hiệu và công thức toán học trong khối Chú thích chân bảng (so với trang 50 PDF): (1) PDF ghi "cφ_y là hệ số, được xác định theo Bảng 18 phụ thuộc vào α", nhưng Cột Phải hiển thị sai thành "Ccr là hệ số..."; (2) PDF ghi công thức β và cụm "đối với tiết diện hộp τ = V / (2 t_w h_w), b_f là chiều rộng cánh của tiết diện chữ T", nhưng Cột Phải hiển thị sai thành "β = 0,15 I_f/(t_w h_w^3)" và "χ = 1/(2 t_w h_w) là chiều rộng cánh của tiết diện chữ T" (biến τ thành χ và làm mất biến b_f); (3) Các ký hiệu độ mảnh quy ước có gạch ngang trên đầu (\bar{λ}_x, \bar{λ}_uw, \bar{λ}) trong phần ký hiệu và CHÚ THÍCH 1-4 bị mất dấu gạch ngang thành λ_x, λ_uw, λ.

### 69. 🚩 `tcvn_5575_2024` — `bang_24` (Bảng 24 - Độ mảnh quy ước giới hạn của phần vươn cánh $\lambda _{uf}$ hoặc bản cánh $\lambda _{uf,1}$ của cấu kiện chịu nén lệch tâm (hoặc nén uốn))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `51,52,53` | **Tệp**: `tables/csv/bang_24.csv` | **Loại lỗi**: `katex_math`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_24.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Rò rỉ mã HTML và sai công thức ở trang 51 PDF: Dòng 2 cột 4 (công thức 132), PDF ghi "\bar{λ}_{uf,1} = \bar{λ}_{ufc} - 0,01(5,3 + 1,3 \bar{λ}_x)m_x (132)", nhưng Cột Phải hiển thị thô "1<sub>uf,1</sub> = λ_{uf} - 0,01(5,3 + 1,3 λ_x)m_x (132)" (biến \bar{λ} thành số 1 kèm thẻ <sub> thô, đồng thời thiếu chữ c ở \bar{λ}_{ufc}). Ngoài ra, toàn bộ ký hiệu \bar{λ} trong tiêu đề cột 4, các công thức (131)-(134) và Chú thích chân bảng đều bị mất dấu gạch ngang trên đầu (\bar).

### 70. 🚩 `tcvn_5575_2024` — `bang_32` (Bảng 32 - Hệ số chiều dài tính toán µ của cột tiết diện không đổi trong mặt phẳng khung với tải trọng tác dụng như nhau vào các nút nằm trên cùng một mức cao độ)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `57,58,59,60,61` | **Tệp**: `tables/csv/bang_32.csv` | **Loại lỗi**: `katex_math`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_32.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Phát hiện nhiều lỗi đồng thời: (1) katex_math: Tại trang 59 PDF mục "2. Khung không tự do" → "Tầng dưới cùng", PDF ghi Hệ số p là "p_1 + p_2" nhưng Cột Phải ghi sai thành "p_2 + p_2"; tại hàng cuối "Các trường hợp riêng" của mục 2 (trang 59 PDF) và cuối mục 1, ký hiệu vô cực "∞" trên PDF bị biến thành dấu "=" ở Cột Phải; công thức (142) bị dư dấu ngoặc đóng trong mẫu số "\sqrt{0,68p(p + 0,79) + 0,98) + 0,1n}". (2) table_grid: Các nhãn phân tầng ("Tầng trên cùng", "Tầng giữa", "Tầng dưới cùng", "Các trường hợp riêng") bị tách thành dòng riêng nhét vào cột "Hệ số p" (để trống cột "Hệ số - n") và lặp lại sơ đồ khung/công thức; tiêu đề cột 3 bị thừa dấu gạch "Hệ số - n". (3) clause_slice: Cột PDF bên trái thiếu trang 58 (nơi chứa phần "1. Khung tự do" của Bảng 32), nhảy từ trang 57 sang 59-61.

### 71. 🚩 `tcvn_5575_2024` — `phu_luc_a_nhom_ket_cau_thep_theo_cong_nang_su_dung_dieu` (Nhóm kết cấu thép theo công năng sử dụng, điều kiện làm việc và sự có mặt của liên kết hàn)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `103,104,105,106,107` | **Tệp**: `annexes/phu_luc_a_nhom_ket_cau_thep_theo_cong_nang_su_dung_dieu.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__annex_phu_luc_a_nhom_ket_cau_thep_theo_cong_nang_su_dung_dieu.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.92] Cột Trái (`Trang 103,105,106,107 / 177`) bị thiếu Trang 104 / 177 (chứa phần tiếp theo của Nhóm 3, toàn bộ Nhóm 4, chú thích 1), 2) và CHÚ THÍCH 1, 2 của Bảng A.1) và ghép nhầm Trang 105–107 (thuộc Phụ lục B) vào làm trang đối chiếu cho Phụ lục A, khiến không thể đối chiếu nửa cuối Phụ lục A trực tiếp trên thẻ này.

### 72. 🚩 `tcvn_5575_2024` — `phu_luc_b_vat_lieu_dung_cho_ket_cau_thep` (Vật liệu dùng cho kết cấu thép)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `104,105` | **Tệp**: `annexes/phu_luc_b_vat_lieu_dung_cho_ket_cau_thep.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__annex_phu_luc_b_vat_lieu_dung_cho_ket_cau_thep.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.96] (1) Cột Trái chỉ hiển thị `Trang 104,105 / 177`, thiếu các trang 106–109 của Phụ lục B (nơi chứa Bảng B.4 đến Bảng B.10+). (2) Cột Phải bị cắt cụt phần cuối của Phụ lục B: `Bảng B.9` dừng đột ngột ở dòng `HSWS 520B, HSWS 520C`, bị mất các dòng `AWS 570, USWS 570`, `ISWS 570, HSWS 570`, các chú thích `1) 2) 3)`, `CHÚ THÍCH` cuối Bảng B.9 và toàn bộ `Bảng B.10` trở đi.

### 73. 🚩 `tcvn_5575_2024` — `phu_luc_d_cac_he_so_de_tinh_toan_on_dinh_cac_cau_kien_c` (Các hệ số để tính toán ổn định các cấu kiện chịu nén đúng tâm và nén lệch tâm)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `111,112,113,114,115,116,117,118,119,120,121,122,123` | **Tệp**: `annexes/phu_luc_d_cac_he_so_de_tinh_toan_on_dinh_cac_cau_kien_c.md` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__annex_phu_luc_d_cac_he_so_de_tinh_toan_on_dinh_cac_cau_kien_c.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột Phải mắc nhiều lỗi nghiêm trọng: (1) Bảng D.4 (tiếp theo) bị vỡ cấu trúc hoàn toàn thành chuỗi Markdown thô '| T_ef | Giá trị φ_e ... |---|---|...' không render thành bảng; (2) Bảng D.2 có công thức bị cụt biến ở hàng 3 cột 4-5 ('0,75 + 0,02') và hàng 6-7; (3) Cột Phải chỉ bóc tách đến hết Bảng D.4 (kết thúc), thiếu toàn bộ mục D.5 đến D.8 (trong khi Cột Trái Trang 117/177 có D.8.2, D.8.3), đồng thời Cột Trái thiếu các trang 112-116 và hiển thị lẫn Trang 122, 123 của Phụ lục F.

### 74. 🚩 `tcvn_5575_2024` — `bang_d_2` (Bảng D.2 - Hệ số ảnh hưởng của hình dạng tiết diện η)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `112,113` | **Tệp**: `tables/csv/bang_d_2.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_d_2.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Bảng D.2 trên PDF (trang 112-113) chỉ có 7 cột (3 cột đầu + 4 cột giá trị η), nhưng Cột Phải bị dư thành 8 cột (21x8): tiêu đề cột 6 và cột 7 bị nhân đôi giống hệt nhau ("Giá trị η khi — λ̄ > 5 — 0,1 ≤ m ≤ 5"), cột 8 thừa dấu gạch đầu ("— λ̄ > 5 — 5 < m ≤ 20"). Do dư cột nên ở các dòng 10 và 11 (trang 113 PDF), giá trị của cột "5 < m ≤ 20" (1,6; 1,8; 1,65; 2,4) bị điền trùng lặp vào cả cột 7 (đang mang tiêu đề "0,1 ≤ m ≤ 5") và cột 8.

### 75. 🚩 `tcvn_5575_2024` — `bang_d_6` (Bảng D.6 - Các hệ số ω, α, β)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `118,119,120,121` | **Tệp**: `tables/csv/bang_d_6.csv` | **Loại lỗi**: `katex_math`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_d_6.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Sai dấu toán học trong thân bảng và trùng lặp/nhiễu chú thích chân bảng tại trang 118 PDF: (1) Trong bảng, dòng 4 cột α PDF ghi "4(3 - η) / ((2 + η)(6 + η))" nhưng Cột Phải đổi dấu thành "4(3 + η) / ..."; dòng 5 cột ω PDF ghi "η_1(3η_1 - 2) / (6η_1 + η)^2" nhưng Cột Phải đổi thành "η_1(3η_1 + 2) / ..."; dòng 5 cột α PDF ghi "4η_1(3η_1 - 1) / ((2η_1 - 1)(6η_1 + 1))" nhưng Cột Phải đổi thành "4η_1(3η_1 + 1) / ...". (2) Khối Chú thích chân bảng bị lặp 2 lần cùng đoạn "Các ký hiệu trong Bảng D.6: I_1 và I_2..." và chèn hai công thức mâu thuẫn cho η ("bt_w / (h t_f)" ở gạch đầu dòng 1 vs "b_1 t_1 / (b t_w)" ở gạch đầu dòng 2) vốn không xuất hiện trong chú thích dưới Bảng D.6 trên trang 118 PDF.

### 76. 🚩 `tcvn_5575_2024` — `phu_luc_e_cac_he_so_de_tinh_toan_do_ben_cau_kien_co_ke` (Các hệ số để tính toán độ bền cấu kiện có kể đến sự phát triển biến dạng dẻo)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `119,120,121,122,123,124,125,126,127` | **Tệp**: `annexes/phu_luc_e_cac_he_so_de_tinh_toan_do_ben_cau_kien_co_ke.md` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__annex_phu_luc_e_cac_he_so_de_tinh_toan_do_ben_cau_kien_co_ke.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột Phải mắc lỗi bảng biểu: (1) Tại Bảng E.2, toàn bộ hàng dữ liệu α_1 (0,048; 0,055; 0,063; ...; 0,125) bị nuốt lên hàng tiêu đề cột (thead) và gộp sai 0,048 vào cột 'Bản', làm các cột giá trị bị trượt lệch 1 cột so với tiêu đề b/a; (2) Tại Bảng E.1 hàng 3 (loại tiết diện 3), PDF Trang 119 cột A_f/A_w chỉ có 3 giá trị (0,25; 1,0; 2,0) nhưng Cột Phải ghi 4 giá trị (thừa 0,5) gây lệch với 3 giá trị của c_x và c_y. Ngoài ra Cột Trái thiếu Trang 120 (chứa cuối E.1 và E.2) và lẫn Trang 123, 126, 127 của Phụ lục F, G.

### 77. 🚩 `tcvn_5575_2024` — `phu_luc_f_he_so_on_dinh_khi_uon_b` (Hệ số ổn định khi uốn φb)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `120,121,122,123,124,125,126,127` | **Tệp**: `annexes/phu_luc_f_he_so_on_dinh_khi_uon_b.md` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__annex_phu_luc_f_he_so_on_dinh_khi_uon_b.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Tại Cột Phải, Bảng F.1 - Hệ số ψ cho dầm tiết diện chữ I có hai trục đối xứng bị vỡ cấu trúc và trượt lệch cột: xuất hiện tiêu đề cột lạ 'C', 'D' và cột mồ côi 'col_9'; các giá trị số ở cột biểu đồ bị xé vào các cột 'C', 'D' và 'Cánh được chất tải', đẩy toàn bộ cột 'Cánh được chất tải' và các cột 'Giá trị ψ khi 4 ≤ α ≤ 40', 'α > 40' bị lệch sang phải 2 cột. Ngoài ra Cột Trái thiếu các trang 121-123 của Phụ lục F và hiển thị lẫn Trang 126, 127 của Phụ lục G.

### 78. 🚩 `tcvn_5575_2024` — `bang_f_1` (Bảng F.1 - Hệ số Ψ cho dầm tiết diện chữ I có hai trục đối xứng)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `122,123` | **Tệp**: `tables/csv/bang_f_1.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_f_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Bảng F.1 trên PDF (trang 122-123) chỉ có 8 cột, nhưng Cột Phải bị dư cột mồ côi "col_9" (15x9) và gây trượt lệch/lỗi công thức: (1) Ở dòng 10 (mục 2, trang 122 PDF), PDF ghi cột 7 (≥ 0,1; ≤ 40) là "2,25 + 0,07α" và cột 8 (> 40; ≤ 400) là "3,6 + 0,04α - 3,5·10⁻⁵ α²", nhưng Cột Phải điền lặp công thức cụt "2,25 + 0,07+" (mất biến α, dư dấu +) vào cả cột 7 và cột 8, đồng thời đẩy giá trị "3,6 + 0,04α - 3,5·10⁻⁵ α²" sang cột mồ côi col_9; (2) Ở các dòng 11-15 (mục 3, trang 123 PDF), các giá trị 1,75Ψ₁, 1,14Ψ₁, 1,60Ψ₁, 1,30Ψ₁ cũng bị nhân lặp sang col_9.

### 79. 🚩 `tcvn_5575_2024` — `bang_g_8` (Bảng G.8 - Các hệ số $C_{m}$ và $C_{n}$ của cột khung)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `130` | **Tệp**: `tables/csv/bang_g_8.csv` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_g_8.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Cột Trái chỉ hiển thị Trang 130/177 (mới có 7 dòng đầu của Bảng G.8), bị thiếu Trang 131 nơi chứa 3 dòng cuối (hàng 8-10 tương ứng (G.8), (G.11), (G.10) ở Cột Phải). Ngoài ra, tại Trang 130 hàng 7 ((G.9)), PDF in mẫu số là "LL_2" trong khi Cột Phải hiển thị "L_1 L_2".

### 80. 🚩 `tcvn_5575_2024` — `bang_h` (Bảng H - 1 (tiếp theo))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `132,133,134` | **Tệp**: `tables/csv/bang_h.csv` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_h.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Tiêu đề Cột Phải là "Bảng H - 1 (tiếp theo)" (bản trích trùng lặp với table::bang_h_1 cho cùng Bảng H.1 từ mục 1 đến 21), và Cột Trái chỉ hiển thị Trang 132-134/177, bị thiếu Trang 135 nơi chứa phần cuối bảng (mục 19d, 20, 21 và dòng "CHÚ THÍCH: Nhóm cấu kiện xem Bảng 37.").

### 81. 🚩 `tcvn_5575_2024` — `bang_h_1` (Bảng H.1 - Nhóm cấu kiện và liên kết kết cấu khi tính toán chịu mỏi)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `132,133,134` | **Tệp**: `tables/csv/bang_h_1.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_h_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Cột Phải bị mất hoàn toàn khối "Chú thích chân bảng (footnotes): CHÚ THÍCH: Nhóm cấu kiện xem Bảng 37." (trong khi bản trùng lặp table::bang_h có dòng này). Đồng thời Cột Trái chỉ hiển thị Trang 132-134/177, thiếu Trang 135 chứa phần cuối bảng (mục 19d, 20, 21 và chú thích).

### 82. 🚩 `tcvn_5575_2024` — `bang_m_3` (Bảng M.3 - Tính chất cơ học của thép cán tấm, cán dải rộng đa năng và phôi làm định hình uốn theo GOST 27772-2021)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `172,173,174,175` | **Tệp**: `tables/csv/bang_m_3.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_m_3.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.92] Trên PDF Trang 172, tiêu đề cột 2 của Bảng M.3 chỉ là "Chiều dày tiết diện, mm" (ô tiêu đề phụ bên dưới để trống, chữ "nhỏ nhất" chỉ thuộc các cột 3-5), nhưng Cột Phải ghép sai thành "Chiều dày tiết diện, mm — nhỏ nhất". Các số liệu cơ tính và CHÚ THÍCH 1, 2 ở Trang 172-173 khớp đúng (dòng C390 > 100; <= 160 ghi "51 ÷670" khớp nguyên văn lỗi in trên PDF Trang 173).

### 83. 🚩 `thong_tu_03_2024_tt_bkhdt` — `dieu-1` (Điều 1. Phạm vi điều chỉnh)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `1` | **Tệp**: `thong_tu_03_2024_tt_bkhdt.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__clause_dieu-1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.99] Trên PDF Trang 1/257, Điều 1. Phạm vi điều chỉnh có đoạn dẫn kết thúc bằng "gồm:" và 3 khoản (1. Mẫu Thông báo mời quan tâm, Hồ sơ mời quan tâm.; 2. Mẫu Hồ sơ mời thầu một giai đoạn một túi hồ sơ.; 3. Mẫu Hồ sơ mời thầu một giai đoạn hai túi hồ sơ.). Cột Phải (L27..L30) bị cắt cụt ngay sau chữ "gồm:", làm mất toàn bộ 3 khoản này.

### 84. 🚩 `thong_tu_03_2024_tt_bkhdt` — `phu_luc_i_mau_06_kinh_nghiem_thuc_hien_du_an_tuong_tu` (KINH NGHIỆM THỰC HIỆN DỰ ÁN TƯƠNG TỰ)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70` | **Tệp**: `templates/phu_luc_i/mau_06_kinh_nghiem_thuc_hien_du_an_tuong_tu.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__template_phu_luc_i_mau_06_kinh_nghiem_thuc_hien_du_an_tuong_tu.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.97] Lỗi ranh giới cắt mục (clause_slice): (1) Cột Phải của Mẫu số 06 sau phần Ghi chú (1)-(3) bị cắt dính luôn sang mục khác là 'PHẦN 2. YÊU CẦU THỰC HIỆN DỰ ÁN' (mục 1-9). (2) Cột Trái đối chiếu chỉ có Trang 47 (đầu Mẫu số 06), thiếu Trang 48 (phần tiếp theo của Mẫu số 06) và kéo nhầm Trang 59 (Mục 11 Đơn dự thầu), Trang 69 (Mục 27 Xác định tính đáp ứng của HSDT), Trang 70 (Mục 28 Mở thầu).

### 85. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_10` (Bảng 10 (CHƯƠNG I. CHỈ DẪN NHÀ ĐẦU TƯ))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `55,56,57,58,59,60,61,62,63` | **Tệp**: `tables/csv/bang_10.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_10.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.96] Trên PDF Trang 55/257 (Công báo tr. 56), Bảng 10 (Chương I. Chỉ dẫn nhà đầu tư) là bảng bố cục 2 cột không có dòng tiêu đề cột; mục '1. Nội dung lựa chọn nhà đầu tư' | '1.1... 1.4...' là dòng dữ liệu đầu tiên của thân bảng. Tuy nhiên ở Cột Phải, toàn bộ dòng mục 1 này bị đẩy lên làm tiêu đề cột (<thead>), khiến thân bảng (<tbody>) bắt đầu trực tiếp từ mục '2. Hành vi bị cấm trong đấu thầu'.

### 86. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_11` (Bảng 11 (CHƯƠNG II. BẢNG DỮ LIỆU))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `83,84,85,86,87,88,89,90` | **Tệp**: `tables/csv/bang_11.csv` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_11.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Sai trang PDF đối chiếu cho bang_11: Cột Trái hiển thị Trang 83, 87, 89, 90 / 257 (Công báo tr. 84, 88, 90, 91 — trùng hoàn toàn với bộ trang của table::bang_18). Thực tế bang_11 và bang_18 là 2 bảng khác nhau thuộc 2 mẫu HSMT khác nhau (ví dụ bang_11 ở CĐNDT 39.1 dẫn chiếu 'Mẫu số 14 Phần 3' và CĐNDT 1.4 không có '___' sau 'Tổng vốn đầu tư của dự án:', còn bang_18 ở CĐNDT 39.1 dẫn chiếu 'Mẫu số 16 Phần 3' khớp chuỗi Chương I bang_17 trang 55-82); ngoài ra trang PDF cuối hiển thị (tr. 91) mới dừng ở CĐNDT 17.4, thiếu các trang chứa CĐNDT 29.2 đến 42.2.

### 87. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_01_3` (Bảng số 01 — TIÊU CHUẨN ĐÁNH GIÁ VỀ NĂNG LỰC, KINH NGHIỆM)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `100,101,102,103,104` | **Tệp**: `tables/csv/bang_01_3.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_01_3.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.97] Phát hiện 2 lỗi mất dữ liệu: (1) Trên PDF Trang 100/257 (Công báo tr. 6), dòng 1.1 'Vốn chủ sở hữu(2)' ở cột cuối 'Tài liệu cần nộp' ghi rõ 'Mẫu số 06', nhưng ô tương ứng ở Cột Phải bị bỏ trống hoàn toàn; (2) Ở đáy Cột Phải, mục 'Chú thích chân bảng (footnotes):' chỉ có dòng '• Ghi chú:' và bị rơi mất toàn bộ nội dung các chú thích đánh số (1)–(12) được tham chiếu trong bảng (đồng thời bộ trang PDF đối chiếu 100,102,103,104 mới dừng ở giữa mục 2.1, thiếu trang 101 và các trang cuối bảng).

### 88. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_01_4` (Bảng số 01 — TIÊU CHUẨN ĐÁNH GIÁ VỀ NĂNG LỰC, KINH NGHIỆM)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `100,101,102,103,104` | **Tệp**: `tables/csv/bang_01_4.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_01_4.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.97] Lặp lại lỗi mất dữ liệu như bang_01_3 và nghi vấn trùng lặp/lệch trang neo PDF: (1) Trên PDF Trang 100/257, dòng 1.1 cột 'Tài liệu cần nộp' ghi 'Mẫu số 06' nhưng Cột Phải để trống; (2) Mục 'Chú thích chân bảng (footnotes):' ở đáy Cột Phải chỉ còn '• Ghi chú:' và bị mất toàn bộ nội dung chú thích (1)–(12); (3) Thẻ bang_01_4 có nội dung y hệt bang_01_3 và đều gắn cùng bộ trang PDF 100,102,103,104/257 thay vì trang của Mẫu tương ứng phía sau.

### 89. 🚩 `thong_tu_36_2026_tt_bxd` — `bang_01` (Bảng 01 (Điều 16. Hiệu lực thi hành))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `1,2,3,4` | **Tệp**: `tables/csv/bang_01.csv` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__table_bang_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Trang PDF đính kèm bên trái (Trang 1,2,3,4 / 104) chỉ chứa phần mở đầu Thông tư (Điều 1–4), hoàn toàn không chứa bảng danh mục Phụ lục thuộc Điều 16 ở cuối văn bản. Đồng thời ở Cột Phải (table_grid), dòng `Phụ lục I | Phương pháp xác định sơ bộ tổng mức đầu tư xây dựng, tổng mức đầu tư xây dựng` bị đẩy lên làm tiêu đề cột `<thead>`, khiến bảng chỉ còn 7 dòng dữ liệu (Phụ lục II–VIII).

### 90. 🚩 `thong_tu_36_2026_tt_bxd` — `phu_luc_i_phuong_phap_xac_dinh_so_bo_tong_muc_dau_tu` (PHƯƠNG PHÁP XÁC ĐỊNH SƠ BỘ TỔNG MỨC ĐẦU TƯ XÂY DỰNG, TỔNG MỨC ĐẦU TƯ XÂY DỰNG)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61` | **Tệp**: `annexes/phu_luc_i_phuong_phap_xac_dinh_so_bo_tong_muc_dau_tu.md` | **Loại lỗi**: `katex_math`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__annex_phu_luc_i_phuong_phap_xac_dinh_so_bo_tong_muc_dau_tu.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Lỗi công thức/ký hiệu toán học (katex_math) kết hợp sai trang PDF đối chiếu (clause_slice): (1) Ở Cột Phải, nhiều dòng giải thích 'Trong đó:' bị mất ký hiệu biến trước dấu ':' hoặc rơi ký hiệu thành dòng mồ côi: sau công thức (1.1) thừa dòng ký hiệu rời dưới mục G_DP^SB; sau công thức (1.2) toàn bộ 8 gạch đầu dòng bị mất ký hiệu biến trước dấu ':'; sau công thức (1.3) các gạch đầu dòng mất ký hiệu biến trước dấu ':'; mục I.2.4 bị cụt công thức rời ở cuối; sau công thức (1.6) gạch đầu dòng cuối mất ký hiệu C_{CT-ĐB} trước dấu ':' và rơi ký hiệu này xuống thành dòng riêng. (2) Cột Trái chỉ có Trang 16 đúng đầu Phụ lục I, còn Trang 39 (Mục 2 Phụ lục II) và Trang 60-61 (Mục 2.2.3 & Bảng 4.2 Phụ lục IV) là trang của phụ lục khác, thiếu các trang sau của Phụ lục I.

### 91. 🚩 `thong_tu_36_2026_tt_bxd` — `bang_03` (Bảng 03 (PHỤ LỤC I))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `20` | **Tệp**: `tables/csv/bang_03.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__table_bang_03.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.99] Cột Phải (`0x2`) bóc tách nhầm khối chữ ký bố cục không viền ở dưới Bảng 1.1 trên Trang 20 / 104 (`NGƯỜI LẬP (Ký, họ tên)` | `NGƯỜI CHỦ TRÌ (Ký, họ tên)`) thành một bảng dữ liệu rỗng chỉ có tiêu đề và 0 dòng dữ liệu.

### 92. 🚩 `thong_tu_36_2026_tt_bxd` — `bang_02` (Bảng 02 (PHỤ LỤC I))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `28,29,30,31` | **Tệp**: `tables/csv/bang_02.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__table_bang_02.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột `KÝ HIỆU` [6] của các dòng 1–7 trong bảng Cột Phải bị trống hoàn toàn (mất toàn bộ ký hiệu `G^{SB}_{...}`), riêng dòng `TỔNG CỘNG` còn `VSB` nhưng mất định dạng chỉ số trên `SB`. Ngoài ra, trang PDF đối chiếu bên trái (Trang 28,29,30,31 / 104) là Bảng 1.2 (`V_{TM}`) và Phụ lục II (`Bảng 2.1`), không phải trang chứa Bảng 1.1 (`V^{SB}`) của bảng này.

### 93. 🚩 `thong_tu_36_2026_tt_bxd` — `phu_luc_ii_phuong_phap_xac_dinh_du_toan_xay_dung` (PHƯƠNG PHÁP XÁC ĐỊNH DỰ TOÁN XÂY DỰNG)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74` | **Tệp**: `annexes/phu_luc_ii_phuong_phap_xac_dinh_du_toan_xay_dung.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__annex_phu_luc_ii_phuong_phap_xac_dinh_du_toan_xay_dung.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.95] Lỗi trang PDF đối chiếu (clause_slice) và lỗi ký hiệu công thức (katex_math): (1) Cột Trái chỉ có Trang 30 đúng đầu Phụ lục II, còn Trang 52 (Bảng 3.7 Phụ lục III), Trang 73 (Bảng 6.2 Phụ lục VI), Trang 74 (Phụ lục VII) thuộc các phụ lục khác, thiếu toàn bộ các trang tiếp theo của Phụ lục II để đối chiếu Bảng 2.1 phần cuối và Bảng 2.2–2.5. (2) Ở Cột Phải mục 6 (công thức 2.8), dòng giải thích đầu tiên dưới G_{DP1} bị khuyết ký hiệu biến trước dấu ':' (chỉ còn ': giá trị dự toán xây dựng công trình trước chi phí dự phòng;') và ký hiệu G_{TDP} bị rơi thành dòng rời bên dưới; công thức (2.4) để text thường 'Mi = Gg + Ck + Cbq + T (2.4)'.

### 94. 🚩 `thong_tu_36_2026_tt_bxd` — `phu_luc_iii_phuong_phap_xac_dinh_chi_phi_xay_dung` (PHƯƠNG PHÁP XÁC ĐỊNH CHI PHÍ XÂY DỰNG)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74` | **Tệp**: `annexes/phu_luc_iii_phuong_phap_xac_dinh_chi_phi_xay_dung.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__annex_phu_luc_iii_phuong_phap_xac_dinh_chi_phi_xay_dung.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.96] Lỗi trang PDF đối chiếu (clause_slice): Cột Trái chỉ có Trang 45 là trang đầu Phụ lục III (đến hết Bảng 3.1), còn Trang 60 (Mục 2.2.3 & Bảng 4.2 Phụ lục IV), Trang 73 (Bảng 6.2 Phụ lục VI), Trang 74 (Phụ lục VII) thuộc các phụ lục khác, thiếu toàn bộ các trang tiếp theo của Phụ lục III để đối chiếu mục 2, 3, 4 và các Bảng 3.2–3.6 ở Cột Phải. Ngoài ra tại Bảng 3.1 (Trang 45), hàng '....' giữa mục 2.2 và 3 trên PDF bị để trống hoàn toàn ở Cột Phải và phần ký tên dưới bảng thiếu '(Ký, họ tên)'.

### 95. 🚩 `thong_tu_36_2026_tt_bxd` — `bang_27` (Bảng 27 (PHỤ LỤC III))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `53,54,55,56,57` | **Tệp**: `tables/csv/bang_27.csv` | **Loại lỗi**: `katex_math`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__table_bang_27.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.99] Đối chiếu với Bảng 3.8 (Tổng hợp dự toán chi phí xây dựng) trên Trang 53 / 104: cột `CÁCH TÍNH` ở 3 dòng `1. Chi phí vật liệu`, `2. Chi phí nhân công` và `3. Chi phí máy và thiết bị thi công` bị rớt mất hoàn toàn 3 công thức tổng $\\sum_{i=1}^{n} Q_i \\times D_i^{vl}$, $\\sum_{i=1}^{n} Q_i \\times D_i^{nc} \\times K_{nc}$ và $\\sum_{i=1}^{n} Q_i \\times D_i^{m} \\times K_m$ (Cột Phải để trống hoàn toàn cả 3 ô này).

### 96. 🚩 `thong_tu_36_2026_tt_bxd` — `phu_luc_iv_phuong_phap_xac_dinh_gia_cong_tac_xay_dung` (PHƯƠNG PHÁP XÁC ĐỊNH GIÁ CÔNG TÁC XÂY DỰNG VÀ GIÁ NHÓM CÔNG TÁC XÂY DỰNG)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84` | **Tệp**: `annexes/phu_luc_iv_phuong_phap_xac_dinh_gia_cong_tac_xay_dung.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__annex_phu_luc_iv_phuong_phap_xac_dinh_gia_cong_tac_xay_dung.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Ánh xạ trang PDF bên cột trái bị sai và lẫn sang mục khác: chỉ có Trang 57/104 là phần đầu Phụ lục IV (đến công thức 4.1), còn Trang 71/104 là nội dung Phụ lục VI (mục 5 và mục III thuê tư vấn nước ngoài) và Trang 83–84/104 là Mẫu số 01 (Báo cáo kết quả thẩm tra tổng mức đầu tư xây dựng). Thiếu các trang tiếp theo của Phụ lục IV (chứa mục 2.2.1.2, Bảng 4.1, 2.2.2, 2.2.3, Bảng 4.2, mục 3 và Bảng 4.3) nên không thể đối chiếu phần thân sau của Cột Phải.

### 97. 🚩 `thong_tu_36_2026_tt_bxd` — `phu_luc_v_phuong_phap_xac_dinh_du_toan_chi_phi_khao` (PHƯƠNG PHÁP XÁC ĐỊNH DỰ TOÁN CHI PHÍ KHẢO SÁT XÂY DỰNG VÀ CHI PHÍ THÍ NGHIỆM CHUYÊN NGÀNH XÂY DỰNG)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `64,65,66,67,68,69,70,71,72,73,74,75,76` | **Tệp**: `annexes/phu_luc_v_phuong_phap_xac_dinh_du_toan_chi_phi_khao.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__annex_phu_luc_v_phuong_phap_xac_dinh_du_toan_chi_phi_khao.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Ánh xạ trang PDF bên cột trái bị sai và lẫn sang mục khác: chỉ có Trang 64/104 là phần đầu Phụ lục V (mục I, 1.1, 1.2), còn Trang 70/104 thuộc Phụ lục VI (mục 2–4 và Bảng 6.1), Trang 75/104 là chú thích bảng công bố giá, và Trang 76/104 là Mẫu số 02 (Công bố giá nhân công xây dựng); thiếu các trang tiếp theo của Phụ lục V (Bảng 5.1–5.4, mục II, III). Ngoài ra ở Cột Phải mục 1.1 (Trang 64), phần giải thích biến dưới công thức (5.2) bị tách rời dòng ký hiệu 'D_j^{vl}, D_j^{nc}, D_j^{mks}:' xuống dưới dòng '- chi phí vật liệu, nhân công, máy và thiết bị thi công...', và ký hiệu số hạng đầu trong công thức (5.2) hiển thị là D_j^T thay vì D_j^{vl} như dòng chú giải bên dưới.

### 98. 🚩 `thong_tu_36_2026_tt_bxd` — `phu_luc_vi_phuong_phap_xac_dinh_du_toan_chi_phi_tu_van` (PHƯƠNG PHÁP XÁC ĐỊNH DỰ TOÁN CHI PHÍ TƯ VẤN)
- **Ngăn kéo**: `annexes` | **Trang PDF gốc**: `69,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93` | **Tệp**: `annexes/phu_luc_vi_phuong_phap_xac_dinh_du_toan_chi_phi_tu_van.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__annex_phu_luc_vi_phuong_phap_xac_dinh_du_toan_chi_phi_tu_van.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Ánh xạ trang PDF bên cột trái bị sai và lẫn sang mục khác: chỉ có Trang 69/104 là phần đầu Phụ lục VI (mục I, II.1), còn Trang 81/104 là bảng Máy và thiết bị thí nghiệm, đường dây và trạm biến áp, và Trang 92–93/104 là Mẫu số 04 (Báo cáo kết quả thẩm định tổng mức đầu tư xây dựng đối với dự án lập thiết kế FEED...). Thiếu các trang tiếp theo của Phụ lục VI (chứa mục II.2–II.6, Bảng 6.1, mục III, IV và Bảng 6.2) nên không đối chiếu được phần lớn nội dung Cột Phải.

### 99. 🚩 `thong_tu_36_2026_tt_bxd` — `phu_luc_viii_mau_01_bao_cao_ket_qua_tham_tra_tong_muc_dau_tu` (Báo cáo kết quả thẩm tra tổng mức đầu tư xây dựng)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `82` | **Tệp**: `templates/phu_luc_viii/mau_01_bao_cao_ket_qua_tham_tra_tong_muc_dau_tu.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__template_phu_luc_viii_mau_01_bao_cao_ket_qua_tham_tra_tong_muc_dau_tu.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột trái chỉ hiển thị Trang 82/104 là trang mục lục danh sách các mẫu của Phụ lục VIII, hoàn toàn thiếu các trang PDF nội dung chi tiết của Mẫu số 01 để đối chiếu. Ngoài ra, ở đáy Cột Phải bị rò ký tự Markdown chưa render tại phần nơi nhận và ký tên ('** Nơi nhận:***** ***- Như trên;', '**ĐƠN VỊ THẨM TRA **(Ký...)').

### 100. 🚩 `thong_tu_36_2026_tt_bxd` — `phu_luc_viii_mau_02_thong_bao_ket_qua_tham_dinh_tong_muc_dau` (Thông báo kết quả thẩm định tổng mức đầu tư xây dựng của cơ quan chuyên môn về xây dựng)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `82` | **Tệp**: `templates/phu_luc_viii/mau_02_thong_bao_ket_qua_tham_dinh_tong_muc_dau.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__template_phu_luc_viii_mau_02_thong_bao_ket_qua_tham_dinh_tong_muc_dau.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.98] Cột trái chỉ hiển thị Trang 82/104 là trang mục lục của Phụ lục VIII, thiếu các trang PDF nội dung chi tiết của Mẫu số 02 để đối chiếu. Ngoài ra, Cột Phải bị rò ký tự Markdown ('CƠ QUAN CHUYÊN MÔN VỀ XÂY DỰNG1** .......**', '*****Nơi nhận: **- Như trên;', '**CƠ QUAN CHUYÊN MÔN VỀ XÂY DỰNG **(Ký...)').

### 101. 🚩 `thong_tu_36_2026_tt_bxd` — `phu_luc_viii_mau_03_thong_bao_ket_qua_tham_dinh_tong_muc_dau` (Thông báo kết quả thẩm định tổng mức đầu tư xây dựng của cơ quan được người quyết định đầu tư giao chủ trì thẩm định)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `82` | **Tệp**: `templates/phu_luc_viii/mau_03_thong_bao_ket_qua_tham_dinh_tong_muc_dau.md` | **Loại lỗi**: `clause_slice`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__template_phu_luc_viii_mau_03_thong_bao_ket_qua_tham_dinh_tong_muc_dau.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.99] Hai lỗi nghiêm trọng: (1) Cột trái chỉ hiển thị Trang 82/104 (trang mục lục Phụ lục VIII), thiếu các trang PDF nội dung của Mẫu số 03; (2) Cột Phải bị cắt lẫn ranh giới, gộp trọn vẹn toàn bộ nội dung 'Mẫu số 04: Báo cáo kết quả thẩm định tổng mức đầu tư xây dựng đối với dự án lập thiết kế FEED...' (gồm cả bảng chi phí và chữ ký CHỦ ĐẦU TƯ / CƠ QUAN THẨM ĐỊNH) vào sau phần ký tên của Mẫu số 03, kèm lỗi rò ký tự Markdown '**' và '*****'.

