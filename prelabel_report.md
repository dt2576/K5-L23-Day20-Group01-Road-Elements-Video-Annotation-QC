# Day 20 – Báo cáo Đánh giá Pre-label (`prelabel_report.md`)

## 1. Model, Phạm vi lớp và Môi trường chạy thử

- **Model thử nghiệm:** `SAM2.1 Hiera Tiny` (prompt-based video segmentation & tracking)
- **GPU / Môi trường:** NVIDIA Tesla T4
- **Clip đánh giá chính:** `c01` (giao lộ ban đêm, 20 frame, `1280×720`, 5 FPS) — đối chiếu trực tiếp với bản chuẩn đã sửa [submission/cvat_export/c01_Hung.xml](submission/cvat_export/c01_Hung.xml)
- **Clip thử nghiệm bổ sung:** `c02` (đường hẹp ban ngày, 20 frame, `1280×720`) — thử 1 prompt polygon cho `drivable`
- **Ánh xạ model theo 5 lớp của Guideline v0:**

| Lớp (`guideline_v0`) | Model pre-label thử nghiệm | Khả năng tự động | Ghi chú thực tế |
|---|---|---|---|
| `traffic_light` | `SAM2.1 Hiera Tiny` (1 prompt thủ công trên `c01`, lan truyền ngược `f19 → f00`) | Không tự phát hiện, không đọc màu/loại (`color=unknown`) | Bám được 20/20 frame đối tượng được prompt nhưng box bị phồng do quầng sáng đêm (`avg IoU = 0.354`) |
| `drivable` | `SAM2.1 Hiera Tiny` (thử bổ sung 1 prompt trên `c02`; không prompt trên `c01`) | Không tự phát hiện | Phải prompt tay từng clip và không tự gán `area_type` |
| `lane` | Không áp dụng model | Không hỗ trợ | SAM2 không sinh polyline theo tâm vạch và không phân loại `position/style/color/kind` |
| `traffic_sign` | Không áp dụng model | Không hỗ trợ | SAM2 không tự phát hiện biển báo và không phân loại `group` theo QCVN |
| `crosswalk` | Không áp dụng model | Không hỗ trợ | SAM2 không tự khoanh vùng vạch sang đường trong cảnh đêm bị che khuất |

---

## 2. Kết quả chạy thử & Đánh giá trên 10 track đầu của clip `c01`

Clip `c01` có tổng cộng **9 track chuẩn** trong [c01_Hung.xml](submission/cvat_export/c01_Hung.xml) (toàn bộ 9 track đều nằm trong phạm vi 10 track đầu tiên).

### Bảng tổng hợp Giữ / Sửa / Xoá / Bỏ sót (`c01`)

| Hạng mục | Số track | Tỉ lệ trên tổng 9 track chuẩn | Tỉ lệ trên 1 track pre-label | Chi tiết |
|---|---:|---:|---:|---|
| **Giữ (Accept)** | **0** | **0.0%** | **0.0%** | Không có track nào dùng nguyên được |
| **Sửa (Edit)** | **1** | **11.1%** | **100.0%** | Track pre-label `#0` (`traffic_light`, `f00–f19`) khớp vị trí với GT `#3`, nhưng cần co gọn box do quầng sáng đêm (`avg IoU = 0.354`, `min = 0.300`, `max = 0.404`, `0/20` frame đạt `IoU ≥ 0.5`) và sửa `color: unknown → green` |
| **Xoá (Delete)** | **0** | **0.0%** | **0.0%** | Không có track dương tính giả (vì chỉ chạy 1 prompt có chủ đích) |
| **Bỏ sót (Missed)** | **8** | **88.9%** | — | Bỏ sót toàn bộ 8 track còn lại không được prompt trên cả 5 lớp |
| **ID switch (trước sửa)** | **0** | — | — | `0` lần nhảy/đứt ID trên 20 track-frame (`0 / 20` track-frame) của track `#0` |

### Chi tiết đối chiếu từng track trên `c01`

