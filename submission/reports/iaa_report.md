# Báo cáo đồng thuận gán nhãn (IAA) | Lab Day 20 | Nhóm 1

## 1. Phạm vi và cách đo

Hai clip chung là c01 và c02, mỗi clip 20 frame (0–19). So ba cặp từ ba người gán: Trại, Quang và Hùng. Giữ nguyên bộ XML v0 để đối chiếu. Hai vòng dùng cùng clip, cùng cách ghép 1–1 theo frame/lớp chung và ngưỡng IoU ≥ 0,50; quy đổi vạch dạng đường thành nét 11 px khi tính IoU. F1 micro tính bằng 2 × số khớp / (2 × số khớp + số chỉ có ở A + số chỉ có ở B), không lấy trung bình các F1 theo cặp. Riêng số đo độ lệch vạch dùng khoảng cách gần nhất trung bình hai chiều, đối chiếu các vạch cùng vị trí.

## 2. Kết quả v0 và v1

| Clip | Cặp | F1 v0 | F1 v1 |
|---|---|---:|---:|
| c01 | Trại / Quang | 35,35% | 100,00% |
| c01 | Trại / Hùng | 40,97% | 65,41% |
| c01 | Quang / Hùng | 31,48% | 65,41% |
| c02 | Trại / Quang | 34,69% | 100,00% |
| c02 | Trại / Hùng | 58,97% | 20,51% |
| c02 | Quang / Hùng | 16,00% | 20,51% |
| **Gộp** | **Cả sáu cặp–clip** | **35,89%** | **71,76%** |

V0: 248 khớp, 566 chỉ có ở A, 320 chỉ có ở B. V1: 437 khớp, 202 chỉ có ở A, 142 chỉ có ở B.

**Giới hạn khi diễn giải v1:** Quang dùng XML v1 của Trại làm điểm xuất phát, theo `quang_round2_handoff.md`. Hai cặp Trại–Quang có 213 lượt khớp và không có lượt không ghép. Vì vậy 71,76% chỉ mô tả mức khớp của bộ file đã nộp, không chứng minh guideline làm đồng thuận độc lập tăng từ 35,89%. Nếu Trại và Hùng xác nhận đã sửa từ bản riêng của mình, so riêng hai người cho thấy c01 tăng 24,44 điểm phần trăm còn c02 giảm 38,46 điểm phần trăm. Kết quả gộp riêng cặp này là 44,10% → 56,57%, không thay thế kết quả theo clip. Muốn báo cáo ba người độc lập, cần Quang sửa từ v0 của chính mình và đo lại.

| Chỉ số bổ sung | v0 | v1 |
|---|---:|---:|
| Độ lệch vạch trung bình c01 (37 so sánh mỗi vòng) | 4,42 px | 2,99 px |
| Độ lệch vạch trung bình c02 (54 so sánh mỗi vòng) | 13,25 px | 8,51 px |
| Độ lệch vạch c02, chỉ Trại / Hùng (18 so sánh mỗi vòng) | 16,23 px | 12,76 px |
| Cờ nghi đổi ánh xạ ID trên cặp frame kề đủ điều kiện | 0/414 | 0/768 |
| Cờ thuộc tính A–B–A trong đầu ra | 0 | 0 |

Độ lệch vạch c02 vẫn trên mốc 5 px. Các số gộp ở v1 chịu ảnh hưởng của bản dùng chung. Kappa màu đèn c01 của cặp Trại–Hùng là 1,00 trên 38 nhãn khớp ở v0 và 63 ở v1. Kappa không tính được khi không có mẫu phù hợp hoặc thuộc tính không biến thiên; giữ `null`, không thay bằng 0 hoặc 1. Các cờ tự động không thay việc xem clip để xác nhận lỗi ID hay nhấp nháy thực tế.

Với c02 ở v1, Trại–Hùng có F1 vùng xe chạy **15,00%** (3/20 frame có cặp khớp) và F1 vạch đường **26,32%** (5 cặp khớp). Ưu tiên xem vùng chạy ở frame 3 và vạch giữa ở frame 15; độ lệch vạch tại frame 15 là 38,53 px. Điểm thấp không tự xác định ai gán đúng.

## 3. Đối chiếu với nhãn chuẩn của nhóm

Nhóm chọn bản của **Trại** cho c01 và của **Quang** cho c02. Hai XML chuẩn được lưu riêng, không ghi đè XML dùng để đo IAA.

| Clip | File chuẩn | Trại | Quang | Hùng |
|---|---|---:|---:|---:|
| c01 | `team-gold/c01.xml` | 100,00% | 100,00% | 65,41% |
| c02 | `team-gold/c02.xml` | 100,00% | 100,00% | 20,51% |

Đây là F1 của từng bản v1 so với nhãn chuẩn nhóm đã chọn, không phải đo IAA lần nữa hoặc kiểm định độc lập chất lượng nhãn chuẩn. Kết quả máy đo không xác nhận chất lượng của 8 clip riêng.

**Minh chứng tái lập:** `inter_annotator_agreement_v0.json`, `inter_annotator_agreement_v1.json`, hai CSV theo lớp, `c01_vs_gold.json`, `c02_vs_gold.json` và `quang_round2_handoff.md`. Đầu vào XML và ảnh chỉ lưu trong gói có quyền truy cập phù hợp.
