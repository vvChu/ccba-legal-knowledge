# Báo Cáo Kiểm Toán Thị Giác & Ngữ Nghĩa 1-1 Tự Động (OKF v2.5 — 10 Bundle Mẫu Phân Tầng)

- **Thời điểm xuất**: `2026-12-31T15:41:44.958785+00:00`
- **Chế độ an toàn**: `Read-Only` tuyệt đối trên `legal_docs/` (`0` tệp nguồn bị sửa tự động).
- **Tầng 1 (Deterministic 1:1 Page-Slice Scan)**: Đã quét **`4528` / `4523` mục (`100%`)** `[đo thực tế]`, phát hiện `2` tín hiệu chuyển lên Tầng 2.
- **Cổng Hiệu Chuẩn Độc Lập (`Outside Check` — 25 Thẻ Mù)**: **`PASSED`** — Recall lỗi cấy = **`90.0%`** (`18/20`, ngưỡng `>= 90%`), Specificity mẫu sạch = **`80.0%`** (`4/5`, ngưỡng `>= 80%`) `[đo thực tế]`.
- **Tầng 2 (Multimodal Side-by-Side Visual Judge `@165 DPI`)**: Đã đối chiếu trực quan **`103` cặp thẻ PDF ↔ OKF HTML**, kết quả: **`67` mục Đạt (`✅`)** | **`36` mục Gắn cờ (`🚩`)** `[đo thực tế]`.

## 1. Thống Kê Theo Từng Bundle Mẫu Phân Tầng

