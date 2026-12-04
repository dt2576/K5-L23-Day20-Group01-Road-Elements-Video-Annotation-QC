# Lab Day 20 — Xưởng nhãn video Road/SVM

Nguồn: `Lab_Day_20.md`. Các mục đánh số giữ theo đề gốc.

# CHECKPOINTS — Tiến độ và điều kiện kiểm tra

Chi tiết thực hiện: [GUIDE.md](GUIDE.md). Mẫu và rubric: [SUBMISSION.md](SUBMISSION.md). Checklist dưới đây là bản tổ chức lại yêu cầu, không phải trạng thái đã hoàn thành.

## 5Lịch buổi học

| Giờ         | Nội dung                                                                                                                                  | Phút | Hình thức    |
|-------------|-------------------------------------------------------------------------------------------------------------------------------------------|------|--------------|
| 09:30–09:40 | Kickoff: chia vai, quy tắc buổi, yêu cầu dữ liệu, an toàn và quyền riêng tư; coach xem nhanh video mỗi người mang theo                    | 10   | Có hướng dẫn |
| 09:40–10:05 | Task 0 · Thu thập và chuẩn hoá dữ liệu: lọc 10 video, cắt 10 clip × 20 frame, điền `sources.csv`, tạo task CVAT. **Coach kiểm lúc 10:05** | 25   | Nhóm         |
| 10:05–10:20 | Task 1 · Viết guideline v0, gán thử 3 frame                                                                                               | 15   | Nhóm         |
| 10:20–10:35 | Task 2 · Chọn model pre-label, chạy thử trên 1 clip, đếm giữ / sửa / xoá                                                                  | 15   | Nhóm         |
| 10:35–11:05 | Task 3 · Round 1: mỗi người tự sửa nhãn (2 overlap clip + clip riêng)                                                                     | 30   | Cá nhân      |
| 11:05–11:20 | Task 4 · Đo đồng thuận v0                                                                                                                 | 15   | Nhóm         |
| 11:20–11:30 | Nghỉ                                                                                                                                      | 10   | Nghỉ         |
| 11:30–11:50 | Task 5 · Xử lý bất đồng, ghi ca khó, gửi form đề xuất sửa guideline; coach duyệt                                                          | 20   | Nhóm + coach |
| 11:50–12:10 | Task 6 · Round 2, kiểm tra mẫu (Phiếu QC 2), quyết định Release / Hold / Rework                                                           | 20   | Nhóm         |
| 12:10–12:20 | Task 7 · Điền khuôn present 5 slide                                                                                                       | 10   | Nhóm         |
| 12:20–12:50 | Present: nhóm xung phong, mỗi suất 5′ (4′ trình bày + 1′ hỏi đáp)                                                                         | 30   | Present      |
| 12:50–13:00 | Nộp bài, exit ticket, retro                                                                                                               | 10   | Cá nhân      |
| Tổng        |                                                                                                                                           | 210  |              |

**Nếu bị trễ giờ**

- **Task 0:** lúc 10:05, nhóm có từ 8 clip hợp lệ trở lên thì làm tiếp với số clip đó (vẫn giữ đủ 2 overlap clip) và ghi vào memo. Nhóm có dưới 8 clip sẽ nhận gói dữ liệu dự phòng của coach và chỉ được tối đa 3/10 điểm thu thập. Sau 10:05 không thu thập thêm.
- **Task 3:** nếu trễ quá 5′, bớt số clip riêng. Không bớt Task 4, Task 5 và không bao giờ bớt overlap clip.

## Checklist theo giai đoạn

- [ ] Kickoff: chia vai, thống nhất quy tắc.
- [ ] Task 0: kiểm nguồn, giấy phép, 10 clip × 20 frame, đủ 4 loại cảnh, 2 overlap clip; sources.csv, contact sheet, CVAT; coach kiểm 10:05. Áp dụng ngoại lệ trễ giờ theo lịch gốc.
- [ ] Task 1: guideline v0 một trang, 4–5 lớp, thuộc tính, 5 quy tắc video, vùng không gán, gán thử 3 frame, ít nhất 3 dòng edge-case log.
- [ ] Task 2: pre-label trên 1 clip, báo cáo giữ/sửa/xoá/bỏ sót, ID switch trước sửa, 3 chỗ bỏ sót.
- [ ] Task 3: gán độc lập 2 overlap clip trước clip riêng, xuất CVAT for video 1.1, danh sách track sửa.
- [ ] Task 4: đo F1, độ lệch vạch, kappa, ID switch, flicker v0; chọn 3 chỗ đồng thuận thấp nhất.
- [ ] Task 5: phân loại A–D, ít nhất 5 edge case, ít nhất 3 form, ít nhất 1 form được duyệt theo rubric; guideline v1 và changelog.
- [ ] Task 6: đổi vai, sửa track bị ảnh hưởng, team-gold, đo lại v1 trên cùng overlap clip, QC ít nhất 60 nhãn, kiểm QCD toàn bộ dữ liệu, memo quyết định.
- [ ] Task 7: 5 slide, số liệu cụ thể, ảnh đã làm mờ.
- [ ] Cuối buổi: nộp đủ gói, exit ticket và retro.

## 10Cuối buổi: exit ticket và retro

Lúc 12:50, mỗi người làm **exit ticket 3 câu** qua form của lớp (chấm tự động, 7 điểm). Nội dung nằm trong phần đã làm ở buổi này: tính F1 từ số nhãn khớp, đếm flicker trên một chuỗi frame, chọn nguồn video hợp lệ.

### Retro (3 câu, 3 điểm)

1.  Chỉ số nào làm nhóm bất ngờ nhất, vì sao?
2.  Quy tắc nào trong guideline thay đổi nhiều nhất từ v0 sang v1?
3.  Nếu thu thập lại dữ liệu, nhóm sẽ thay đổi gì (nguồn, loại cảnh, cách chọn overlap clip)?

