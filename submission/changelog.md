# Changelog — Road Elements Video Annotation Guideline

Lịch sử thay đổi của guideline. Mỗi dòng tương ứng một lần cập nhật `docs/GUIDELINE.md`; không sửa hoặc xoá các dòng cũ.

## 1. Lịch sử phiên bản

| Version | Ngày | Thay đổi | Người thực hiện | Trạng thái |
|---|---|---|---|---|
| v0.0 | 4/12/2026 | Bản khởi tạo: scope, label schema (lane, drivable, traffic_light, traffic_sign, crosswalk), annotation rules, temporal rules T01–T05, ignore regions, open edge cases, change control. | Guideline Owner | Draft – chờ Round 1 |
| v0.1 | 4/12/2026 | Cập nhật Label Schema của 5 class bao gồm: `lane` (position, style, color, kind), `drivable` (area_type), `traffic_light` (color, type), `traffic_sign` (group), `crosswalk` (không có attribute). | Guideline Owner | Draft – chờ Round 1 |
| v0.2 | 4/12/2026 | Bổ sung giá trị `timer` cho thuộc tính `traffic_light.type` trong guideline và `submission/cvat_labels/guideline_v0/labels.json`; bổ sung quy tắc tách box cho timer, hướng mũi tên trên nhãn `lane`, chỉ gán biển báo giao thông, ngưỡng bỏ qua vật thể nhỏ dưới 15 px, và cập nhật edge case cho ảnh mờ/đèn chói. | Guideline Owner | Draft – chờ Round 1 |
| v0.3 | 4/12/2026 | Làm rõ phạm vi của `lane`: chỉ gán vạch phân cách các tuyến/làn xe; không gán vạch sát lề hoặc vỉa hè vì đó là `road_curb`. Giữ nguyên quy tắc vẽ theo tâm vạch và hướng mũi tên theo hướng xe di chuyển. | Guideline Owner | Draft – chờ Round 1 |
| v0.4 | 4/12/2026 | Bổ sung cách xử lý lane ở đường hẹp, đường một chiều hoặc trường hợp chỉ có một vùng `drivable`: gán thuộc tính `middle`; các trường hợp chưa rõ dùng `other`, ghi edge-case log và báo Guideline Owner. Bổ sung trường hợp này vào danh sách Open Edge Cases. | Guideline Owner | Draft – chờ Round 1 |
| v0.5 | 5/12/2026 | Làm rõ và mở rộng Annotation Rules dựa trên edge cases từ Round 1: **(Lane)** nhấn mạnh vẽ theo tâm vạch "thực tế quan sát được"; **(Drivable)** bổ sung quy tắc gán vùng direct theo phần xe có thể đi hợp lệ từ vị trí camera, không tách chỉ vì có vạch nếu hai phần cùng loại; **(Traffic light)** bổ sung quy tắc tách box: chỉ tách khi thấy hai cụm vật lý riêng, khoanh theo vỏ xác định, không tính quầng sáng; **(Crosswalk)** bổ sung xử lý vạch bị che bởi phương tiện bằng nội suy với cờ occluded, không tách thành nhiều vật thể. | borisbrjch | Draft – chờ Review |

## 2. Nhật ký đề xuất (CR)

Mỗi dòng trỏ tới một đề xuất (CR) đã được Coach hoặc người được chỉ định duyệt. Ghi CR chờ duyệt hoặc bị từ chối vào nhật ký đề xuất và tiếp tục dùng quy tắc hiện hành.

Nếu chưa áp dụng CR nào, thay bảng mẫu bên dưới bằng một dòng `Chưa áp dụng thay đổi`.

| Rule ID | Thay đổi (thêm / sửa / bỏ) | CR | Lý do (có số liệu) |
|---|---|---|---|
| R-LIGHT-01 | sửa | CR-3-02 | ví dụ: kappa color 0,55 trên overlap clip, 2 cách đọc "đổi màu" |
