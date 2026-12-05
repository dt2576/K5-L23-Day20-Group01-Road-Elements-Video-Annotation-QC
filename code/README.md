# Code mục 11: Lab Day 20, Nhóm 1

Chạy các lệnh dưới đây từ thư mục bài làm (nơi có `code/`, `sources.csv`, `frames/` và `cvat_export/`). Các lệnh chỉ ghi kết quả vào `results/` hoặc thư mục đầu ra chỉ định; không sửa XML gốc.

## Bắt đầu

```powershell
python -m pip install -r code/requirements.txt
python code/smoke_test.py
```

Cần Python 3.10+; `cut` cần `ffmpeg` và `ffprobe` trên PATH. Có thể dùng `py` thay cho `python` trên Windows nếu máy dùng Python Launcher.

## Task 0: Ảnh và quy cách

Nếu nhóm đã có 200 ảnh, chỉ chạy kiểm và contact sheet; **không cần cắt lại**.

```powershell
python code/day20.py check --sources sources.csv --frames frames --out results/data_check.json
python code/day20.py contact --frames frames --out results/contact_sheet.jpg
```

Nếu cần cắt clip có nguồn hợp lệ và chưa khóa dữ liệu:

```powershell
python code/day20.py cut --sources sources.csv --raw raw --frames frames_new --mode original --only c01
```

- `original`: lấy `start_time` từ video gốc cục bộ. `already-cut`: file cục bộ là đoạn đã cắt, đọc từ đầu.
- Đổi `--only c01` thành mã đã xác minh. Script không tải video mạng, không ghi đè thư mục ảnh. Không dùng để tự thay clip sau mốc khóa dữ liệu.
- `check` kiểm đủ ảnh, số thứ tự, rộng 1280 px, tệp trùng byte, thông tin nguồn, giấy phép chuẩn và URL gốc trùng. Có thể thêm `--prefix nhom1` nếu nhóm dùng tên `nhom1_c01_001.jpg`. Không thêm nếu nhóm vẫn giữ tên ảnh gốc khác mẫu.
- JPG riêng lẻ không chứng minh FPS, đoạn liên tục 4 giây hoặc có quyền hợp lệ. Hãy đối chiếu video và hồ sơ nguồn. Contact sheet chưa che biển số/mặt người/GPS chỉ dùng nội bộ.

## Task 2: Đánh giá pre-label

Chọn XML mô hình và XML người gán đã rà **cùng clip, cùng bộ ảnh, cùng lớp**:

```powershell
python code/day20.py prelabel --before cvat_export/c02_sam2_prelabel_review.xml --after "cvat_export/c02_Hung(1).xml" --label drivable --out results/prelabel_c02.json
```

- Nếu hai bản chắc chắn là cùng task và cùng ID, thêm `--same-ids`. Không bật chỉ vì hai file có ID 0.
- Nếu là hai export độc lập, ghép theo IoU trung bình trên hợp các frame có nhãn (mốc mặc định 0,35); đó là gợi ý ghép, không phải ground truth.
- Cùng track, cùng frame hiện, cùng hình và thuộc tính/cờ che → giữ; có thay đổi → sửa; track trước không ghép → ứng viên xóa; track sau không ghép → ứng viên bỏ sót. Báo cáo có thống kê 10 track pre-label đầu (hoặc ít hơn nếu mô hình chỉ tạo ít track) và tối đa ba ứng viên bỏ sót thực sự có mặt trong đầu ra. Không tự bịa đủ ba.
- Lệnh mẫu c02 chỉ so một track `drivable` và **không thay báo cáo thử c01**. Script có cờ nghi đổi ID trước sửa (track cũ mất, track mới chồng hình ở frame kề). Muốn kết luận số ID switch hoặc bỏ sót thật, xem lại cùng ảnh/track trong CVAT. Bản nhãn sau có lớp ngoài phạm vi model không tính là lỗi bỏ sót của pilot.

## Task 4 và 6: Đo đồng thuận hai vòng

Mẫu PowerShell cho bộ v0 đã chạy; sửa đường dẫn nếu thư mục của nhóm đặt tên khác:

```powershell
python code/day20.py iaa --round v0 --out results/inter_annotator_agreement_v0.json `
  --c01 Trai cvat_export/Trai-c01.xml `
  --c01 Quang cvat_export/nhom1_c01_quang.xml `
  --c01 Hung "cvat_export/c01_Hung(1).xml" `
  --c02 Trai cvat_export/Trai-c02.xml `
  --c02 Quang cvat_export/nhom1_c02_quang.xml `
  --c02 Hung "cvat_export/c02_Hung(1).xml"
```

