# ROAD ELEMENTS – VIDEO ANNOTATION GUIDELINE

**Version:** v0.0
**Dataset:** Vietnam Traffic Video
**Tool:** CVAT
**Owner:** borisbrjch

### 1. Scope

Gán nhãn các phần tử đường bộ trên chuỗi frame liên tục. Mỗi clip gồm 20 frame, lấy mẫu ở 5 FPS.

Không gán phương tiện giao thông, người đi bộ hoặc người đi xe đạp.

### 2. Label Schema

Schema dưới đây giữ nguyên 5 class của guideline và đồng bộ với file `submission/cvat_labels/guideline_v0/labels.json`.

| Class | Geometry | Vẽ gì trên ảnh | Thuộc tính | Giá trị cho phép |
|---|---|---|---|---|
| `lane` | Polyline | Một vạch kẻ làn: nối các điểm nằm trên tâm vệt sơn, từ gần xe ra xa | `position` | `L1`, `R1`, `L2`, `R2`, `other` |
| | | | `style` | `solid`, `dashed` |
| | | | `color` | `white`, `yellow`, `other` |
| | | | `kind` | `single`, `double` |
| `drivable` | Polygon | Phần mặt đường xe đi được nếu đường trống | `area_type` | `direct`, `alternative` |
| `traffic_light` | Rectangle | Cả vỏ cụm đèn, hộp sát mép | `color` | `red`, `yellow`, `green`, `off`, `unknown` |
| | | | `type` | `vehicle`, `pedestrian`, `beacon`, `timer` |
| `traffic_sign` | Rectangle | Cả tấm biển, hộp sát mép | `group` | `prohibitory`, `mandatory`, `warning`, `information`, `supplementary`, `other` |
| `crosswalk` | Polygon | Cả vùng vạch kẻ sang đường, một polygon bao các vạch | Không có | — |

Cờ `occluded` được xử lý theo khả năng dựng sẵn của CVAT khi cần, nhưng không khai báo là attribute trong file JSON.

### 3. Annotation Rules

- **Lane:** Vạch kẻ làn là vạch phân cách các tuyến đường (vd: xe máy / ô tô / ngược chiều), **không phải** vạch kẻ sát làn vỉa hè (road_curb).  Vẽ đường theo tâm vạch thực tế, không tự tạo vạch khi mặt đường không có vạch. Nếu đường hẹp / một chiều / chỉ có một vùng đường đi (drivable) và một đường lane duy nhất thì gắn thuộc tính 'middle', các tình huống khác annotator có thể gắn thuộc tính 'other', ghi lại log và raise cho guideline owner. **Chú ý**: **Mũi tên** trên nhãn lane chỉ về đúng hướng xe đang di chuyển.
- **Drivable:** Xác định vùng đường xe có thể chạy được; không mở rộng tùy ý sang vỉa hè hoặc khu vực ngoài đường.
- **Traffic light:** Bounding box ôm sát hộp đèn. Gán màu theo trạng thái quan sát được. **Chú ý** nếu đèn giao thông có timer thì gắn box riêng so với đèn báo chính.
- **Traffic sign:** Bounding box ôm sát phần mặt biển báo. Phân loại theo nhóm biển quy định. Chỉ gắn biển báo giao thông, **Không** gắn biển tên phố.
- **Crosswalk:** Gán vùng vạch qua đường có thể xác định được, không tự suy diễn hình dạng khi thiếu bằng chứng.
- **Vật thể nhỏ:** Không gắn những vật thể nhỏ (chiều cao < 15px).


### 4. Temporal Consistency Rules