| Bundle Mẫu | Tầng 1 Quét (`100%`) | Tín Hiệu Tầng 1 | Tầng 2 Chấm Thị Giác | Đạt (`✅`) | Gắn Cờ (`🚩`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `14_vbhn_bgddt` | `148` | `0` | `6` | `2` | **`4`** |
| `luat_57_2024_qh15` | `95` | `0` | `1` | `1` | **`0`** |
| `nghi_dinh_217_2026_nd_cp` | `524` | `0` | `3` | `2` | **`1`** |
| `qcvn_06_2022_bxd` | `798` | `0` | `15` | `11` | **`4`** |
| `qcvn_07_2023_bxd` | `1032` | `0` | `9` | `8` | **`1`** |
| `qcvn_12_2014_bxd` | `433` | `0` | `15` | `12` | **`3`** |
| `tcvn_2737_2023` | `329` | `2` | `15` | `8` | **`7`** |
| `tcvn_5575_2024` | `939` | `0` | `17` | `8` | **`9`** |
| `thong_tu_03_2024_tt_bkhdt` | `69` | `0` | `10` | `8` | **`2`** |
| `thong_tu_36_2026_tt_bxd` | `161` | `0` | `12` | `7` | **`5`** |

## 2. Danh Sách Chi Tiết Các Mục Bị Gắn Cờ `🚩` Cần Chuyên Gia Duyệt Nghiệm Thu

### 1. 🚩 `14_vbhn_bgddt` — `bang_01` (Bảng 01 (PHỤ LỤC I))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `38,39,40,41,42` | **Tệp**: `tables/csv/bang_01.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bảng 01 thuộc Phụ lục I (Trường Mầm non, nằm ở Trang 38–40 trên PDF), nhưng cột PDF đối chiếu lại ánh xạ Trang 38, 40, 41, 42 — bỏ sót Trang 39 (chứa các mục 1.3–1.5 của Phụ lục I) và hiển thị nhầm Trang 41–42 thuộc Phụ lục II (Trường Tiểu học).

### 2. 🚩 `14_vbhn_bgddt` — `bang_02` (Bảng 02 (PHỤ LỤC II))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `41,42,43,44,45,46,47,48` | **Tệp**: `tables/csv/bang_02.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_02.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bảng 02 (Phụ lục II - Trường Tiểu học) chỉ đúng ở trang 41; các trang đối chiếu 45 và 47 thuộc Phụ lục III (Trường THCS, có mục 2.1[63] và 5.7[65] Nhà văn hóa không có trong Bảng 02), còn trang 48 là đầu Phụ lục IV (Trường THPT). Thiếu các trang tiếp theo và cuối bảng thực tế của Phụ lục II (trang 42-43).

### 3. 🚩 `14_vbhn_bgddt` — `bang_03` (Bảng 03 (PHỤ LỤC III))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `44,45,46,47,48,49,50` | **Tệp**: `tables/csv/bang_03.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_03.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bảng 03 (Phụ lục III - Trường THCS) kết thúc ở trang 47 (mục 5.7[65] Nhà văn hóa), nhưng lại ánh xạ dư sang trang 49 và 50 vốn thuộc Phụ lục IV (Trường THPT, chứa mục 2.1[66], 3.7[67], 5.7[68] và chú thích 66-68), đồng thời bỏ sót các trang giữa thực tế của Phụ lục III (trang 45-46).

### 4. 🚩 `14_vbhn_bgddt` — `phu-luc-iv` (Phụ lục IV — ĐỊNH MỨC DIỆN TÍCH SÀN XÂY DỰNG CÁC HẠNG MỤC CÔNG TRÌNH TRƯỜNG TRUNG HỌC PHỔ THÔNG)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `48,49,50` | **Tệp**: `annexes/phu_luc_iv_dinh_muc_dien_tich_san_xay_dung_cac_hang.md` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__clause_phu-luc-iv.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Chú thích [1] từ Trang 1 (kèm các đoạn Căn cứ ban hành) và các chú thích [60]–[65] (cùng 66 khối nội dung lược hiển thị giữa chúng) thuộc các điều/phụ lục trước bị gộp nhầm vào cuối Phụ lục IV, trong khi trên PDF Trang 48–50 Phụ lục IV chỉ có các chú thích [66], [67], [68].

### 5. 🚩 `nghi_dinh_217_2026_nd_cp` — `phu_luc_i_mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha` (Tờ trình thẩm định Báo cáo nghiên cứu khả thi)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `76,77,78,79` | **Tệp**: `templates/phu_luc_i/mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha.md` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/nghi_dinh_217_2026_nd_cp__template_phu_luc_i_mau_01_to_trinh_tham_dinh_bao_cao_nghien_cuu_kha.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Mục "Nơi nhận" bị mất chữ "tỉnh": PDF gốc ghi "UBND cấp tỉnh... (để biết và quản lý)6;", bản trích xuất chỉ còn "UBND cấp... (để biết và quản lý)6;".

### 6. 🚩 `qcvn_06_2022_bxd` — `bang_11` (Bảng 11 - Số tia phun chữa cháy và lưu lượng nước tối thiểu đối với hệ thống họng nước chữa cháy trong nhà)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `43,44` | **Tệp**: `tables/csv/bang_11.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__table_bang_11.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Dòng phân nhóm '3. Phòng câu lạc bộ có sân khấu, nhà hát, rạp chiếu phim, phòng có trang bị thiết bị nghe nhìn (sinh hoạt, hội thảo và tương tự)' bị rớt khỏi thân bảng (khiến 2 dòng '≤ 300 chỗ' và '> 300 chỗ' bị gộp vào mục '2. Nhà hành chính 1)') và bị đẩy nhầm xuống phần 'Chú thích chân bảng (footnotes)'.

### 7. 🚩 `qcvn_06_2022_bxd` — `bang_a_1` (Bảng A.1 - Giới hạn chịu lửa tối thiểu của các cấu kiện xây dựng)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `59,60,61,62,63,64,65,66` | **Tệp**: `tables/csv/bang_a_1.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__table_bang_a_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Trang 59/119 của [PDF CHUẨN] chỉ chứa phần đầu Bảng A.1 (hàng 1), nhưng các trang 63, 65, 66/119 hiển thị nhầm sang mục A.2.9, A.3, A.4 và Phụ lục B (bỏ sót trang 60 chứa phần tiếp theo và chú thích của Bảng A.1); [RAW SCAN CÔNG BÁO] trang 58/182 cũng hiển thị nhầm mục 4.32–4.33.

### 8. 🚩 `qcvn_06_2022_bxd` — `muc-e-3-3` (E.3.3  Tỷ lệ tổng diện tích lớn nhất của các lỗ mở không được bảo vệ chống cháy)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98` | **Tệp**: `annexes/phu_luc_e_khoang_cach_pccc.md` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-e-3-3.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Trang PDF đối chiếu bên trái hiển thị Trang 81, 90, 97, 98: chỉ Trang 81 thuộc mục E.3.3 (Bảng E.3 và phần đầu Bảng E.4a), thiếu Trang 82 (phần tiếp Bảng E.4a và Bảng E.4b), đồng thời gán nhầm Trang 90 (Phụ lục G) và Trang 97, 98 (Phụ lục H: Bảng H.1–H.4) không liên quan đến E.3.3.

### 9. 🚩 `qcvn_06_2022_bxd` — `muc-H-2-12-10` (H.2.12.10  Xác định chiều cao PCCC theo số tầng trên mặt đất)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `103` | **Tệp**: `annexes/phu_luc_h_bac_chiu_lua_va_khoang_chay.md` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-H-2-12-10.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] CHÚ THÍCH 2 của Bảng H.8 bị tách dòng và hỏng định dạng danh sách giữa cụm "(nhóm F1.1)" và "(nhóm F4.1) -": bị ngắt thành "(nhóm F1." + bullet "• 1), ..." và "(nhóm F4." + "1. • không cho phép cao quá tầng 3." (mất dấu ngoặc ")" ở F4.1).

### 10. 🚩 `qcvn_07_2023_bxd` — `bang_p09_01` (Bảng 1 - Tỷ lệ sử dụng đất trong cơ sở xử lý chất thải rắn)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `62,63,64,65,66` | **Tệp**: `tables/csv/bang_p09_01.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_07_2023_bxd__table_bang_p09_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bảng 1 thực tế nằm ở trang 62–63 của PDF, nhưng bản đối chiếu thiếu mất trang 63 (chứa phần cuối bảng từ mục 5.2–6.4 và CHÚ THÍCH 1–2) và thay vào đó hiển thị các trang 64, 65, 66 thuộc các phần khác (Bảng 2, mục 2.3.5.4–3.3 và QCVN 07-10:2023/BXD).

### 11. 🚩 `qcvn_12_2014_bxd` — `FIG_D_1` (Sơ đồ bố trí đèn, bề mặt làm việc và mắt người làm việc)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `58` | **Tệp**: `figures/images/hinh_d_1.png` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__figure_FIG_D_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Thiếu toàn bộ phần CHÚ DẪN (mục 1 đến 6) của Hình D.1 so với bản PDF gốc trang 58.

### 12. 🚩 `qcvn_12_2014_bxd` — `bang_g_1` (Bảng G.1 - Kích thước nhỏ nhất cho phép của các phần tử làm điện cực nối đất làm từ vật liệu thông thường có xét đến khả năng chịu ăn mòn và độ bền cơ)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `64` | **Tệp**: `tables/csv/bang_g_1.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__table_bang_g_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Trong chú thích chân bảng (d) thứ hai, đơn vị '50 µm' ở PDF gốc bị mất ký tự 'µ' thành '50 m'.

### 13. 🚩 `qcvn_12_2014_bxd` — `bang_m_1` (Bảng M.1 - Vật liệu, cấu hình và tiết diện nhỏ nhất cho phép của dây thu sét, dây dẫn xuống đất của LPS)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `70` | **Tệp**: `tables/csv/bang_m_1.csv` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_12_2014_bxd__table_bang_m_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Chú thích chân bảng (c) bị lặp lại hai lần ở cuối phần chú thích chân bảng.

### 14. 🚩 `tcvn_2737_2023` — `bang_04` (Bảng 4 - Giá trị tiêu chuẩn của tải trọng tạm thời ngắn hạn phân bố đều $q_{k,t}$ lên sàn, mái, cầu thang bộ)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `9,10,11` | **Tệp**: `tables/csv/bang_04.csv` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_04.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Chú thích "1) Tải trọng cho các khu vực này lấy theo nhiệm vụ thiết kế trên cơ sở giải pháp công nghệ, nhưng không nhỏ hơn các giá trị nêu tại các khu vực L1 và L2." bị lặp 2 lần: vừa nằm như một dòng cuối trong bảng (sau L2), vừa bị tách lặp lại ở mục "Chú thích chân bảng (footnotes)" -> "Chú thích:".

### 15. 🚩 `tcvn_2737_2023` — `FIG_TCVN2737_D_3` (Hình ảnh minh họa địa hình dạng C)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `25` | **Tệp**: `figures/images/hinh_d_3.png` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__figure_FIG_TCVN2737_D_3.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Hình ảnh và tên hình khớp 1:1, nhưng mục 'Chú dẫn & Chú thích' thêm khối 'CHÚ THÍCH: 1. Dạng A... 2. Dạng B... 3. Dạng C...' không tồn tại trong Phụ lục D trên cả [PDF CHUẨN] (Trang 25/57) lẫn [RAW SCAN CÔNG BÁO] (Trang 39/87).

### 16. 🚩 `tcvn_2737_2023` — `FIG_TCVN2737_F_1` (Các vùng trên tường phẳng, hàng rào và kết cấu tương tự)
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `28` | **Tệp**: `figures/images/hinh_f_1.png` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__figure_FIG_TCVN2737_F_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Hình vẽ 3 trường hợp (Khi L > 4h, Khi L <= 4h, Khi L <= 2h) và tiêu đề khớp [RAW SCAN CÔNG BÁO] (Trang 43/87), nhưng khối [!NOTE] bên dưới chứa thông số sai so với Hình F.1/Bảng F.1: nêu 'e = min(b, 2h)', 'l (chiều dài)', 'Vùng D (mặt đón gió)' và 'Vùng E (mặt hút gió)' trong khi tài liệu gốc chỉ có L, h và các vùng A, B, C, D (không có b, e hay Vùng E).

### 17. 🚩 `tcvn_2737_2023` — `bang_f_6` (Bảng F.6 - Hệ số khí động áp lực ngoài $c_{e}$ cho mái dốc bốn phía)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `35,36` | **Tệp**: `tables/csv/bang_f_6.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_f_6.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cấu trúc lưới bảng bị hỏng nặng: tiêu đề gộp "Các vùng khi góc hướng gió θ = 0° và θ = 90°" bị dồn vào riêng cột F; nhiều giá trị ở cột G, H bị mất ở các dòng dương khiến các giá trị cột I–N bị xô lệch cột và mất dấu âm "-" hàng loạt.

### 18. 🚩 `tcvn_2737_2023` — `bang_f_15` (Bảng F.15 - Độ mảnh hiệu dụng $\lambda_{e}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `48` | **Tệp**: `tables/csv/bang_f_15.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_f_15.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Tiêu đề cột 4 bị mất ký hiệu vô cực: PDF gốc ghi "λ_e = ∞" nhưng bản trích xuất chỉ còn "λ_e =".

### 19. 🚩 `tcvn_2737_2023` — `bang_g_1` (Bảng G.1 - Độ võng đứng giới hạn $f_{u}$ và tải trọng tương ứng để xác định độ võng đứng f)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `50,51,52` | **Tệp**: `tables/csv/bang_g_1.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_g_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Thiếu toàn bộ nhóm 3 dòng thứ hai của mục 2a (L = 6, L = 24 (12), L ≥ 36 (24)) so với PDF gốc trang 51; đồng thời dòng 2 của mục 3 ghi sai cột Yêu cầu thành "Thẩm mỹ - tâm sinh lý" (PDF gốc là "Tâm sinh lý") và lặp lại phần Ký hiệu ở cuối chú thích.

### 20. 🚩 `tcvn_2737_2023` — `bang_g_4` (Bảng G.4 - Độ võng đứng giới hạn $f_{u}$ và tải trọng tương ứng để xác định độ võng đứng f)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `53,54,55` | **Tệp**: `tables/csv/bang_g_4.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_g_4.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Lỗi ghép dòng qua ngắt trang 53-54 ở mục 2c: dòng tiêu đề con "- tải trọng di chuyển trên ray:" bị gán nhầm "Công nghệ | L/350" và lặp lại đoạn "- 0,7 lần giá trị tiêu chuẩn... - tải trọng do một xe xếp tải" (vốn thuộc dòng "- các tải trọng di chuyển..." ngay trên). Ngoài ra dòng cha "d) Mái và sàn tầng của lối đi bộ..." cũng bị gán lặp "L/200" và mô tả tải trọng của dòng con "L <= 12"; chú thích chân bảng lặp 2 lần định nghĩa L, a; và ảnh [RAW SCAN CÔNG BÁO] hiển thị sai trang (Trang 49/67 thuộc mục F.4).

### 21. 🚩 `tcvn_5575_2024` — `bang_22` (Bảng 22 - Các hệ số α và β)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `46,47,48` | **Tệp**: `tables/csv/bang_22.csv` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_22.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ô hàng 4 cột 6 bị lọt thẻ HTML thô "<br>" hiển thị thành văn bản trước "β = 1 khi I_2/I_1 < 0,5". Các ô và ký hiệu khác khớp bản PDF.

### 22. 🚩 `tcvn_5575_2024` — `bang_23` (Bảng 23 - Độ mảnh quy ước giới hạn của bản bụng cấu kiện chịu nén lệch tâm (hoặc nén uốn) $\lambda _{uw}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `49,50,51,52` | **Tệp**: `tables/csv/bang_23.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_23.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Mất dấu gạch ngang trên đầu (\bar{}) ở các ký hiệu \bar{\lambda}_{uw}, \bar{\lambda}_{uw1}, \bar{\lambda}_{uw2}, \bar{\lambda}_x (tiêu đề, cột 4, công thức 124–129 và chú thích); bị rớt các biểu thức toán trong chú thích (\beta = 0,15\tau/\sigma_1, \tau = V/(h_w t_w), \tau = V/(2h_w t_w) để lại khoảng trắng) và c_{cr} thành Ccr.

### 23. 🚩 `tcvn_5575_2024` — `bang_24` (Bảng 24 - Độ mảnh quy ước giới hạn của phần vươn cánh $\lambda _{uf}$ hoặc bản cánh $\lambda _{uf,1}$ của cấu kiện chịu nén lệch tâm (hoặc nén uốn))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `51,52,53` | **Tệp**: `tables/csv/bang_24.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_24.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Mất dấu gạch ngang trên đầu (\bar{}) ở toàn bộ ký hiệu \bar{\lambda}_{uf}, \bar{\lambda}_{uf,1}, \bar{\lambda}_{ufc}, \bar{\lambda}_x, \bar{\lambda}_y trong tiêu đề, tiêu đề cột 4, các công thức (131)–(134) và phần chú thích chân bảng.

### 24. 🚩 `tcvn_5575_2024` — `bang_32` (Bảng 32 - Hệ số chiều dài tính toán µ của cột tiết diện không đổi trong mặt phẳng khung với tải trọng tác dụng như nhau vào các nút nằm trên cùng một mức cao độ)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `57,58,59,60` | **Tệp**: `tables/csv/bang_32.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_32.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cấu trúc cột bị lệch và sinh cột thừa: header có 4 cột nhưng các dòng dữ liệu có 5-6 cột do chèn tên phân mục ("1. Khung tự do", "Tầng trên cùng", "Tầng giữa", "Tầng dưới cùng", "Các trường hợp riêng", "2. Khung không tự do") thành cột riêng, đẩy sơ đồ và các hệ số lệch sang phải và tràn ra ngoài khung bảng.

### 25. 🚩 `tcvn_5575_2024` — `bang_d_2` (Bảng D.2 - Hệ số ảnh hưởng của hình dạng tiết diện η)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `112,113` | **Tệp**: `tables/csv/bang_d_2.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_d_2.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Chú thích 2 ở chân bảng ghi "giá trị η_5" thay vì "giá trị η" như PDF gốc.

### 26. 🚩 `tcvn_5575_2024` — `bang_f_1` (Bảng F.1 - Hệ số Ψ cho dầm tiết diện chữ I có hai trục đối xứng)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `122,123` | **Tệp**: `tables/csv/bang_f_1.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_f_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cột 2 ('Loại tải trọng trong nhịp') bị để trống hoàn toàn ở các dòng 1–9 và 11–15, trong khi cả sơ đồ tải trọng (thuộc cột 2) và biểu đồ mô men (thuộc cột 3) bị gộp chung vào cột 3 ('Biểu đồ Mx trên đoạn Lef — Biểu đồ Mx trên đoạn Lef', tiêu đề cột 3 cũng bị lặp tên).

### 27. 🚩 `tcvn_5575_2024` — `bang_g_7` (Bảng G.7 - Hệ số chiều dài tính toán của cột tiết diện không đổi với liên kết đàn hồi hai đầu)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `129,130` | **Tệp**: `tables/csv/bang_g_7.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_g_7.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Tại cột 2 ('Công thức tính hệ số μ') ở các dòng 5–7, ký hiệu \psi trong PDF gốc (0,5\sqrt{[(n+4,8)(\psi n+4,8)]/[(n+2,4)(\psi n+2,4)]}) bị trích xuất sai thành \varphi ((\varphi n+4,8) và (\varphi n+2,4)).

### 28. 🚩 `tcvn_5575_2024` — `bang_g_8` (Bảng G.8 - Các hệ số $C_{m}$ và $C_{n}$ của cột khung)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `130` | **Tệp**: `tables/csv/bang_g_8.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_g_8.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Cột trái chỉ hiển thị Trang 130 (dừng ở dòng 7 ứng với công thức (G.9)), bị thiếu Trang 131 là trang chứa 3 dòng cuối (dòng 8–10: (G.8), (G.11), (G.10)) của Bảng G.8 ở cột phải.

### 29. 🚩 `tcvn_5575_2024` — `bang_h_1` (Bảng H.1 - Nhóm cấu kiện và liên kết kết cấu khi tính toán chịu mỏi)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `132,133,134` | **Tệp**: `tables/csv/bang_h_1.csv` | **Loại lỗi**: `page_mismatch`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_h_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bảng H.1 trên cột phải có đầy đủ các mục đến hết 19 d), 20, 21 và CHÚ THÍCH chân bảng, nhưng cột trái chỉ hiển thị Trang 132, 133, 134 (dừng tại mục 19 c)), thiếu trang cuối cùng của bảng (Trang 135).

### 30. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_01_2` (Bảng số 01 — YÊU CẦU SƠ BỘ VỀ NĂNG LỰC, KINH NGHIỆM)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `26,27,28,29` | **Tệp**: `tables/csv/bang_01_2.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_01_2.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ô gộp dọc (vMerge) ở cột Yêu cầu giữa hàng tiêu đề nhóm 2 (Kinh nghiệm thực hiện các dự án tương tự) và hàng 2.1 bị forward-fill làm lặp lại nguyên văn toàn bộ nội dung chi tiết của mục 2.1 ở cả hai hàng 2 và 2.1.

### 31. 🚩 `thong_tu_03_2024_tt_bkhdt` — `bang_09` (Bảng 09 (CHƯƠNG II. BẢNG DỮ LIỆU))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `83,84,85,86,87,88,89,90` | **Tệp**: `tables/csv/bang_09.csv` | **Loại lỗi**: `dropped_text`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_03_2024_tt_bkhdt__table_bang_09.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Mục CDNDT 13 bị sót các nội dung gạch đầu dòng ở trang 87 ('- Phương án đầu tư, xây dựng công trình dự án...', '- Phương án thiết kế kiến trúc...'), đồng thời thiếu hàng CDNDT 15.1 (trang 89-90) do toàn bộ phần 'Thành phần đề xuất về tài chính của nhà đầu tư gồm...' bị gộp lẫn vào cuối ô CDNDT 13.

### 32. 🚩 `thong_tu_36_2026_tt_bxd` — `MEDIA_phu_luc_i_img_02` (Hình minh họa nội tuyến (phu_luc_i_img_02))
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `16` | **Tệp**: `figures/images/phu_luc_i_img_02.png` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__figure_MEDIA_phu_luc_i_img_02.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Lỗi đảo thứ tự câu trong ngữ cảnh văn bản: dòng '• chi phí bồi thường, hỗ trợ và tái định cư được xác định theo quy định tại điểm 2.1 phần I Phụ lục này;' bị đặt trước ảnh ký hiệu 'G^{SB}_{BT,TĐC}:' thay vì đứng sau ký hiệu này như trong PDF gốc (Trang 16/104).

### 33. 🚩 `thong_tu_36_2026_tt_bxd` — `MEDIA_phu_luc_i_img_03` (Hình minh họa nội tuyến (phu_luc_i_img_03))
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `16` | **Tệp**: `figures/images/phu_luc_i_img_03.png` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__figure_MEDIA_phu_luc_i_img_03.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ký hiệu nội tuyến G_{DP}^{SB}: bị tách khỏi đầu dòng giải thích ("- G_{DP}^{SB}: chi phí dự phòng...") và đẩy xuống thành khối riêng sau dấu đầu dòng ("• chi phí dự phòng..." rồi mới tới ảnh G_{DP}^{SB}:), làm sai thứ tự câu/định nghĩa.

### 34. 🚩 `thong_tu_36_2026_tt_bxd` — `MEDIA_phu_luc_i_img_05` (Hình minh họa nội tuyến (phu_luc_i_img_05))
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `17` | **Tệp**: `figures/images/phu_luc_i_img_05.png` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__figure_MEDIA_phu_luc_i_img_05.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ký hiệu nội tuyến G_{BT,TDC}^{SB}: bị tách khỏi đầu dòng giải thích ("- G_{BT,TDC}^{SB}: chi phí bồi thường...") và đẩy xuống thành khối riêng sau dấu đầu dòng ("• chi phí bồi thường, hỗ trợ và tái định cư;" rồi mới tới ảnh G_{BT,TDC}^{SB}: nằm ngay trên "• chi phí xây dựng;"), làm sai thứ tự câu/định nghĩa.

### 35. 🚩 `thong_tu_36_2026_tt_bxd` — `MEDIA_phu_luc_i_img_06` (Hình minh họa nội tuyến (phu_luc_i_img_06))
- **Ngăn kéo**: `figures` | **Trang PDF gốc**: `17` | **Tệp**: `figures/images/phu_luc_i_img_06.png` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__figure_MEDIA_phu_luc_i_img_06.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Công thức ảnh nội tuyến G_{XD}^{SB}: bị tách ra đặt sau dòng "chi phí xây dựng;" (nằm giữa "chi phí xây dựng;" và "chi phí thiết bị;"), sai thứ tự so với trang 17 PDF gốc ("- G_{XD}^{SB}: chi phí xây dựng;").

### 36. 🚩 `thong_tu_36_2026_tt_bxd` — `phu_luc_vii_mau_03_cong_bo_gia_ca_may_va_thiet_bi_thi_cong` (Công bố giá ca máy và thiết bị thi công năm.... trên địa bàn tỉnh/thành phố......)
- **Ngăn kéo**: `templates` | **Trang PDF gốc**: `77,78,79,80,81,82` | **Tệp**: `templates/phu_luc_vii/mau_03_cong_bo_gia_ca_may_va_thiet_bi_thi_cong.md` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/thong_tu_36_2026_tt_bxd__template_phu_luc_vii_mau_03_cong_bo_gia_ca_may_va_thiet_bi_thi_cong.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Hàng chỉ số cột của bảng bị mất ô [1] tại cột STT và bị dịch trái 1 cột toàn bộ hàng ([2] nằm dưới STT, [3] dưới Mã hiệu, ..., [...] dưới Chi phí nhân công điều khiển máy, làm cột cuối Giá ca máy vùng/khu vực... bị trống).

