# Báo Cáo Kiểm Toán Thị Giác & Ngữ Nghĩa 1-1 Tự Động (OKF v2.5 — 10 Bundle Mẫu Phân Tầng)

- **Thời điểm xuất**: `2027-01-01T01:48:18.474207+00:00`
- **Chế độ an toàn**: `Read-Only` tuyệt đối trên `legal_docs/` (`0` tệp nguồn bị sửa tự động).
- **Tầng 1 (Deterministic 1:1 Page-Slice Scan)**: Đã quét **`4528` / `4523` mục (`100%`)** `[đo thực tế]`, phát hiện `2` tín hiệu chuyển lên Tầng 2.
- **Cổng Hiệu Chuẩn Độc Lập (`Outside Check` — 25 Thẻ Mù)**: **`PASSED`** — Recall lỗi cấy = **`90.0%`** (`18/20`, ngưỡng `>= 90%`), Specificity mẫu sạch = **`80.0%`** (`4/5`, ngưỡng `>= 80%`) `[đo thực tế]`.
- **Tầng 2 (Multimodal Side-by-Side Visual Judge `@165 DPI`)**: Đã đối chiếu trực quan **`103` cặp thẻ PDF ↔ OKF HTML**, kết quả: **`74` mục Đạt (`✅`)** | **`29` mục Gắn cờ (`🚩`)** `[đo thực tế]`.

## 1. Thống Kê Theo Từng Bundle Mẫu Phân Tầng