- **T01 – ID persistence:** Cùng một đối tượng phải giữ nguyên track ID trong suốt clip.
- **T02 – Occlusion:** Khi đối tượng bị che một phần, đánh dấu occluded. Khi xuất hiện trở lại, giữ ID cũ nếu xác định chắc chắn là cùng đối tượng.
- **T03 – Track termination:** Kết thúc track khi đối tượng rời khỏi khung hình hoặc không còn xác định được theo quy tắc nối track.
- **T04 – New track:** Tạo track mới khi xuất hiện đối tượng mới hoặc không thể xác nhận đối tượng xuất hiện lại là đối tượng cũ. Ghi ca không chắc chắn vào edge-case log.
- **T05 – Attribute consistency:** Chỉ thay đổi thuộc tính tại frame có bằng chứng về sự thay đổi thực tế. Không để xảy ra flicker do lỗi quan sát.

Sử dụng keyframe và interpolation của CVAT, kiểm tra và sửa những frame nội suy sai.

### 5. Ignore Regions

Không gán nhãn tại:

- Timestamp, tốc độ, GPS và chữ in trên video.
- Nắp capo.
- Vết bẩn trên kính.
- Các vùng không thể xác định phần tử đường một cách đáng tin cậy.

### 6. Open Edge Cases

- Vạch đường mờ hoặc bị che khuất hoàn toàn.
- Ảnh mờ, đèn giao thông bị chói sáng, không xác định hộp đèn.
- Biển báo quá nhỏ hoặc bị che khuất.
- Ranh giới drivable trong hẻm không có vạch.
- Crosswalk chỉ xuất hiện một phần trong khung hình.
- Đường hẹp, một chiều, chỉ có một làn đường duy nhất ở giữa đường đi.

Các trường hợp chưa thống nhất phải được ghi vào edge-case log và xử lý sau Round 1.

### 7. Change Control

Không tự ý thay đổi guideline trong quá trình gán nhãn độc lập. Mọi đề xuất sửa đổi phải có bằng chứng, được coach duyệt và ghi vào changelog trước khi cập nhật guideline v1.

### 8. Changelog

Mỗi lần cập nhật guideline phải thêm một dòng mới vào bảng dưới đây. Không sửa hoặc xóa các dòng cũ.

| Version | Ngày | Thay đổi | Người thực hiện | Trạng thái |
|---|---|---|---|---|
| v0.0 | 4/12/2026 | Bản khởi tạo: scope, label schema (lane, drivable, traffic_light, traffic_sign, crosswalk), annotation rules, temporal rules T01–T05, ignore regions, open edge cases, change control. | Guideline Owner | Draft – chờ Round 1 |
| v0.1 | 4/12/2026 | Cập nhật Label Schema của 5 class bao gồm: `lane` (position, style, color, kind), `drivable` (area_type), `traffic_light` (color, type), `traffic_sign` (group), `crosswalk` (không có attribute). | Guideline Owner | Draft – chờ Round 1 |
| v0.2 | 4/12/2026 | Bổ sung giá trị `timer` cho thuộc tính `traffic_light.type` trong guideline và `submission/cvat_labels/guideline_v0/labels.json`; bổ sung quy tắc tách box cho timer, hướng mũi tên trên nhãn `lane`, chỉ gán biển báo giao thông, ngưỡng bỏ qua vật thể nhỏ dưới 15 px, và cập nhật edge case cho ảnh mờ/đèn chói. | Guideline Owner | Draft – chờ Round 1 |
| v0.3 | 4/12/2026 | Làm rõ phạm vi của `lane`: chỉ gán vạch phân cách các tuyến/làn xe; không gán vạch sát lề hoặc vỉa hè vì đó là `road_curb`. Giữ nguyên quy tắc vẽ theo tâm vạch và hướng mũi tên theo hướng xe di chuyển. | Guideline Owner | Draft – chờ Round 1 |
| v0.4 | 4/12/2026 | Bổ sung cách xử lý lane ở đường hẹp, đường một chiều hoặc trường hợp chỉ có một vùng `drivable`: gán thuộc tính `middle`; các trường hợp chưa rõ dùng `other`, ghi edge-case log và báo Guideline Owner. Bổ sung trường hợp này vào danh sách Open Edge Cases. | Guideline Owner | Draft – chờ Round 1 |