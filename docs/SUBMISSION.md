# Lab Day 20 — Xưởng nhãn video Road/SVM

Nguồn: `Lab_Day_20.md`. Các mục đánh số giữ theo đề gốc.

# SUBMISSION — Sản phẩm nộp, mẫu và rubric

Quy trình: [GUIDE.md](GUIDE.md). Tiến độ: [CHECKPOINTS.md](CHECKPOINTS.md).

## 7Sản phẩm nộp & mẫu

### Gói nộp của nhóm (trong thư mục Drive của nhóm)

1.  `sources.csv`, `contact_sheet.jpg` và thư mục `frames/` (10 clip × 20 frame). Không gửi video gốc qua email.
2.  `guideline_v0.pdf`, `guideline_v1.pdf` và `changelog.md` (nhật ký thay đổi).
3.  `cvat_export/`: file CVAT for video 1.1 của từng clip; với overlap clip, mỗi người một file và thêm một file team-gold.
4.  `iaa_report.md`: đồng thuận v0 và v1 (các chỉ số ở Task 4).
5.  `prelabel_report.md`: model, số giữ / sửa / xoá / bỏ sót, 3 chỗ model bỏ sót.
6.  `edge_cases.csv` (ít nhất 5 ca) và mã các form đã gửi (ít nhất 3).
7.  `qc2_sheet.csv` và `decision.md` (memo quyết định).
8.  `present.pdf` (khuôn 5 slide).

### Các cột của `sources.csv`

| Cột                         | Nội dung                                                                                      |
|-----------------------------|-----------------------------------------------------------------------------------------------|
| `clip_id`, `video_file`     | `c01`…`c10`; tên file video trong `raw/`                                                      |
| `source_type`               | `tu_quay` / `dashcam_nguoi_than` / `creative_commons`                                         |
| `url_or_owner`              | URL video, hoặc tên viết tắt người quay / chủ xe                                              |
| `licence_or_consent`        | Ví dụ `CC BY 4.0`, `nhóm tự quay`, `chủ xe đồng ý dùng nội bộ`                                |
| `recorded_date`, `location` | Ngày quay (nếu biết); quận/huyện, tỉnh/thành                                                  |
| `start_time`                | Thời điểm bắt đầu đoạn 4 s trong video gốc (`hh:mm:ss`)                                       |
| `scene`, `conditions`       | Giao lộ có đèn / vạch rõ / hẻm–vạch mờ / nhiều biển; ngày / đêm / mưa                         |
| `overlap`                   | Ghi `yes` cho 2 overlap clip                                                                  |
| `note`                      | Chữ in trên hình, chói nắng, kính bẩn, vùng không gán; lỗi dữ liệu (loại D) tìm thấy ở Task 5 |

### Form đề xuất sửa guideline (Google Form của lớp)

| Cột                    | Nội dung                                                                               |
|------------------------|----------------------------------------------------------------------------------------|
| `cr_id`                | Mã tự sinh (CR-nhóm-số)                                                                |
| `team`, `proposer`     | Nhóm, người đề xuất                                                                    |
| `evidence`             | Clip + số frame (ví dụ `c03 f08–f15`), ảnh chụp nếu cần (đã làm mờ biển số, mặt người) |
| `current_rule`         | Quy tắc đang dùng                                                                      |
| `problem`              | Vì sao quy tắc chưa đủ: hai cách hiểu khác nhau là gì                                  |
| `proposed_rule`        | Quy tắc đề xuất, viết cụ thể, kiểm tra được                                            |
| `impact`               | Nhãn đã gán bị ảnh hưởng: lớp nào, ước lượng bao nhiêu track                           |
| `status`, `coach_note` | Coach điền: Approve / Reject / Need info, kèm lý do                                    |

### Edge Case Registry chung

Tab chung của cả lớp, chỉ coach thêm dòng, mọi nhóm đọc. Mỗi dòng gồm: mã ca, mã form gốc, mô tả, quyết định cuối cùng, ví dụ (nhóm + clip + frame), loại cảnh, người duyệt, ngày.

### Phiếu QC 2 mở rộng cho video và dữ liệu

Giữ nguyên các mã QC1-01…QC1-12 (Day 11) và QC2-13…QC2-20 (Day 20). Thêm 4 mã cho video và 3 mã cho dữ liệu tự thu thập:

