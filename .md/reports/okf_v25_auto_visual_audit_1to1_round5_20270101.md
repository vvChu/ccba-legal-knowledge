# Báo Cáo Kiểm Toán Thị Giác & Ngữ Nghĩa 1-1 Tự Động (OKF v2.5 — 10 Bundle Mẫu Phân Tầng)

- **Thời điểm xuất**: `2027-01-02T00:33:30.802870+00:00`
- **Chế độ an toàn**: `Read-Only` tuyệt đối trên `legal_docs/` (`0` tệp nguồn bị sửa tự động).
- **Tầng 1 (Deterministic 1:1 Page-Slice Scan)**: Đã quét **`4522` / `4523` mục (`100%`)** `[đo thực tế]`, phát hiện `0` tín hiệu chuyển lên Tầng 2.
- **Cổng Hiệu Chuẩn Độc Lập (`Outside Check` — 25 Thẻ Mù)**: **`PASSED`** — Recall lỗi cấy = **`100.0%`** (`20/20`, ngưỡng `>= 90%`), Specificity mẫu sạch = **`80.0%`** (`4/5`, ngưỡng `>= 80%`) `[đo thực tế]`.
- **Tầng 2 (Multimodal Side-by-Side Visual Judge `@175 DPI`)**: Đã đối chiếu trực quan **`105` cặp thẻ PDF ↔ OKF HTML**, kết quả: **`104` mục Đạt (`✅`)** | **`1` mục Gắn cờ (`🚩`)** `[đo thực tế]`.

## 1. Thống Kê Theo Từng Bundle Mẫu Phân Tầng

| Bundle Mẫu | Tầng 1 Quét (`100%`) | Tín Hiệu Tầng 1 | Tầng 2 Chấm Thị Giác | Đạt (`✅`) | Gắn Cờ (`🚩`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `14_vbhn_bgddt` | `148` | `0` | `5` | `5` | **`0`** |
| `luat_57_2024_qh15` | `95` | `0` | `6` | `6` | **`0`** |
| `nghi_dinh_217_2026_nd_cp` | `524` | `0` | `3` | `3` | **`0`** |
| `qcvn_06_2022_bxd` | `798` | `0` | `15` | `15` | **`0`** |
| `qcvn_07_2023_bxd` | `1032` | `0` | `9` | `9` | **`0`** |
| `qcvn_12_2014_bxd` | `427` | `0` | `15` | `15` | **`0`** |
| `tcvn_2737_2023` | `329` | `0` | `15` | `15` | **`0`** |
| `tcvn_5575_2024` | `939` | `0` | `15` | `14` | **`1`** |
| `thong_tu_03_2024_tt_bkhdt` | `69` | `0` | `10` | `10` | **`0`** |
| `thong_tu_36_2026_tt_bxd` | `161` | `0` | `12` | `12` | **`0`** |

## 2. Danh Sách Chi Tiết Các Mục Bị Gắn Cờ `🚩` Cần Chuyên Gia Duyệt Nghiệm Thu

### 1. 🚩 `tcvn_5575_2024` — `bang_f_1` (Bảng F.1 - Hệ số Ψ cho dầm tiết diện chữ I có hai trục đối xứng)
- **Ngăn kéo**: `tables` | **Trang PDF gốc**: `122,123` | **Tệp**: `tables/csv/bang_f_1.csv` | **Loại lỗi**: `table_grid`
- **Thẻ ảnh bằng chứng 1-1**: `.md/reports/visual_audit_v25/evidence_cards/tcvn_5575_2024__table_bang_f_1.png`
- **Nhận xét đối chứng**: [AI-1:1 conf=0.90] Sai số liệu ở cột C1, C2 trong Bảng F.1 đối chiếu với [PDF CHUẨN] Trang 122: (1) Hàng 3 (hai tải trọng tập trung P tại L/3): cột phải ghi C1 = 1,50 và C2 = 0,0 trong khi [PDF CHUẨN] ghi C1 = 1,10 và C2 = 0,50; (2) Hàng 6 (tải trọng phân bố đều có M_sup = M_sp): cột phải ghi C1 = 1,43 trong khi [PDF CHUẨN] gộp ô với hàng 5 (C1 = 1,13, C2 = 0,46) và không có giá trị 1,43.

