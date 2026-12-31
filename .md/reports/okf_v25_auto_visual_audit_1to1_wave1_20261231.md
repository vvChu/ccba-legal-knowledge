# Báo Cáo Kiểm Toán Thị Giác & Ngữ Nghĩa 1-1 Tự Động (OKF v2.5 — 10 Bundle Mẫu Phân Tầng)

- **Thời điểm xuất**: `2026-12-31T13:57:30.590660+00:00`
- **Chế độ an toàn**: `Read-Only` tuyệt đối trên `legal_docs/` (`0` tệp nguồn bị sửa tự động).
- **Tầng 1 (Deterministic 1:1 Page-Slice Scan)**: Đã quét **`4512` / `4523` mục (`100%`)** `[đo thực tế]`, phát hiện `2` tín hiệu chuyển lên Tầng 2.
- **Cổng Hiệu Chuẩn Độc Lập (`Outside Check` — 25 Thẻ Mù)**: **`PASSED`** — Recall lỗi cấy = **`90.0%`** (`18/20`, ngưỡng `>= 90%`), Specificity mẫu sạch = **`80.0%`** (`4/5`, ngưỡng `>= 80%`) `[đo thực tế]`.
- **Tầng 2 (Multimodal Side-by-Side Visual Judge `@165 DPI`)**: Đã đối chiếu trực quan **`102` cặp thẻ PDF ↔ OKF HTML**, kết quả: **`63` mục Đạt (`✅`)** | **`39` mục Gắn cờ (`🚩`)** `[đo thực tế]`.

## 1. Thống Kê Theo Từng Bundle Mẫu Phân Tầng