Khi có 6 XML v1 độc lập, giữ nguyên lệnh và thứ tự, thay sáu đường dẫn, đổi `--round v1 --out results/inter_annotator_agreement_v1.json`. Dùng cùng ảnh và cùng mốc IoU. Điền `iaa_report.md` và Sheet lớp từ các kết quả, không nhập số giả cho v1.

- Ghép 1–1 cùng lớp, cùng frame theo IoU cao trước. Hộp dùng diện tích chữ nhật, polygon dùng mask, polyline dùng nét 11 px (quy ước giữ cố định giữa hai vòng), mốc IoU ≥ 0,50.
- F1 = 2 × số cặp khớp / (2 × số cặp khớp + số chỉ có ở A + số chỉ có ở B). Lớp không có trong schema của một bên không đưa vào F1 gộp; khi cả hai cùng không có nhãn thì F1 lớp đó là null.
- Độ lệch vạch dùng khoảng cách ngắn nhất trung bình hai chiều, theo vạch cùng vị trí. Mốc so là 5 px. Kappa tính trên nhãn đã khớp và có thuộc tính cả hai bên; khi không xác định trả null, không điền 0 hoặc 1.
- Chương trình bỏ hình `outside=1`, có nối giữa các keyframe. Hình đa giác/đường có số đỉnh thay đổi được lấy mẫu lại để nội suy; không cam kết trùng từng pixel với nội suy của CVAT. Nếu cần tái lập tuyệt đối giữa hai vòng, dùng export ghi rõ hình từng frame và rà trên CVAT.
- ID switch là **ứng viên đổi ánh xạ qua hai frame kề nhau**; chỉ số ID cục bộ khác tên nhau không phải lỗi. Flicker A–B–A là ứng viên; phải nhìn clip để loại thay đổi thực tế.

## Task 3/6: Sàng lọc clip riêng và so với team-gold

```powershell
python code/day20.py qc --clip c06 --xml cvat_export/nhom1_c06_quang.xml --height 716 --out results/c06_qc.json
python code/day20.py gold --clip c01 --gold cvat_export/team-gold/c01.xml --annotator Trai cvat_export/v1/Trai-c01.xml --out results/c01_vs_gold.json
```

- `qc` chỉ gắn cờ hộp nhỏ (15 px), hình vượt biên, bước nhảy hình (>10 px) và cách gán thuộc tính A–B–A. Chuyển động xe/camera có thể tạo cờ nhảy hợp lệ. Kiểm tra thủ công các cờ, nhãn bị bỏ sót, cùng/sai ID thật, che khuất và mức độ theo phiếu QC trước khi tính tỷ lệ lỗi.
- `gold` cần XML team-gold thật đã chốt; có thể lặp `--annotator NAME XML` cho nhiều người. Không lấy một bản cá nhân đặt tên gold để chấm nộp.
- Quyết định Release/Hold/Rework vẫn do nhóm chốt sau khi xử lý nguồn, quyền riêng tư và QC mẫu. Không dùng số cờ tự động làm số lỗi chính.

## Những gì đã chạy

- `smoke_test.py`: chạy ví dụ tính tay F1 = 0,5, kappa = 0 và A–B–A tạo một ứng viên flicker. Đã chạy cut/check/contact trên video test và chạy gold trên XML test.
- Thực tế: đo lại đúng bộ 6 XML v0 với bản mới của Hùng, F1 gộp **35,8900%**; chạy sàng lọc cả 8 XML riêng và kiểm 200 ảnh của 10 clip. Bộ ảnh có đủ 20/clip, rộng 1280 px; bảng hiện có 8 cờ nguồn (7 dòng giấy phép YouTube chuẩn và một nguồn video trùng). `results_da_chay/` chứa kết quả văn bản, không kèm ảnh, clip gốc, XML gán nhãn hay email xuất CVAT.
- Kiểm hình học pilot `c02` SAM2 so với Hùng: một track drivable ghép được và có chỉnh sửa. Đây không xác nhận số lỗi, ID switch hoặc bỏ sót thật; báo cáo c01 là pilot khác.
- Chưa chạy v1 hoặc gold của nhóm khi chưa được cung cấp bộ XML đã chốt.

Theo mục 11, nhóm có thể dùng AI hỗ trợ viết code nhưng cần tự chạy, giải thích cách đo và tự kiểm ca mẫu trước khi bàn giao. Có thể push **code thuần** lên repo nếu nhóm cần quản lý phiên bản; gói nộp `code/` nằm trên Drive lớp. Không push ảnh, clip gốc, XML có thông tin tài khoản hoặc contact sheet chưa che thông tin.
