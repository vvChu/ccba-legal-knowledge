# Báo Cáo Kiểm Toán Thị Giác & Ngữ Nghĩa 1-1 Tự Động (OKF v2.5 — 10 Bundle Mẫu Phân Tầng)

- **Thời điểm xuất**: `2027-01-01T04:09:25.161546+00:00`
- **Chế độ an toàn**: `Read-Only` tuyệt đối trên `legal_docs/` (`0` tệp nguồn bị sửa tự động).
- **Tầng 1 (Deterministic 1:1 Page-Slice Scan)**: Đã quét **`4522` / `4523` mục (`100%`)** `[đo thực tế]`, phát hiện `2` tín hiệu chuyển lên Tầng 2.
- **Cổng Hiệu Chuẩn Độc Lập (`Outside Check` — 25 Thẻ Mù)**: **`PASSED`** — Recall lỗi cấy = **`100.0%`** (`20/20`, ngưỡng `>= 90%`), Specificity mẫu sạch = **`100.0%`** (`5/5`, ngưỡng `>= 80%`) `[đo thực tế]`.
- **Tầng 2 (Multimodal Side-by-Side Visual Judge `@165 DPI`)**: Đã đối chiếu trực quan **`105` cặp thẻ PDF ↔ OKF HTML**, kết quả: **`96` mục Đạt (`✅`)** | **`9` mục Gắn cờ (`🚩`)** `[đo thực tế]`.

## 1. Thống Kê Theo Từng Bundle Mẫu Phân Tầng