| GT Track | Lớp & Thuộc tính chuẩn | Khung hình | Trạng thái pre-label | Nhận xét |
|---|---|---|---|---|
| `#0` | `traffic_light` (`green`, `timer`) | `f00–f14` | **Bỏ sót (Missed)** | Không phát hiện đồng hồ đếm ngược trên cột phải |
| `#1` | `traffic_light` (`green`, `vehicle`) | `f00–f14` | **Bỏ sót (Missed)** | Không phát hiện cụm đèn 3 bóng chính cột phải |
| `#2` | `traffic_light` (`red`, `pedestrian`) | `f06–f15` | **Bỏ sót (Missed)** | Không phát hiện đèn đỏ phụ bên cột phải |
| `#3` | `traffic_light` (`green`, `vehicle`) | `f00–f19` | **Sửa (Edit)** | Khớp pre-label `#0` (`20/20` frame, `0` ID switch) nhưng box phồng (`avg IoU = 0.354`) và sai thuộc tính `color=unknown` |
| `#4` | `traffic_sign` (`prohibitory`) | `f00–f11` | **Bỏ sót (Missed)** | Không phát hiện biển cấm rẽ phải |
| `#5` | `traffic_sign` (`prohibitory`) | `f08–f14` | **Bỏ sót (Missed)** | Không phát hiện biển cấm đi ngược chiều phía sau cột đèn |
| `#6` | `lane` (`L1`, `solid`, `white`, `single`) | `f00–f11` | **Bỏ sót (Missed)** | Không phát hiện vạch liền trắng bên trái |
| `#7` | `crosswalk` | `f08–f19` | **Bỏ sót (Missed)** | Không phát hiện vùng vạch sang đường qua giao lộ |
| `#8` | `drivable` (`direct`) | `f00–f19` | **Bỏ sót (Missed)** | Không phát hiện mặt đường xe chạy |

---

## 3. Ba ví dụ tiêu biểu model bỏ sót

1. **`c01`, `f00–f14` (`traffic_light` cột phải có `timer` + đèn chính + đèn phụ `pedestrian` `f06–f15`):**
   Model chỉ bám 1 đèn được prompt ở xa, bỏ sót toàn bộ cụm đèn giao lộ phía cột phải và không thể tự tách box `type=timer` khỏi cụm đèn `type=vehicle` theo quy tắc Guideline v0.2.
2. **`c01`, `f00–f14` (`traffic_sign` cấm ban đêm):**
   Model bỏ sót hoàn toàn 2 biển báo `group=prohibitory` (biển cấm rẽ phải `f00–f11` và biển cấm đi ngược chiều `f08–f14`), đồng thời không phân biệt được biển báo giao thông với biển tên phố *Trần Phú* nằm cạnh đó.
3. **`c01`, `f00–f19` (Phần tử mặt đường ban đêm: `lane` `L1` `f00–f11`, `crosswalk` `f08–f19`, `drivable` `f00–f19`):**
   Model bỏ sót toàn bộ vạch liền trắng phân làn, vùng vạch kẻ sang đường và mặt đường xe chạy trong điều kiện ánh đèn ban đêm chói sáng và phương tiện phía trước che một phần mặt đường.

---

## 4. Hạn chế chính ghi nhận được

- `SAM2.1 Hiera Tiny` là model phân đoạn theo prompt, **không tự phát hiện hay phân loại** 5 lớp phần tử đường và thuộc tính theo `guideline_v0/labels.json`.
- Trong cảnh giao lộ ban đêm (`c01`), quầng sáng xanh quanh bóng đèn làm mask/box của SAM2 phồng rộng hơn vỏ đèn thực tế (`avg IoU = 0.354 < 0.5`), vẫn phải chỉnh tay cả khung lẫn thuộc tính `color`.
- Trên thử nghiệm bổ sung ở `c02` (`drivable`), SAM2 bám được vùng mặt đường nhưng không gán thuộc tính `area_type` và vẫn bỏ sót vạch vàng mờ giữa đường (`lane` `middle`).

---

## 5. Chốt phương án Pre-label cho Round 1

- **Quyết định:** **Không sử dụng pre-label `SAM2.1` tự động cho Round 1**; cả nhóm gán trực tiếp trong CVAT bằng chế độ **Track (keyframe + nội suy)** theo `guideline_v0/labels.json`.
- **Lý do (2 dòng):**
  1. Tỉ lệ bỏ sót quá cao (`8/9 = 88.9%` track) và tỉ lệ giữ nguyên bằng `0%` (`1/1` track sinh ra vẫn phải sửa cả box do quầng sáng đêm lẫn thuộc tính `color`), nên không giảm được công gán nhãn.
  2. Gán trực tiếp bằng Track + keyframe trên CVAT giúp kiểm soát chính xác hình học (`polyline` đúng hướng, tách box `timer`, ngưỡng `≥ 15px`) và đảm bảo đầy đủ thuộc tính trên cả 5 lớp ngay từ đầu.

---

## 6. Bằng chứng & Tệp liên quan

- Kết quả chạy SAM2 ban đầu: `c01_sam2_masks.zip` (20 PNG mask `frame_000.png`–`frame_019.png`, ảnh spot-check 5 frame `0, 5, 10, 15, 19`) và bản review XML lưu trong lịch sử Git (trước commit `ec04801` dọn thư mục `cvat_export/`).
- Bản gán chuẩn dùng để đối chiếu: [submission/cvat_export/c01_Hung.xml](submission/cvat_export/c01_Hung.xml) (CVAT for video 1.1, 9 track).