| Bundle Mẫu | Tầng 1 Quét (`100%`) | Tín Hiệu Tầng 1 | Tầng 2 Chấm Thị Giác | Đạt (`✅`) | Gắn Cờ (`🚩`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `14_vbhn_bgddt` | `148` | `0` | `6` | `1` | **`5`** |
| `luat_57_2024_qh15` | `95` | `0` | `1` | `1` | **`0`** |
| `nghi_dinh_217_2026_nd_cp` | `524` | `0` | `3` | `1` | **`2`** |
| `qcvn_06_2022_bxd` | `798` | `0` | `15` | `11` | **`4`** |
| `qcvn_07_2023_bxd` | `1032` | `0` | `9` | `7` | **`2`** |
| `qcvn_12_2014_bxd` | `433` | `0` | `15` | `12` | **`3`** |
| `tcvn_2737_2023` | `329` | `2` | `15` | `12` | **`3`** |
| `tcvn_5575_2024` | `939` | `0` | `17` | `9` | **`8`** |
| `thong_tu_03_2024_tt_bkhdt` | `69` | `0` | `10` | `8` | **`2`** |
| `thong_tu_36_2026_tt_bxd` | `161` | `0` | `12` | `12` | **`0`** |

## 2. Danh Sách Chi Tiết Các Mục Bị Gắn Cờ `🚩` Cần Chuyên Gia Duyệt Nghiệm Thu

### 1. 🚩 `14_vbhn_bgddt` — `bang_01` (Bảng 01 (PHỤ LỤC I))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `38,39,40,41` | **Tệp**: `tables/csv/bang_01.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Thiếu toàn bộ 5 chú thích chân bảng (55, 56, 57, 58, 59) so với trang 38–40 PDF gốc; đồng thời các số mũ chú thích ở cột STT bị dính liền vào mã mục thành 1.155, 1.256, 1.357, 1.458, 1.559 thay vì 1.1–1.5.

### 2. 🚩 `14_vbhn_bgddt` — `bang_02` (Bảng 02 (PHỤ LỤC II))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `41,42,43,44` | **Tệp**: `tables/csv/bang_02.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_02.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Thiếu chú thích chân bảng (mục 60 ở trang 41 và mục 61 ở trang 43) ở cuối bảng; tại dòng 1.1 (Phòng học), cột 'Tiêu chuẩn mức độ 2' bị thiếu cụm '1,35m2/học sinh;' ở đầu ô so với PDF gốc.

### 3. 🚩 `14_vbhn_bgddt` — `bang_03` (Bảng 03 (PHỤ LỤC III))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `44,45,46,47,48` | **Tệp**: `tables/csv/bang_03.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_03.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Thiếu các chú thích chân bảng (mục 63, 64 ở trang 46 và mục 65 ở trang 47 được tham chiếu tại dòng 5.7 [65]) ở cuối bảng.

### 4. 🚩 `14_vbhn_bgddt` — `phu-luc-iv` (Phụ lục IV — ĐỊNH MỨC DIỆN TÍCH SÀN XÂY DỰNG CÁC HẠNG MỤC CÔNG TRÌNH TRƯỜNG TRUNG HỌC PHỔ THÔNG)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `48,49,50` | **Tệp**: `annexes/phu_luc_iv_dinh_muc_dien_tich_san_xay_dung_cac_hang.md` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__clause_phu-luc-iv.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Phụ lục IV trên PDF gốc (trang 48–50) chỉ có các chú thích chân trang 66, 67, 68, nhưng bản trích xuất bên phải bị gộp nhầm toàn bộ 68 chú thích của cả văn bản (gồm cả chú thích [1] ở trang 1 và [60]–[65] của các phần/phụ lục trước đó) vào cuối Phụ lục IV.

### 5. 🚩 `14_vbhn_bgddt` — `bang_04` (Bảng 04 (PHỤ LỤC IV))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `48,49,50` | **Tệp**: `tables/csv/bang_04.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_04.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Thiếu các chú thích chân bảng (mục 66 ở trang 49 và mục 67, 68 ở trang 50 được tham chiếu tại dòng 5.7 [68]) ở cuối bảng.

### 6. 🚩 `nghi_dinh_217_2026_nd_cp` — `phu_luc_i_mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha` (Tờ trình thẩm định Báo cáo nghiên cứu khả thi)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `76,77,78,79` | **Tệp**: `templates/phu_luc_i/mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha.md` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/nghi_dinh_217_2026_nd_cp__template_phu_luc_i_mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Mục I.10 bị rớt chữ 'thực' ('thực hiện theo phương thức PPP' -> 'hiện theo phương thức PPP') và chú thích 3 sai chính tả so với PDF gốc ('lô đất' -> 'lỗi đất').

### 7. 🚩 `nghi_dinh_217_2026_nd_cp` — `phu_luc_i_mau_02_bao_cao_ket_qua_tham_tra_thiet_ke_xay_dung` (Báo cáo kết quả thẩm tra thiết kế xây dựng trong Báo cáo nghiên cứu khả thi)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `79,80,81,82` | **Tệp**: `templates/phu_luc_i/mau_02_bao_cao_ket_qua_tham_tra_thiet_ke_xay_dung.md` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/nghi_dinh_217_2026_nd_cp__template_phu_luc_i_mau_02_bao_cao_ket_qua_tham_tra_thiet_ke_xay_dung.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Chú thích 5 bị thiếu cụm 'công trình;' ('cho nhà và công trình; thiết kế về giải pháp...' -> 'cho nhà và thiết kế về giải pháp...'); chú thích 2 sai 'lô đất' -> 'lỗi đất' và chú thích 4 sai 'và yếu tố' -> 'vì yếu tố'.

### 8. 🚩 `qcvn_06_2022_bxd` — `bang_11` (Bảng 11 - Số tia phun chữa cháy và lưu lượng nước tối thiểu đối với hệ thống họng nước chữa cháy trong nhà)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `43,44` | **Tệp**: `tables/csv/bang_11.csv` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__table_bang_11.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Phần Chú thích chân bảng (footnotes) bị lẫn/lặp lại dòng tiêu đề mục 3 ('3. Phòng câu lạc bộ...') từ thân bảng; chú thích 1) và 2) bị gộp thành một mục, đoạn cuối chú thích 1) bị thay bằng '...' ('...quản lý dữ liệu...') và lặp ký hiệu '2)' hai lần ('2) Nhà công cộng...: 2) Nhà ở ký túc xá...').

### 9. 🚩 `qcvn_06_2022_bxd` — `bang_a_1` (Bảng A.1 - Giới hạn chịu lửa tối thiểu của các cấu kiện xây dựng)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `59,60,61,62,63,64,65,66` | **Tệp**: `tables/csv/bang_a_1.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__table_bang_a_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Trang 59/119 của [PDF CHUẨN] chỉ có phần đầu Bảng A.1 (đến hàng 1), còn các trang 63, 65, 66/119 được ghép kèm lại là nội dung mục A.2.29, A.3, A.4 và Phụ lục B (thiếu các trang tiếp theo và chú thích của Bảng A.1); [RAW SCAN CÔNG BÁO] trang 59/162 cũng là mục 4.32–4.33, không phải Bảng A.1.

### 10. 🚩 `qcvn_06_2022_bxd` — `muc-e-3-3` (E.3.3  Tỷ lệ tổng diện tích lớn nhất của các lỗ mở không được bảo vệ chống cháy)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98` | **Tệp**: `annexes/phu_luc_e_khoang_cach_pccc.md` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-e-3-3.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] PDF đối chiếu gán nhầm phạm vi trang (hiển thị Trang 90 thuộc Phụ lục G và Trang 97, 98 thuộc Phụ lục H thay vì Phụ lục E Trang 81–82, làm thiếu Trang 82 chứa Bảng E.4b); ngoài ra bên phải tách rời tiêu đề Bảng E.4b (trống nội dung) khỏi tiêu đề 'Bảng 32 -'.

### 11. 🚩 `qcvn_06_2022_bxd` — `muc-H-2-12-10` (H.2.12.10  Xác định chiều cao PCCC theo số tầng trên mặt đất)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `103` | **Tệp**: `annexes/phu_luc_h_bac_chiu_lua_va_khoang_chay.md` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-H-2-12-10.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] CHÚ THÍCH 2 của Bảng H.8 bị tách vỡ câu thành danh sách phân cấp lỗi tại đoạn '(nhóm F1.1)' và '(nhóm F4.1) - không cho phép cao quá tầng 3'.

### 12. 🚩 `qcvn_07_2023_bxd` — `bang_p04_03` (Bảng 3 - Kích thước tối thiểu mặt cắt ngang đường đô thị)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `28,29` | **Tệp**: `tables/csv/bang_p04_03.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_07_2023_bxd__table_bang_p04_03.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cột "Loại đường" bị trống ở dòng đầu (100 km/h) và dòng cuối (60 km/h) của các nhóm gộp 3 dòng tại mục 1 (Đường cao tốc đô thị), mục 2 (Đường trục chính đô thị) và mục 3 (Đường chính đô thị), chữ chỉ xuất hiện ở dòng giữa (80 km/h), không được forward-fill nhất quán như cột "Cấp đường" và các mục gộp 2 dòng (4, 5, 6).

### 13. 🚩 `qcvn_07_2023_bxd` — `bang_p09_01` (Bảng 1 - Tỷ lệ sử dụng đất trong cơ sở xử lý chất thải rắn)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `62,63,64,65,66` | **Tệp**: `tables/csv/bang_p09_01.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_07_2023_bxd__table_bang_p09_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bảng 1 thực tế nằm ở Trang 62–63 (2 trang), nhưng cột trái hiển thị Trang 62, 64, 65, 66: thiếu Trang 63 chứa phần cuối bảng (mục 5.2–6.4 và CHÚ THÍCH) và hiển thị nhầm các trang 64–66 thuộc điều khoản khác (Trang 66 sang QCVN 07-10). Ngoài ra, ở cột phải ngay sau dòng 3.5 lại ghi "4. Bãi chôn lấp chất thải rắn hợp vệ sinh" thay vì "4. Cơ sở chế biến chất thải rắn thành nhiên liệu" như [PDF CHUẨN] Trang 62.

### 14. 🚩 `qcvn_12_2014_bxd` — `FIG_D_1` (Sơ đồ bố trí đèn, bề mặt làm việc và mắt người làm việc)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `58` | **Tệp**: `figures/images/hinh_d_1.png` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__figure_FIG_D_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Thiếu toàn bộ phần CHÚ DẪN (mục 1 đến 6) của Hình D.1 ở trang 58; cột phải gắn nhầm dòng CHÚ THÍCH ('Để chiếu sáng tại chỗ cần sử dụng các bóng đèn hoặc đèn phản xạ gương.') không xuất hiện ở trang 58.

### 15. 🚩 `qcvn_12_2014_bxd` — `bang_g_1` (Bảng G.1 - Kích thước nhỏ nhất cho phép của các phần tử làm điện cực nối đất làm từ vật liệu thông thường có xét đến khả năng chịu ăn mòn và độ bền cơ)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `64` | **Tệp**: `tables/csv/bang_g_1.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__table_bang_g_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Trong phần chú thích chân bảng mục (e), đơn vị bị mất ký hiệu µ ("50 m" thay vì "50 µm" như trong PDF chuẩn).

### 16. 🚩 `qcvn_12_2014_bxd` — `bang_i_1` (Bảng I.1 - Các quá điện áp tạm thời trong lưới hạ áp)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `67` | **Tệp**: `tables/csv/bang_i_1.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__table_bang_i_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cấu trúc bảng bị vỡ từ hàng thứ 5 (sơ đồ IT): các cột U1, U2, Uf của hàng "Nối RE và Z" bị bỏ trống, xuất hiện thẻ "<br>" thô và toàn bộ các hàng còn lại của phần IT bị tràn ra ngoài bảng dưới dạng văn bản phân tách bằng dấu "|".

### 17. 🚩 `tcvn_2737_2023` — `bang_f_6` (Bảng F.6 - Hệ số khí động áp lực ngoài $c_{e}$ cho mái dốc bốn phía)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `35,36` | **Tệp**: `tables/csv/bang_f_6.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_f_6.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cấu trúc bảng bị vỡ hoàn toàn: chỉ dựng 2 cột với dòng tiêu đề lặp, toàn bộ tiêu đề cột F..N và các dòng dữ liệu bị đổ thành chuỗi thô ngăn cách bởi | và <br>; đồng thời bị thiếu CHÚ THÍCH 3 ở phần chú thích chân bảng.

### 18. 🚩 `tcvn_2737_2023` — `bang_g_1` (Bảng G.1 - Độ võng đứng giới hạn $f_{u}$ và tải trọng tương ứng để xác định độ võng đứng f)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `50,51` | **Tệp**: `tables/csv/bang_g_1.csv` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_g_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Lặp chú thích ký hiệu L và a ở đầu và cuối phần chú thích chân bảng, xuất hiện thêm CHÚ THÍCH 6 không có trong PDF gốc (bảng kết thúc ở CHÚ THÍCH 5 trang 51), và cột Yêu cầu của 3 dòng nhóm A1 đến A6, A7, A8 bị đổi từ "Tâm lý" (PDF) thành "Tâm sinh lý".

### 19. 🚩 `tcvn_2737_2023` — `bang_g_4` (Bảng G.4 - Độ võng đứng giới hạn $f_{u}$ và tải trọng tương ứng để xác định độ võng đứng f)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `53,54,55` | **Tệp**: `tables/csv/bang_g_4.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_g_4.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Dòng "- tải trọng di chuyển trên ray:" bị điền nhầm/nhân bản giá trị "Công nghệ", "L/350" và "Giá trị bất lợi hơn trong hai giá trị: ... - tải trọng do một xe xếp tải" từ dòng "- các tải trọng di chuyển..." phía trên (PDF gốc Trang 54 để trống các ô này); dòng 2d bị sai ký hiệu so sánh ("L = 6" và "L = 24" thay vì "L ≤ 6" và "L ≥ 24" như PDF gốc); phần Chú thích chân bảng bị lặp đôi định nghĩa ký hiệu L và a.

### 20. 🚩 `tcvn_5575_2024` — `bang_08` (Bảng 8 - Độ mảnh quy đổi của cấu kiện tiết diện rỗng $\lambda_{ef}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `21,22,23` | **Tệp**: `tables/csv/bang_08.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_08.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ô công thức (15) ở hàng Loại 2, cột "có thanh giằng" bị bỏ trống hoàn toàn (mất công thức $\lambda_{ef} = \sqrt{\lambda_{max}^2 + \alpha_1 A/A_{d1} + \alpha_2 A/A_{d2}}\ (15)$ so với PDF trang 21). Ngoài ra ở Chú thích chân bảng, ký hiệu $I_1, I_2$ và $I_b$ bị biến dạng thành $I_b, I_{b1}, I_{b2}$ và $I_1$.

### 21. 🚩 `tcvn_5575_2024` — `bang_09` (Bảng 9 - Độ mảnh quy ước giới hạn của bản bụng cấu kiện chịu nén đúng tâm có tiết diện đặc $\bar{\lambda}_{uw}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `24,25,26,27` | **Tệp**: `tables/csv/bang_09.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_09.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Trong CHÚ THÍCH 3 ở chân bảng (PDF trang 25), ký hiệu `Dấu "≤"` bị sai thành `Dấu "s"` và biến $\bar{\lambda}_{uw}$ bị biến dạng thành $f_{yw}$ (kèm lỗi chính tả "về phải" thay vì "vế phải").

### 22. 🚩 `tcvn_5575_2024` — `bang_23` (Bảng 23 - Độ mảnh quy ước giới hạn của bản bụng cấu kiện chịu nén lệch tâm (hoặc nén uốn) $\lambda _{uw}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `49,50,51,52` | **Tệp**: `tables/csv/bang_23.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_23.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Hàng 1 cột 3 bị mất ký hiệu $\bar{\lambda}_x$ trước `< 2` (chỉ còn `< 2`); ngoài ra trong CHÚ THÍCH 1-4 ở phần chân bảng, các ký hiệu $\bar{\lambda}_{uw}$ và $\bar{\lambda}_x$ bị mất dấu gạch ngang trên đầu (`\bar{}`) so với PDF gốc.

### 23. 🚩 `tcvn_5575_2024` — `bang_24` (Bảng 24 - Độ mảnh quy ước giới hạn của phần vươn cánh $\lambda _{uf}$ hoặc bản cánh $\lambda _{uf,1}$ của cấu kiện chịu nén lệch tâm (hoặc nén uốn))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `51,52,53` | **Tệp**: `tables/csv/bang_24.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_24.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Toàn bộ các ký hiệu $\bar{\lambda}$ ($\bar{\lambda}_{uf}$, $\bar{\lambda}_{uf,1}$, $\bar{\lambda}_{uf0}$, $\bar{\lambda}_{uf0,1}$, $\bar{\lambda}_x$, $\bar{\lambda}_y$) trong tiêu đề bảng, tiêu đề cột 4, các công thức (131)-(134) và phần chú thích chân bảng đều bị mất dấu gạch ngang trên đầu (`\bar{}`) so với PDF gốc.

### 24. 🚩 `tcvn_5575_2024` — `bang_g_7` (Bảng G.7 - Hệ số chiều dài tính toán của cột tiết diện không đổi với liên kết đàn hồi hai đầu)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `129,130` | **Tệp**: `tables/csv/bang_g_7.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_g_7.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bảng gốc chỉ có 8 dòng công thức (G.6)–(G.13) nhưng bảng trích xuất tách thành 11 dòng làm lặp và lệch hàng: dòng 4–5 bị lặp (G.9) với ô cột 4 của dòng 4 bị trống; dòng 10–11 bị tách lệch (G.12)/(G.13) khi dòng 10 ghép điều kiện 0 ≤ n_1 ≤ π^2, n = 0 với sơ đồ và biểu thức π/√n_1 của (G.13) (thiếu nhãn (G.13)), còn dòng 11 giữ n_1 > π^2 với 1,0 (G.13).

### 25. 🚩 `tcvn_5575_2024` — `bang_g_8` (Bảng G.8 - Các hệ số $C_{m}$ và $C_{n}$ của cột khung)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `130` | **Tệp**: `tables/csv/bang_g_8.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_g_8.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bản đối chiếu PDF bên trái chỉ hiển thị Trang 130/177 (chứa 7 dòng đầu của Bảng G.8), bị thiếu Trang 131/177 chứa 3 dòng cuối (dòng 8–10 tương ứng (G.8), (G.11), (G.10) ở bảng trích xuất bên phải).

### 26. 🚩 `tcvn_5575_2024` — `bang_g_9` (Bảng G.9 - Các hệ số chiều dài tính toán μ và $\mu_{2}$ của các thanh giao nhau)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `131,132` | **Tệp**: `tables/csv/bang_g_9.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_g_9.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Sai dấu toán học trong 4 công thức ở cột "Các hệ số μ và μ₂": Mục 1 (hàng 1) bản gốc là \sqrt{(m-\alpha_2)/(m+\alpha_2)} nhưng bản trích xuất thành \sqrt{(m+\alpha_2)/(m+\alpha_2)}; Mục 1 (hàng 2) mẫu số bản gốc là \alpha_2(m-\alpha_2) bị đổi thành \alpha_2(m+\alpha_2); Mục 3 (hàng 4-5) 1 - 0,82(\alpha_2/m) bị đổi thành 1 + 0,82(\alpha_2/m); Mục 5 (hàng 7, Trang 132) (1 - \alpha_2/m) bị đổi thành (1 + \alpha_2/m).

### 27. 🚩 `tcvn_5575_2024` — `bang_h_1` (Bảng H.1 - Nhóm cấu kiện và liên kết kết cấu khi tính toán chịu mỏi)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `132,133,134,135` | **Tệp**: `tables/csv/bang_h_1.csv` | **Loại lỗi**: `diagram_missing`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_h_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Thiếu sơ đồ hình vẽ trong cột "Sơ đồ cấu kiện và vị trí của tiết diện tính toán": Mục 12 (hàng 16) chỉ có sơ đồ a) từ Trang 133, thiếu 2 sơ đồ b) và c) từ Trang 134; Mục 19 (hàng 23) chỉ có các sơ đồ a), b), c) từ Trang 134, thiếu sơ đồ d) từ Trang 135.

### 28. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_09` (Bảng 09 (CHƯƠNG II. BẢNG DỮ LIỆU))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `83,84,85,86,87,88,89,90` | **Tệp**: `tables/csv/bang_09.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_09.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bảng gốc PDF chỉ có 2 cột nhưng bảng trích xuất có 3 cột (34 x 3, dư 1 cột ảo/trống), đồng thời dòng dữ liệu đầu tiên (CDNT 1.1) bị đẩy làm hàng tiêu đề (thead) in đậm thay vì hàng dữ liệu.

### 29. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_15` (Bảng 15 (CHƯƠNG II. BẢNG DỮ LIỆU))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `191,192,193,194,195,196,197,198` | **Tệp**: `tables/csv/bang_15.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_15.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] LEFT PDF hiển thị Chương II. Bảng dữ liệu của Phụ lục III (Trang 191, 195, 197, 198, trong đó Đồng tiền dự thầu là CDNDT 17.1, Bảo đảm dự thầu là CDNDT 17.2/17.4, Hiệu lực HSDT là CDNDT 18.1), không khớp với Bảng 15 bên RIGHT (nơi Đồng tiền dự thầu là 16.1, Bảo đảm dự thầu là 17.1 và nội dung Tổng vốn đầu tư ở mục 1.1 khác với Trang 191). Ngoài ra, bảng bên RIGHT bị lỗi cấu trúc: cột 1 (CDNDT) bị cắt ghép sai thành CD/ĐT/CON, hàng dữ liệu đầu (CDNDT 1.1) bị đưa lên làm header bảng, và số hiệu mục (1.3, 1.4, 5.1, 16.1...) bị chèn lặp vào giữa nội dung cột 2.