| Bundle Mẫu | Tầng 1 Quét (`100%`) | Tín Hiệu Tầng 1 | Tầng 2 Chấm Thị Giác | Đạt (`✅`) | Gắn Cờ (`🚩`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `14_vbhn_bgddt` | `148` | `0` | `5` | `3` | **`2`** |
| `luat_57_2024_qh15` | `95` | `0` | `6` | `6` | **`0`** |
| `nghi_dinh_217_2026_nd_cp` | `524` | `0` | `3` | `3` | **`0`** |
| `qcvn_06_2022_bxd` | `798` | `0` | `15` | `14` | **`1`** |
| `qcvn_07_2023_bxd` | `1032` | `0` | `9` | `8` | **`1`** |
| `qcvn_12_2014_bxd` | `427` | `0` | `15` | `15` | **`0`** |
| `tcvn_2737_2023` | `329` | `2` | `15` | `13` | **`2`** |
| `tcvn_5575_2024` | `939` | `0` | `15` | `12` | **`3`** |
| `thong_tu_03_2024_tt_bkhdt` | `69` | `0` | `10` | `10` | **`0`** |
| `thong_tu_36_2026_tt_bxd` | `161` | `0` | `12` | `12` | **`0`** |

## 2. Danh Sách Chi Tiết Các Mục Bị Gắn Cờ `🚩` Cần Chuyên Gia Duyệt Nghiệm Thu

### 1. 🚩 `14_vbhn_bgddt` — `bang_01` (Bảng 01 (PHỤ LỤC I))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `38,39,40,41` | **Tệp**: `tables/csv/bang_01.csv` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Sai lệch giá trị số liệu so với PDF gốc (Trang 38/50): tại dòng 'Khu sinh hoạt chung', cột 'Tiêu chuẩn mức độ 1' bị trích xuất thành '1,0m2/trẻ em' thay vì '1,50m²/trẻ em'; tại dòng 'Hiên chơi, đón trẻ', cột 'Tiêu chuẩn tối thiểu' ghi '0,50m2/trẻ em' thay vì '0,50m²/trẻ'.

### 2. 🚩 `14_vbhn_bgddt` — `bang_02` (Bảng 02 (PHỤ LỤC II))
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `41,42,43,44` | **Tệp**: `tables/csv/bang_02.csv` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/14_vbhn_bgddt__table_bang_02.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Sai lệch giá trị số liệu so với PDF gốc (Trang 41/50): tại dòng '2.1 [60] Thư viện', cột 'Tiêu chuẩn mức độ 1' bị trích xuất thành '- 0,06m2/học sinh' thay vì '- 0,60m²/học sinh'; tại dòng '1.4', cột 'Chú thích' dư dấu phẩy ('Tổng diện tích không, nhỏ hơn 60m2/phòng').

### 3. 🚩 `qcvn_06_2022_bxd` — `muc-e-3-3` (E.3.3  Tỷ lệ tổng diện tích lớn nhất của các lỗ mở không được bảo vệ chống cháy)
- **Ngăn kéo**: `clauses` | **Trang PDF gốc**: `81,82` | **Tệp**: `annexes/phu_luc_e_khoang_cach_pccc.md` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_06_2022_bxd__clause_muc-e-3-3.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Bảng E.3, Bảng E.4a (Bảng 31 -) và Bảng E.4b (Bảng 32 -) bị tách tiêu đề con (subheader) xuống thành hàng dữ liệu đầu tiên (<td>) và lặp tiêu đề cha ở <th>; đồng thời Bảng E.4a và E.4b bị chèn thêm tiêu đề cụt 'Bảng 31 -' và 'Bảng 32 -', và tại hàng 2,4 cột 14 của Bảng E.4b (Bảng 32 -) bị sai giá trị thành '2.5' thay vì '25' như PDF gốc.

### 4. 🚩 `qcvn_07_2023_bxd` — `bang_p04_01` (Bảng 1 - Các trị số giới hạn thiết kế bình đồ và mặt cắt dọc đường)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `26,27` | **Tệp**: `tables/csv/bang_p04_01.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/qcvn_07_2023_bxd__table_bang_p04_01.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Các cột giá trị số từ hàng 1 ('1. Bán kính đường cong nằm 1), m') đến hàng 8 ('5. Độ dốc siêu cao lớn nhất 5), %') bị dịch chuyển lên trên 1 hàng so với cột 'Các yếu tố': hàng '1. Bán kính đường cong nằm 1), m' (lẽ ra trống) lại chứa số liệu của 'a) Tối thiểu giới hạn' (400..15), kéo theo 'a)'.. '4.' nhận nhầm số liệu của hàng kế dưới và làm hàng '5. Độ dốc siêu cao lớn nhất 5), %' bị trống toàn bộ các cột số liệu.

### 5. 🚩 `tcvn_2737_2023` — `bang_f_6` (Bảng F.6 - Hệ số khí động áp lực ngoài $c_{e}$ cho mái dốc bốn phía)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `35` | **Tệp**: `tables/csv/bang_f_6.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_f_6.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Lỗi cấu trúc lưới và dịch cột nghiêm trọng: ở hàng góc dốc 5 (dòng +0,0), 15 (dòng +0,2), 45 (dòng +0,7), 60 và 75, các giá trị ở cột G và/hoặc H bị mất khiến các giá trị của vùng I–N bị dồn dịch sang trái vào các cột G–L (riêng hàng 5 dòng +0,0 còn thiếu một giá trị -0,6); tiêu đề gộp 2 tầng bị lặp cột 'Góc dốc' và không gộp ô 'Các vùng khi góc hướng gió'. Ngoài ra, chú thích chân bảng bị thiếu toàn bộ CHÚ THÍCH 3 và sai lệch nội dung CHÚ THÍCH 1 (mất cụm 'trên mặt đón gió', đổi '- 5°' thành '+ 5°') so với PDF gốc.

### 6. 🚩 `tcvn_2737_2023` — `bang_g_1` (Bảng G.1 - Độ võng đứng giới hạn $f_{u}$ và tải trọng tương ứng để xác định độ võng đứng f)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `50,51,52` | **Tệp**: `tables/csv/bang_g_1.csv` | **Loại lỗi**: `other`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_2737_2023__table_bang_g_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Tiêu đề cột 4 bị sai dấu thành "Tài trọng để xác định độ võng đứng f" (PDF gốc trang 50 là "Tải trọng để xác định độ võng đứng f").

### 7. 🚩 `tcvn_5575_2024` — `bang_08` (Bảng 8 - Độ mảnh quy đổi của cấu kiện tiết diện rỗng $\lambda_{ef}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `21,22` | **Tệp**: `tables/csv/bang_08.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_08.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Trong cả 6 công thức (11)–(16), dấu căn bậc hai chỉ bao trùm ký hiệu λ_y hoặc λ_max (\sqrt{λ_y}^2 + ..., \sqrt{λ_max}^2 + ...) thay vì bao trùm toàn bộ biểu thức dưới dấu căn như trong PDF gốc.

### 8. 🚩 `tcvn_5575_2024` — `bang_10` (Bảng 10 - Độ mảnh quy ước giới hạn của phần vươn cánh cấu kiện chịu nén đúng tâm có tiết diện đặc $\bar{\lambda}_{uf}$)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `26,27` | **Tệp**: `tables/csv/bang_10.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_10.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Trong Chú thích chân bảng (Trang 27 PDF), ký hiệu độ mảnh quy ước giới hạn \bar{\lambda}_{uf} bị trích xuất sai thành \bar{\lambda}_{ef}.

### 9. 🚩 `tcvn_5575_2024` — `bang_m_3` (Bảng M.3 - Tính chất cơ học của thép cán tấm, cán dải rộng đa năng và phôi làm định hình uốn theo GOST 27772-2021)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `172,173,174,175` | **Tệp**: `tables/csv/bang_m_3.csv` | **Loại lỗi**: `math_symbol`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_m_3.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Ký hiệu khoảng giá trị `÷` ở cột "Giới hạn bền kéo, MPa — nhỏ nhất" (Trang 173 PDF) bị chuyển sai thành dấu `+` trong dữ liệu bóc tách (ví dụ: `510÷670` thành `510+670`, `51 ÷670` thành `51 +670`, `540÷700` thành `540+700`, `530÷690` thành `530+690`, `640÷800` thành `640+800`, `685÷845` thành `685+845`).