| Bundle Mẫu | Tầng 1 Quét (`100%`) | Tín Hiệu Tầng 1 | Tầng 2 Chấm Thị Giác | Đạt (`✅`) | Gắn Cờ (`🚩`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `14_vbhn_bgddt` | `148` | `0` | `6` | `2` | **`4`** |
| `luat_57_2024_qh15` | `95` | `0` | `1` | `1` | **`0`** |
| `nghi_dinh_217_2026_nd_cp` | `524` | `0` | `3` | `1` | **`2`** |
| `qcvn_06_2022_bxd` | `798` | `0` | `15` | `11` | **`4`** |
| `qcvn_07_2023_bxd` | `1032` | `0` | `9` | `7` | **`2`** |
| `qcvn_12_2014_bxd` | `433` | `0` | `15` | `12` | **`3`** |
| `tcvn_2737_2023` | `328` | `2` | `15` | `9` | **`6`** |
| `tcvn_5575_2024` | `924` | `0` | `17` | `6` | **`11`** |
| `thong_tu_03_2024_tt_bkhdt` | `69` | `0` | `9` | `5` | **`4`** |
| `thong_tu_36_2026_tt_bxd` | `161` | `0` | `12` | `9` | **`3`** |

## 2. Danh Sách Chi Tiết Các Mục Bị Gắn Cờ `🚩` Cần Chuyên Gia Duyệt Nghiệm Thu

### 1. 🚩 `14_vbhn_bgddt` — `phu-luc-iv` (Phụ lục IV — ĐỊNH MỨC DIỆN TÍCH SÀN XÂY DỰNG CÁC HẠNG MỤC CÔNG TRÌNH TRƯỜNG TRUNG HỌC PHỔ THÔNG)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50` | **Tệp**: `annexes/phu_luc_iv_dinh_muc_dien_tich_san_xay_dung_cac_hang.md` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__clause_phu-luc-iv.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ánh xạ sai trang PDF: hiển thị Trang 12 (Điều 10) và Trang 31 (Điều 19) không liên quan, thiếu Trang 48 (trang đầu của Phụ lục IV chứa mục 1 đến 1.9). Ngoài ra, cột phải chèn lẫn toàn bộ chú thích cuối văn bản không thuộc Phụ lục IV ([1] từ Trang 1 kèm Lược hiển thị 66 khối nội dung giữa và [60]-[65] của các phụ lục trước, trong khi Phụ lục IV chỉ dùng [66]-[68]).

### 2. 🚩 `14_vbhn_bgddt` — `bang_01` (Bảng 01 (PHỤ LỤC I))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `38,39,40,41,42` | **Tệp**: `tables/csv/bang_01.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ánh xạ sai trang PDF cho Bảng 01 (Phụ lục I - Trường Mầm non): thiếu Trang 39 (phần giữa Phụ lục I chứa 1.2-1.4/Thư viện) và gắn nhầm Trang 41, 42 vốn thuộc Phụ lục II (Trường Tiểu học).

### 3. 🚩 `14_vbhn_bgddt` — `bang_02` (Bảng 02 (PHỤ LỤC II))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `41,42,43,44,45,46,47,48` | **Tệp**: `tables/csv/bang_02.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_02.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] So với [PDF CHUẨN] Trang 47/50 (Phụ lục II), bảng bị mất hoàn toàn dòng 5.7 (Nhà văn hóa | - | 0,40m2/học sinh | 0,40m2/học sinh) ở cuối bảng và thiếu giá trị '0,20m2/học sinh' tại cột 'Tiêu chuẩn tối thiểu' của dòng 5.6 (Phòng sinh hoạt chung).

### 4. 🚩 `14_vbhn_bgddt` — `bang_03` (Bảng 03 (PHỤ LỤC III))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `41,42,43,44,45,46,47,48,49` | **Tệp**: `tables/csv/bang_03.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_03.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cột phải là Bảng 03 (PHỤ LỤC III - Trường THCS) nhưng toàn bộ 4 trang PDF đối chiếu bên trái (Trang 41, 45 thuộc Phụ lục II; Trang 48, 49 thuộc Phụ lục IV) đều không phải Phụ lục III, lệch trang PDF hoàn toàn.

### 5. 🚩 `nghi_dinh_217_2026_nd_cp` — `phu_luc_i_mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha` (Tờ trình thẩm định Báo cáo nghiên cứu khả thi)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `74` | **Tệp**: `templates/phu_luc_i/mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha.md` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/nghi_dinh_217_2026_nd_cp__template_phu_luc_i_mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Nội dung cột phải khớp nguyên văn với Mẫu số 01 (hiển thị trên RAW SCAN CÔNG BÁO Trang 84/150), nhưng ánh xạ trang PDF CHUẨN bị lệch về Trang 74/144 (chỉ chứa bảng mục lục Phụ lục I) thay vì trang thực tế của Mẫu số 01 (Trang 76–79/144).

### 6. 🚩 `nghi_dinh_217_2026_nd_cp` — `phu_luc_i_mau_02_bao_cao_ket_qua_tham_tra_thiet_ke_xay_dung` (Báo cáo kết quả thẩm tra thiết kế xây dựng trong Báo cáo nghiên cứu khả thi)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `74` | **Tệp**: `templates/phu_luc_i/mau_02_bao_cao_ket_qua_tham_tra_thiet_ke_xay_dung.md` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/nghi_dinh_217_2026_nd_cp__template_phu_luc_i_mau_02_bao_cao_ket_qua_tham_tra_thiet_ke_xay_dung.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Nội dung cột phải khớp nguyên văn với Mẫu số 02 (hiển thị trên RAW SCAN CÔNG BÁO Trang 87/150), nhưng ánh xạ trang PDF CHUẨN bị lệch về Trang 74/144 (chỉ chứa bảng mục lục Phụ lục I) thay vì trang thực tế của Mẫu số 02 (Trang 79–82/144).

### 7. 🚩 `qcvn_06_2022_bxd` — `bang_11` (Bảng 11 - Số tia phun chữa cháy và lưu lượng nước tối thiểu đối với hệ thống họng nước chữa cháy trong nhà)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `43,44,45,46,47,48` | **Tệp**: `tables/csv/bang_11.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__table_bang_11.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Gãy cấu trúc bảng Bảng 11: (1) Dòng tiêu đề mục '3. Phòng câu lạc bộ có sân khấu, nhà hát, rạp chiếu phim, phòng có trang bị thiết bị nghe nhìn (sinh hoạt, hội thảo và tương tự)' bị đẩy xuống phần Chú thích chân bảng (footnotes) khiến 2 dòng dữ liệu '≤ 300 chỗ' và '> 300 chỗ' bị gộp nhầm vào mục '2. Nhà hành chính 1)'; (2) Mục '2. Nhà hành chính 1)' bị dư/trùng dòng mâu thuẫn '> 10 tầng và khối tích > 25 000 m3' (vừa ghi 2 tia phun ở dòng 2 vừa ghi 3 tia phun ở dòng 5); (3) Cột PDF chuẩn chỉ hiển thị Trang 43,46,47,48 (bị thiếu trang 44-45 chứa phần tiếp theo của Bảng 11, dù bản scan trang 71 có đủ).

### 8. 🚩 `qcvn_06_2022_bxd` — `bang_a_1` (Bảng A.1 - Giới hạn chịu lửa tối thiểu của các cấu kiện xây dựng)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `59,60,61,62,63,64,65,66` | **Tệp**: `tables/csv/bang_a_1.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__table_bang_a_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Trang 59 đúng phần đầu Bảng A.1 (mục 1–2), nhưng 3 trang còn lại (63, 65, 66) lệch hoàn toàn sang mục A.2.28–A.4.10 và Phụ lục B, thiếu các trang tiếp theo của Bảng A.1 (khoảng trang 60–61) nên không đối chiếu được phần thân bảng (mục 3–9.12) và chú thích chân bảng.

### 9. 🚩 `qcvn_06_2022_bxd` — `muc-e-3-3` (E.3.3  Tỷ lệ tổng diện tích lớn nhất của các lỗ mở không được bảo vệ chống cháy)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98` | **Tệp**: `annexes/phu_luc_e_khoang_cach_pccc.md` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-e-3-3.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ánh xạ trang PDF sai 3/4 trang (Trang 90 là Phụ lục G, Trang 97-98 là Phụ lục H/Bảng H.1-H.4 không liên quan đến mục E.3.3, và thiếu trang chứa Bảng E.4b). Ngoài ra cột phải đánh số sai tên bảng Bảng E.4a/E.4b thành 'Bảng 31 -' và 'Bảng 32 -' (tách rời tiêu đề gốc lên trên) và lặp dòng tiêu đề con trong Bảng E.3.

### 10. 🚩 `qcvn_06_2022_bxd` — `muc-H-2-12-10` (H.2.12.10  Xác định chiều cao PCCC theo số tầng trên mặt đất)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `103` | **Tệp**: `annexes/phu_luc_h_bac_chiu_lua_va_khoang_chay.md` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-H-2-12-10.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] CHÚ THÍCH 2 của Bảng H.8 bị tách vỡ chuỗi '(nhóm F1.1)' và '(nhóm F4.1) -' thành danh sách gạch đầu dòng/đánh số ('(nhóm F1.' -> '1), ...', '(nhóm F4.' -> '1. - không cho phép...'), làm gãy câu và mất dấu ')' ở F4.1).

### 11. 🚩 `qcvn_07_2023_bxd` — `FIG_2` (Đường cong giảm độ chói mặt đường vùng cửa vào hầm và vùng chuyển tiếp)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `54` | **Tệp**: `figures/images/hinh_2.png` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_07_2023_bxd__figure_FIG_2.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Thiếu khối CHÚ DẪN (gồm 3 mục: 1) Đoạn 50% chiều dài vùng cửa vào hầm, bằng 0,5 SD; 2) Toàn bộ chiều dài vùng cửa vào hầm, bằng SD; 3) Chiều dài vùng chuyển tiếp) kẹp giữa đồ thị và tiêu đề Hình 2 ở trang 54 bản PDF gốc.

### 12. 🚩 `qcvn_07_2023_bxd` — `bang_p09_01` (Bảng 1 - Tỷ lệ sử dụng đất trong cơ sở xử lý chất thải rắn)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `62,63,64,65,66,67,68,69` | **Tệp**: `tables/csv/bang_p09_01.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_07_2023_bxd__table_bang_p09_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ánh xạ trang PDF của bảng sai phạm vi (`pdf_page_start=62, pdf_page_end=69`, hiển thị Trang 62, 66, 68, 69 / 71): Trang 62 chứa phần đầu Bảng 1 (mục 1 đến 5.1), nhưng phần tiếp theo của Bảng 1 (mục 5.2 đến 6.4 và 2 CHÚ THÍCH chân bảng) nằm ở Trang 63 lại bị thiếu trên cột PDF, thay vào đó là các trang 66, 68, 69 thuộc QCVN 07-10:2023/BXD (Nghĩa trang, cơ sở hỏa táng) không liên quan. Nội dung bảng và footnotes ở cột phải khớp với bảng gốc (trên Trang 62–63).

### 13. 🚩 `qcvn_12_2014_bxd` — `FIG_D_1` (Sơ đồ bố trí đèn, bề mặt làm việc và mắt người làm việc)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `57` | **Tệp**: `figures/images/hinh_d_1.png` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__figure_FIG_D_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cột trái hiển thị Trang 57/76 chỉ chứa Bảng D.1 (kết thúc) và chú thích của bảng, hoàn toàn không có Hình D.1; ánh xạ trang PDF bị lệch.

### 14. 🚩 `qcvn_12_2014_bxd` — `FIG_E_1` (Hệ thống nối đất và dây dẫn bảo vệ)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `62` | **Tệp**: `figures/images/hinh_e_1.png` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__figure_FIG_E_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cột phải chỉ có tiêu đề 'CHÚ THÍCH:' nhưng bị mất toàn bộ nội dung giải thích ký hiệu (M, C1–C7, B) so với Trang 62/76 bên trái.

### 15. 🚩 `qcvn_12_2014_bxd` — `bang_g_1` (Bảng G.1 - Kích thước nhỏ nhất cho phép của các phần tử làm điện cực nối đất làm từ vật liệu thông thường có xét đến khả năng chịu ăn mòn và độ bền cơ)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `64` | **Tệp**: `tables/csv/bang_g_1.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__table_bang_g_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Chú thích (đ) trong PDF gốc ghi 'chiều dày 50 µm;' nhưng cột phải bị mất ký hiệu 'µ' thành 'chiều dày 50 m;'. Ngoài ra phần chú thích chân bảng bị lặp (1 dòng gộp toàn bộ chú thích kèm 7 dòng lẻ).

### 16. 🚩 `tcvn_2737_2023` — `bang_04` (Bảng 4 - Giá trị tiêu chuẩn của tải trọng tạm thời ngắn hạn phân bố đều $q_{k,t}$ lên sàn, mái, cầu thang bộ)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `9,10,11,12,13,14,15,16` | **Tệp**: `tables/csv/bang_04.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_04.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ánh xạ trang PDF không khớp: Trang 9/57 chỉ chứa tiêu đề và dòng header đầu Bảng 4, trong khi các trang 13, 15, 16/57 hiển thị nội dung khác (mục 8.5.5–8.7/Bảng 6, 9.10–9.19 và 9.20–10.2.2), thiếu các trang 10–12/57 chứa thân bảng và chú thích của Bảng 4. Ngoài ra, cột phải còn sót dòng chú thích '1) Tải trọng cho các khu vực này...' nằm lẫn ở hàng cuối của bảng và lặp lại bên dưới mục '- CHÚ THÍCH:' bị rỗng.

### 17. 🚩 `tcvn_2737_2023` — `muc-10-2-2` (10.2.2  Giá trị tiêu chuẩn của tải trọng gió $W_{K}$ tại độ cao tương đương $z_{e}$ được xác định theo công thức:)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `16` | **Tệp**: `tcvn_2737_2023.md` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__clause_muc-10-2-2.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ký hiệu $W_k$ (chữ k thường) trong tiêu đề mục 10.2.2 và công thức (10) trên PDF gốc bị bóc tách thành $W_K$ (chữ K hoa); ngoài ra biểu thức $(\gamma_T W_0)$ trong phần 'trong đó' bị mất cặp dấu ngoặc đơn.

### 18. 🚩 `tcvn_2737_2023` — `FIG_TCVN2737_F_1` (Các vùng trên tường phẳng, hàng rào và kết cấu tương tự)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `28` | **Tệp**: `figures/images/hinh_f_1.png` | **Loại lỗi**: `diagram_missing`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__figure_FIG_TCVN2737_F_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ảnh figures/images/hinh_f_1.png ở cột phải chỉ trích xuất duy nhất sơ đồ con thứ 3 (trường hợp Khi L <= 2h với vùng A, B và "Có bẻ góc") bị tách sang Trang 28 của PDF chuẩn; thiếu hoàn toàn 2 sơ đồ con đầu của Hình F.1 ("Khi L > 4h" gồm các vùng A, B, C, D và "Khi L <= 4h" gồm các vùng A, B, C và "Không bẻ góc") cũng như các nhãn điều kiện "Khi L > 4h", "Khi L <= 4h", "Khi L <= 2h" như trên bản Raw Scan Công báo Trang 43/87.

### 19. 🚩 `tcvn_2737_2023` — `bang_f_6` (Bảng F.6 - Hệ số khí động áp lực ngoài $c_{e}$ cho mái dốc bốn phía)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `35,36,37` | **Tệp**: `tables/csv/bang_f_6.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_f_6.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Gãy lưới bảng nghiêm trọng: tiêu đề bảng bị lặp 2 dòng; nhiều dòng bị mất giá trị ở cột G, H (dòng 5/+0,0; 15/+0,2; 45/-0,0; 45/+0,7; 60; 75) khiến giá trị cột I..N bị dịch trái vào cột G..L và để trống cột M, N (dòng 5/-1,7 cũng thiếu giá trị -0,6 ở cột K). Ngoài ra thiếu CHÚ THÍCH 3 ở chân bảng và ánh xạ thừa trang 36, 37.

### 20. 🚩 `tcvn_2737_2023` — `bang_f_15` (Bảng F.15 - Độ mảnh hiệu dụng $\lambda_{e}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `48` | **Tệp**: `tables/csv/bang_f_15.csv` | **Loại lỗi**: `diagram_missing`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_f_15.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cột 1 (λ_e = λ/2) bị mất hoàn toàn 2 sơ đồ gốc và bị thay bằng text sai 'Công trình tự do 2 đầu (hoặc hở 2 đầu dòng khí)'. Ngoài ra tiêu đề cột 4 bị thiếu ký hiệu vô cực ('λ_e = ' thay vì 'λ_e = ∞') và chú thích chân bảng bị lặp 2 lần kèm '**' và '\\lambda = L/b' chưa render.

### 21. 🚩 `tcvn_2737_2023` — `bang_g_1` (Bảng G.1 - Độ võng đứng giới hạn $f_{u}$ và tải trọng tương ứng để xác định độ võng đứng f)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `50,51,52,53,54` | **Tệp**: `tables/csv/bang_g_1.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_g_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ánh xạ trang PDF chuẩn bị thiếu Trang 51 (chứa phần lớn thân Bảng G.1, nhảy từ Trang 50 sang Trang 52) và đính kèm nhầm Trang 53, 54 (chứa Bảng G.4, G.5). Ngoài ra cột phải mục 2a và 2d ghi sai ký hiệu toán 'hệ số giảm η' thay vì 'φ' (đối chiếu raw scan trang 78/87), và phần giải thích ký hiệu L, a bị lặp 2 lần ở đầu và cuối chú thích chân bảng.

### 22. 🚩 `tcvn_5575_2024` — `bang_07` (Bảng 7 - Các hệ số α và β)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `19,20,21` | **Tệp**: `tables/csv/bang_07.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_07.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Lệch lưới tiêu đề bảng: dòng tiêu đề phụ (α, β) bị gộp đè thành dữ liệu của hàng a, tiêu đề cột lặp 'Giá trị | Giá trị' và làm mất hoàn toàn cặp giá trị số 0,03 và 0,06 ở hàng a so với PDF gốc (Trang 19).

### 23. 🚩 `tcvn_5575_2024` — `bang_08` (Bảng 8 - Độ mảnh quy đổi của cấu kiện tiết diện rỗng $\lambda_{ef}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `21,22,23,24` | **Tệp**: `tables/csv/bang_08.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_08.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Công thức (11), (12), (13) và CHÚ THÍCH ở cột phải dùng ký hiệu \lambda_{b1}, \lambda_{b2}, \lambda_{b3}, trong khi PDF gốc (Trang 21) dùng \lambda_1, \lambda_2, \lambda_3 (khớp với mục Các ký hiệu trong Bảng 8). Ngoài ra CHÚ THÍCH ở cột phải có lỗi gõ "lá" (PDF: "là") và thừa chữ "riêng" ("từng nhánh riêng").

### 24. 🚩 `tcvn_5575_2024` — `bang_10` (Bảng 10 - Độ mảnh quy ước giới hạn của phần vươn cánh cấu kiện chịu nén đúng tâm có tiết diện đặc $\bar{\lambda}_{uf}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `26,27,28` | **Tệp**: `tables/csv/bang_10.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_10.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Trong CHÚ THÍCH chân bảng ở cột phải ghi ký hiệu "\bar{\lambda}_{ef}", sai lệch so với PDF gốc (Trang 27) là "\bar{\lambda}_{uf}".

### 25. 🚩 `tcvn_5575_2024` — `bang_23` (Bảng 23 - Độ mảnh quy ước giới hạn của bản bụng cấu kiện chịu nén lệch tâm (hoặc nén uốn) $\lambda _{uw}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `49,50,51,52` | **Tệp**: `tables/csv/bang_23.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_23.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Sai ký hiệu toán học so với PDF gốc (Trang 49-50): (1) Dòng 1, 2, 3 cột 3 ghi nhầm cφ_y > φ_e thay vì cφ_y > φ_b; (2) Dòng 5 (loại 4) cột 3 mất chỉ số dưới x trong điều kiện 0,8 ≤ λ̄_x ≤ 4 (thành λ̄ ≤ 4,0); (3) Chú thích đầu tiên làm hỏng công thức τ = V/(2t_w h_w) khi gộp dính b_f vào mẫu/biểu thức (τ = V/(2t_w h_w) b_f là chiều rộng cánh...) và mất dấu đóng ngoặc; (4) Mất dấu gạch trên đầu (\\bar{}) của λ̄_uw và λ̄_x ở tiêu đề, dòng 1-2 cột 3 và toàn bộ 5 chú thích.

### 26. 🚩 `tcvn_5575_2024` — `bang_24` (Bảng 24 - Độ mảnh quy ước giới hạn của phần vươn cánh $\lambda _{uf}$ hoặc bản cánh $\lambda _{uf,1}$ của cấu kiện chịu nén lệch tâm (hoặc nén uốn))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `51,52,53` | **Tệp**: `tables/csv/bang_24.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_24.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Sai ký hiệu và công thức toán học so với PDF gốc (Trang 51): (1) Dòng 1 cột 4 công thức (131) ghi nhầm vế trái λ_uf thành λ_uf,1 và vế phải λ̄_uf0 thành λ_ufc; (2) Dòng 2 cột 4 công thức (132) ghi nhầm λ̄_uf0,1 thành λ_ufc (mất ,1 và nhầm 0 thành c); (3) Chú thích đầu tiên ghi nhầm λ̄_uf0 thành λ_ufc; (4) Mất dấu gạch trên đầu (\\bar{}) của toàn bộ ký hiệu độ mảnh quy ước λ̄ (λ̄_uf, λ̄_uf,1, λ̄_x, λ̄_y) ở tiêu đề bảng, header cột 4, các công thức (131)-(134) và tất cả chú thích.

### 27. 🚩 `tcvn_5575_2024` — `bang_d_2` (Bảng D.2 - Hệ số ảnh hưởng của hình dạng tiết diện η)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `112,113` | **Tệp**: `tables/csv/bang_d_2.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_d_2.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bảng gốc PDF (Trang 112-113) có 7 cột (4 cột giá trị η), nhưng bảng OKF bóc tách thành 8 cột (21x8) với cột 7 bị trùng tiêu đề "Giá trị η khi — λ̄ > 5 — 0,1 ≤ m ≤ 5" và nhân bản giá trị cột cuối vào cả cột 7 và cột 8 (ví dụ dòng Loại 10 A_f/A_w=1,0 đáng lẽ cột cuối 5<m≤20 là 1,6 nhưng cột 7 cũng bị điền 1,6; dòng Loại 11 A_f/A_w=0,5 bị lặp 1,65). Ngoài ra ở dòng Loại 7, cột 4 đáng lẽ là dấu "-" theo PDF nhưng bị điền công thức η_5(1 - 0,8 a_1/h).

### 28. 🚩 `tcvn_5575_2024` — `bang_d_6` (Bảng D.6 - Các hệ số ω, α, β)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `118,119,120,121` | **Tệp**: `tables/csv/bang_d_6.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_d_6.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ở dòng Loại 2 của Bảng D.6 (PDF Trang 118), ký hiệu I_y ở mẫu số cột ω (I_1 I_2 / I_y^2) và cột α ((I_2 h_1 - I_1 h_2) / (I_y h)) bị bóc tách sai thành I_t (I_t^2 và I_t h). Ngoài ra phần Chú thích chân bảng bị lặp đôi đoạn "Các ký hiệu trong Bảng D.6...".

### 29. 🚩 `tcvn_5575_2024` — `bang_f_1` (Bảng F.1 - Hệ số Ψ cho dầm tiết diện chữ I có hai trục đối xứng)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `122,123` | **Tệp**: `tables/csv/bang_f_1.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_f_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Dòng 10 (mục 2), cột 'Giá trị Ψ khi α ≥ 0,1; ≤ 40': PDF gốc ghi '2,25 + 0,07α' nhưng cột phải bóc tách sai thành '2,25 + 0,07+' (mất ký hiệu α thành dấu +). Ngoài ra ở 6 dòng đầu, công thức 'C_1(√(0,95α + 6,09C_2^2 + 5,78) ∓ 2,47C_2)' bị ngắt dòng sau ký hiệu √ làm mất thanh ngang dấu căn bao phủ biểu thức.

### 30. 🚩 `tcvn_5575_2024` — `bang_g_7` (Bảng G.7 - Hệ số chiều dài tính toán của cột tiết diện không đổi với liên kết đàn hồi hai đầu)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `129,130,131` | **Tệp**: `tables/csv/bang_g_7.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_g_7.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Dòng 5–7, cột 2 ('Công thức tính hệ số μ'): PDF gốc ghi ký hiệu 'ψ' trong '(ψn + 4,8)' và '(ψn + 2,4)' (khớp tham số Ψ ở cột 4), nhưng cột phải bóc tách sai thành 'φ' ('(φn + 4,8)' và '(φn + 2,4)').

### 31. 🚩 `tcvn_5575_2024` — `bang_h` (Bảng H - 1 (tiếp theo))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `132,133,134` | **Tệp**: `tables/csv/bang_h.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_h.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bảng bị nhân bản trùng toàn bộ 25 dòng (mục 1–21) với table::bang_h_1 dưới tiêu đề sai 'Bảng H - 1 (tiếp theo)' do tách tiêu đề qua trang; ngoài ra mục 4 lặp cả 2 sơ đồ a)/b) ở cả 3 dòng con, mục 20–21 mất dấu '/' phân số ('1 20' thay vì '1/20', '1 35' thay vì '1/35'), và dải trang PDF đối chiếu dừng ở trang 134 (thiếu trang 135 chứa mục 19d, 20, 21 và chú thích).

### 32. 🚩 `tcvn_5575_2024` — `bang_h_1` (Bảng H.1 - Nhóm cấu kiện và liên kết kết cấu khi tính toán chịu mỏi)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `132,133,134` | **Tệp**: `tables/csv/bang_h_1.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_h_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Mất chú thích chân bảng 'CHÚ THÍCH: Nhóm cấu kiện xem Bảng 37.' (bị tách sang bảng trùng lặp table::bang_h); đồng thời mục 20–21 mất dấu '/' phân số ('1 20' thay vì '1/20', '1 35' thay vì '1/35'), mục 4 lặp cả 2 sơ đồ a)/b) ở cả 3 dòng con, và dải trang PDF đối chiếu thiếu trang 135.

### 33. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_14` (Bảng 14 (CHƯƠNG I. CHỈ DẪN NHÀ ĐẦU TƯ))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `55,56,57,58,59,60,61,62,63,64` | **Tệp**: `tables/csv/bang_14.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_14.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cột phải là Bảng 14 (Chương I - Chỉ dẫn nhà đầu tư của Phụ lục III, 43 dòng, dùng HSĐXKT/HSĐXTC tại Mục 20.1-20.2), nhưng cột trái lại ánh xạ nhầm sang các trang PDF 55,60,63,64 (Chương I của Phụ lục II, dùng HSDT - BẢN GỐC HỒ SƠ DỰ THẦU).

### 34. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_15` (Bảng 15 (CHƯƠNG II. BẢNG DỮ LIỆU))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `83,84,85,86,87,88,89,90` | **Tệp**: `tables/csv/bang_15.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_15.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cột phải là Bảng 15 (Chương II - Bảng dữ liệu của Phụ lục III, CDNĐT 1.1 có thêm trường Mã bưu điện và dấu chấm phẩy), nhưng cột trái lại ánh xạ nhầm trùng sang các trang PDF 83,87,89,90 của Phụ lục II (bang_09, không có Mã bưu điện).

### 35. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_01_3` (Bảng số 01 — TIÊU CHUẨN ĐÁNH GIÁ VỀ NĂNG LỰC, KINH NGHIỆM)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `100,101,102,103,104` | **Tệp**: `tables/csv/bang_01_3.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_01_3.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Mục 'Chú thích chân bảng (footnotes)' chỉ giữ lại tiêu đề 'Ghi chú:' và bị mất toàn bộ nội dung 12 chú thích (1)–(12) ở trang 115–119 PDF gốc; đồng thời phạm vi trang PDF bị cắt ngắn ở trang 104 thay vì 100–114.

### 36. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_01_4` (Bảng số 01 — TIÊU CHUẨN ĐÁNH GIÁ VỀ NĂNG LỰC, KINH NGHIỆM)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `100,101,102,103,104` | **Tệp**: `tables/csv/bang_01_4.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_01_4.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ánh xạ sai hoàn toàn sang các trang 100,102,103,104 (thuộc Bảng số 01 Phụ lục II / bang_01_3), trong khi bang_01_4 là Bảng số 01 của Phụ lục III nằm ở trang 205–215 PDF gốc; đồng thời phần footnotes cũng chỉ có 'Ghi chú:' và mất toàn bộ 12 chú thích (1)–(12) ở trang 216–220.

### 37. 🚩 `thong_tu_36_2026_tt_bxd` — `MEDIA_phu_luc_i_img_05` (Hình minh họa nội tuyến (phu_luc_i_img_05))
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `17` | **Tệp**: `figures/images/phu_luc_i_img_05.png` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__figure_MEDIA_phu_luc_i_img_05.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ký hiệu G^SB_{BT,TDC}: bị tách khỏi dòng bullet và đặt ngược xuống SAU phần giải nghĩa 'chi phí bồi thường, hỗ trợ và tái định cư;' (nằm ngay trên 'chi phí xây dựng;'), sai thứ tự so với PDF gốc '- G^SB_{BT,TDC}: chi phí bồi thường, hỗ trợ và tái định cư;'.

### 38. 🚩 `thong_tu_36_2026_tt_bxd` — `MEDIA_phu_luc_i_img_06` (Hình minh họa nội tuyến (phu_luc_i_img_06))
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `17` | **Tệp**: `figures/images/phu_luc_i_img_06.png` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__figure_MEDIA_phu_luc_i_img_06.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ký hiệu G^SB_{XD}: bị tách khỏi dòng bullet và đặt ngược xuống SAU phần giải nghĩa 'chi phí xây dựng;' (nằm ngay trên 'chi phí thiết bị;'), sai thứ tự so với PDF gốc '- G^SB_{XD}: chi phí xây dựng;'.

### 39. 🚩 `thong_tu_36_2026_tt_bxd` — `phu_luc_vii_mau_03_cong_bo_gia_ca_may_va_thiet_bi_thi_cong` (Công bố giá ca máy và thiết bị thi công năm.... trên địa bàn tỉnh/thành phố......)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `77,78,79,80,81,82` | **Tệp**: `templates/phu_luc_vii/mau_03_cong_bo_gia_ca_may_va_thiet_bi_thi_cong.md` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__template_phu_luc_vii_mau_03_cong_bo_gia_ca_may_va_thiet_bi_thi_cong.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Các dòng tiêu đề mục gộp ngang trong bảng bị nhân bản lặp giá trị sang nhiều cột liền kề (ví dụ: các dòng A, I, II, III, VIII, B và mục 3.1 "Bộ tạo nguồn 3 pha" bị lặp nội dung cột [3] sang các cột [4]..[7]). Ngoài ra, ánh xạ trang PDF bị thừa Trang 82 (thuộc Phụ lục VIII, Mẫu số 03 kết thúc ở Trang 81).