| Mã     | Nhóm           | Kiểm tra                                                                                                                                            | Mức   |
|--------|----------------|-----------------------------------------------------------------------------------------------------------------------------------------------------|-------|
| QCV-21 | ID             | Một vật giữ một ID suốt clip; không gộp hai vật vào một ID                                                                                          | chính |
| QCV-22 | Thuộc tính     | Không flicker: thuộc tính chỉ đổi khi ngoài thực tế đổi                                                                                             | chính |
| QCV-23 | Hình vẽ        | Đường vạch, vùng không giật giữa hai frame liền nhau (nhảy quá 10 px mà không do xe di chuyển)                                                      | nhẹ   |
| QCV-24 | Vòng đời track | Track bắt đầu và kết thúc đúng lúc vật vào và ra khỏi hình; bị che thì đánh dấu `occluded`                                                          | chính |
| QCD-25 | Nguồn          | Mỗi clip có dòng `sources.csv` với nguồn hợp lệ và giấy phép hoặc đồng ý. Thiếu thông tin → Hold đến khi bổ sung; nguồn không được phép → loại clip | nặng  |
| QCD-26 | Quyền riêng tư | Ảnh đưa ra ngoài thư mục nhóm (slide, form, bảng chung) đã làm mờ biển số, mặt người; không lộ toạ độ GPS                                           | chính |
| QCD-27 | Quy cách       | Đúng 20 frame mỗi clip, rộng 1280 px, đặt tên đúng mẫu, đúng thứ tự, không có frame trùng                                                           | nhẹ   |

**Quy tắc quyết định** (xét theo thứ tự):

1.  Mẫu kiểm dưới 60 nhãn → kiểm thêm cho đủ.
2.  Có từ 1 lỗi nặng trở lên → **Rework** (riêng QCD-25 do thiếu thông tin nguồn → **Hold**).
3.  Lỗi chính vượt 5% số nhãn đã kiểm → **Rework**.
4.  Còn ca chưa rõ đang chờ coach duyệt → **Hold**.
5.  Còn lại → **Release**.

### Memo quyết định (mẫu 5 dòng)

    Nhóm: …   Guideline: v1   Ngày: …   Dữ liệu: … clip / … frame (… tự quay, … Creative Commons)
    Mẫu kiểm: … nhãn (≥ 60) · lỗi nặng: … · lỗi chính: …% · lỗi nhẹ: … · lỗi dữ liệu (QCD): …
    Đồng thuận (2 overlap clip): F1 … → …, kappa … → …, ID switch … → …
    Quyết định: Release / Hold / Rework — lý do: …
    Rủi ro còn lại: …

## 8Cách chấm điểm

| Tiêu chí                 | Cần có                                                                                                                                                     | Điểm |
|--------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------|------|
| Thu thập dữ liệu         | 10 clip × 20 frame đúng quy cách; đủ 4 loại cảnh; `sources.csv` đủ nguồn và giấy phép hoặc đồng ý; tuân thủ an toàn và quyền riêng tư                      | 10   |
| Guideline v0 → v1        | v0 một trang, có lý do chọn lớp và vùng không gán; v1 có nhật ký thay đổi, mỗi dòng ghi mã form                                                            | 10   |
| Đo đồng thuận            | Đủ các chỉ số (F1, kappa, ID switch, flicker), số liệu đúng, giải thích được; có cả v0 và v1                                                               | 12   |
| Edge case và form        | Ít nhất 5 ca có bằng chứng; ít nhất 3 form đúng mẫu, trong đó ít nhất 1 form được duyệt                                                                    | 13   |
| Kiểm tra và quyết định   | Mẫu ≥ 60 nhãn, ghi đúng mã lỗi (kể cả mã QCD), quyết định khớp quy tắc và số liệu, memo đủ 5 dòng                                                          | 13   |
| Chất lượng nhãn          | F1 so với team-gold (13 điểm): từ 0,50 trở xuống được 0 điểm, từ 0,85 trở lên được 13 điểm, ở giữa tính theo tỉ lệ. Lỗi chính trong mẫu kiểm ≤ 5% (9 điểm) | 22   |
| Slide present            | Đủ 5 slide, có số liệu cụ thể, ảnh đã làm mờ                                                                                                               | 10   |
| Exit ticket + retro      | 3 câu exit ticket (7) + 3 câu retro (3)                                                                                                                    | 10   |
| Tổng (chưa kể điểm cộng) |                                                                                                                                                            | 100  |

**Điểm cộng present (tối đa +10)**Nhóm xung phong +4 (nhóm được bốc thăm +1). Trình bày tốt +4: số liệu cụ thể, quy trình rõ, bài học đáng nhớ, phân vai rõ. Đặt câu hỏi hay hoặc trả lời hay cho nhóm khác +2.

**Trừ điểm**

- −5 cho mỗi kết luận không có số liệu đi kèm (tối đa −10).
- −5 nếu nhóm sửa quy tắc mà không gửi form.
- Dùng gói dữ liệu dự phòng của coach: tiêu chí "Thu thập dữ liệu" tối đa 3/10.
- Có clip quay khi người quay đang lái xe: loại clip đó và tiêu chí "Thu thập dữ liệu" được 0/10.

Điểm chất lượng nhãn tính chung cho cả nhóm. Coach có thể cộng hoặc trừ điểm cá nhân nếu thấy một thành viên không tham gia (có ghi lý do).

