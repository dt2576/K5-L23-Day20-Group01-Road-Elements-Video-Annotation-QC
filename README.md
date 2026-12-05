# K5-L23 Day 20 | Nhóm 1

## Gán nhãn video và kiểm tra chất lượng các yếu tố đường bộ

**Thành viên:** Nguyễn Tấn Dũng, Quang, Trại, Hương, Hùng.

Nhóm chuẩn bị video đường phố, gán nhãn bằng CVAT, thử tiền gán nhãn, đo đồng thuận, cập nhật guideline, chốt nhãn chuẩn và kiểm tra chất lượng trước khi bàn giao. Hai clip chung là c01/c02; tám clip cá nhân là c03–c10.

## Hồ sơ nộp bài trên Google Drive

[Mở hồ sơ Day 20 của Nhóm 1 (chỉ xem)](https://drive.google.com/drive/folders/1w1zQ3FzWIbwwMi9CEzOFialHr-alftmr)

Drive chứa báo cáo IAA, kết quả so gold, phiếu QC2, memo quyết định và XML nộp bài. Video gốc không nằm trong thư mục này. Trên LMS, nộp link repo GitHub; người chấm mở hồ sơ Drive từ README này.

## Kết quả đã có

- Đã đo IAA v0 và v1 với cùng hai clip, ngưỡng IoU 0,50. F1 gộp lần lượt **35,89%** và **71,76%**. V1 chỉ mang tính mô tả vì bản Quang dùng bản Trại làm điểm xuất phát.
- Đã chốt nhãn chuẩn c01 theo Trại, c02 theo Quang; đã chạy so với team-gold. Kết quả này tách riêng khỏi IAA và QC tám clip cá nhân.
- Đã rà sơ bộ c03–c10: 160 frame, 64 lượt nhãn kiểm chi tiết. QC v1 đã chốt Rework: 75 lượt nhãn trên 60 track, 1 lỗi nặng và 4 lỗi chính (5,33%). Nhóm báo đã có bằng chứng nguồn; cần đối chiếu và đặt kèm hồ sơ.
- Guideline v1 và slide đã có trên repo; cần tập hợp bản nộp và minh chứng vào Drive.

## Checklist hoàn thiện

- [x] Sáu XML độc lập v0, sáu XML v1 có ghi xuất xứ, tám XML clip cá nhân và hai XML team-gold đã có trên Drive.
- [x] Đã đo IAA và đối chiếu với gold; có báo cáo `iaa_report.md` và memo `decision.md` để đưa vào gói nộp.
- [x] **QC2 trên bản chính:** phiếu 75 lượt và quyết định Rework đã lên Drive.
- [ ] Nếu nhóm sửa nhãn sau QC, kiểm lại bản mới trước khi cân nhắc Release.
- [ ] **Chốt nguồn và quyền riêng tư**: hoàn thiện `sources.csv` với bằng chứng giấy phép/đồng ý, xác minh clip trùng nguồn và thời lượng; che mặt, biển số, GPS ở minh chứng công khai.
- [ ] **Kiểm một lượt gói Drive**: `frames/`, `contact_sheet.jpg`, `sources.csv`, `cvat_export/` (hai vòng, XML cá nhân và `team-gold/`), guideline hai phiên bản + changelog, `edge_cases.csv` + mã form, `prelabel_report.md`, `iaa_report.md` + JSON/CSV kết quả, `qc2_sheet.csv`, `decision.md`, `present.pdf` và `code/`.
- [ ] **Nộp LMS**: nộp link repo theo yêu cầu; gửi đường dẫn Drive theo kênh LMS/quyền của lớp và kiểm người chấm mở được. Hoàn thành exit ticket/retro cá nhân nếu chưa làm.

**Trạng thái dữ liệu: Rework.** Bản cuối đã chọn chưa đạt ngưỡng QC. Bàn giao báo cáo với đúng kết luận này, không coi là Release dữ liệu.
