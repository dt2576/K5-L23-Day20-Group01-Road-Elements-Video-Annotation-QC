# Lab Day 20 — Xưởng nhãn video Road/SVM

Nguồn: `Lab_Day_20.md`. Các mục đánh số giữ theo đề gốc.

# GUIDE — Hướng dẫn triển khai

Đọc cùng [CHECKPOINTS.md](CHECKPOINTS.md) và [SUBMISSION.md](SUBMISSION.md). Không tự bổ sung schema Road v2.0 khi chưa có tài liệu.

## 1Tổng quan

**Thời lượng**210′: 09:30–13:00. Bắt đầu ngay lúc 09:30, nghỉ 10′ giữa buổi, present 30′ cuối buổi

**Nhóm**4–5 người. Mỗi người giữ một vai ở round 1 và đổi vai ở round 2

**Dữ liệu**Nhóm tự thu thập 10 video giao thông Việt Nam → 10 clip × 20 frame = **200 frame**; gán nhãn mọi frame

**Công cụ**CVAT ([cài đặt](../../_shared/CVAT-SETUP.md)) · ffmpeg · một model pre-label tự chọn · Google Sheet/Form của lớp · thư mục Drive của nhóm

**Slide**[Lý thuyết](../slides/lec.html) · [Kickoff thực hành](../slides/thuc-hanh.html)

**Điểm khác so với các lab trước**

- Lab này **không học lại** hệ phân loại nhãn (taxonomy), QCVN 41 hay luật vạch, biển, đèn: phần này đã học ở Day 11 và bài giảng Day 20.
- Lớp **không phát sẵn video**. Mỗi nhóm tự thu thập, lọc và cắt dữ liệu trong 25′ đầu buổi.
- Trọng tâm là **làm việc nhóm theo quy trình**: chọn dữ liệu hợp lệ, thống nhất quy tắc, đo mức đồng thuận, sửa quy tắc có kiểm soát, và báo cáo bằng số liệu.

### Sau buổi này, học viên làm được

1.  Thu thập video giao thông đúng quy cách: chọn nguồn hợp lệ, ghi nguồn và giấy phép, loại video không dùng được, cắt đúng 200 frame.
2.  Viết bộ hướng dẫn (guideline) v0 một trang cho dữ liệu của nhóm và giải thích vì sao chọn 4–5 lớp nhãn chính.
3.  Dùng pre-label đúng cách: đếm số nhãn giữ, sửa, xoá và chỉ ra model bỏ sót gì trên cảnh Việt Nam.
4.  Gán nhãn chuỗi frame nhất quán: mỗi vật giữ một ID, thuộc tính không nhảy lung tung, hình vẽ không giật giữa các frame.
5.  Đo mức đồng thuận giữa người gán nhãn (F1, Cohen's kappa, ID switch, flicker) và hiểu mỗi chỉ số nói gì.
6.  Đề xuất sửa guideline có bằng chứng, qua form, và cập nhật guideline v1.
7.  Kiểm tra mẫu bằng Phiếu QC 2 và ra quyết định Release / Hold / Rework dựa trên số liệu.
8.  Trình bày kết quả của nhóm trong 4 phút bằng khuôn 5 slide.

## 2Ý tưởng bài lab & thuật ngữ

Một đội gán nhãn thật không chỉ vẽ nhãn. Đội đó phải có dữ liệu dùng được, làm sao để nhiều người gán ra cùng một kết quả, và biết khi nào kết quả chưa đạt. Buổi lab đi qua đúng các bước đó:

| Bước                           | Câu hỏi nhóm cần trả lời                                                             | Bằng chứng nộp                            |
|--------------------------------|--------------------------------------------------------------------------------------|-------------------------------------------|
| Thu thập dữ liệu               | Video nào dùng được? Nguồn có hợp lệ không? 10 clip đã đủ loại cảnh chưa?            | `sources.csv`, 200 frame, contact sheet   |
| Guideline v0                   | Gán những lớp nào, theo quy tắc nào, ca nào còn chưa rõ?                             | Guideline 1 trang                         |
| Pre-label                      | Model giúp được bao nhiêu, sai ở đâu trên cảnh Việt Nam?                             | Bảng giữ / sửa / xoá                      |
| Gán độc lập                    | Mỗi người tự làm thì kết quả có giống nhau không?                                    | File export CVAT của từng người           |
| Đo đồng thuận                  | Giống nhau đến mức nào? Khác nhau ở lớp, thuộc tính nào?                             | Báo cáo đồng thuận v0                     |
| Xử lý bất đồng + sửa guideline | Khác nhau vì một người sai, vì quy tắc chưa rõ, hay vì dữ liệu? Sửa quy tắc thế nào? | Edge-case log, form đề xuất, guideline v1 |
| Kiểm tra + quyết định          | Lô dữ liệu này đã bàn giao được chưa, kể cả về nguồn và quyền riêng tư?              | Phiếu QC 2 + memo quyết định              |

**Vì sao gán nhãn video, không phải ảnh lẻ**Mỗi vạch, biển, đèn phải giữ **một ID** suốt clip. Nhiều lỗi chỉ lộ ra khi xem liên tục: đổi ID giữa chừng, màu đèn nhảy qua lại, đường vạch giật. Vì vậy mỗi clip là 20 frame **liền nhau** (4 s, 5 frame mỗi giây), không phải 20 ảnh rời.

**Vì sao tự thu thập dữ liệu Việt Nam**Đường Việt Nam có nhiều thứ mà dữ liệu nước ngoài thiếu: xe máy che vạch liên tục, hẻm không có vạch, biển cũ và biển mới lẫn nhau, vạch mờ, dòng chữ giờ và tốc độ in trên hình của camera hành trình. Khi tự chọn dữ liệu, nhóm sẽ thấy quyết định ở bước thu thập ảnh hưởng thế nào đến guideline, pre-label và kiểm tra chất lượng.

**Coach làm gì trong buổi**Coach kiểm dữ liệu ở mốc 10:05 và duyệt các đề xuất sửa guideline. Coach không giảng lại bài mà sẽ hỏi: "Nguồn và giấy phép của clip này ở đâu?", "Bằng chứng đâu? Sửa quy tắc này thì nhãn đã gán bị ảnh hưởng thế nào?"

### Thuật ngữ dùng trong bài

| Thuật ngữ                         | Nghĩa trong bài lab                                                                                    |
|-----------------------------------|--------------------------------------------------------------------------------------------------------|
| frame, clip                       | Frame là một ảnh cắt ra từ video. Clip là 20 frame liền nhau lấy từ một đoạn 4 s                       |
| track                             | Một vật được theo dõi qua nhiều frame và giữ cùng một ID                                               |
| keyframe, nội suy (interpolation) | Chỉ vẽ ở vài frame (keyframe); CVAT tự tính vị trí ở các frame giữa                                    |
| pre-label                         | Nhãn do máy gán sẵn để người kiểm và sửa                                                               |
| overlap clip                      | Clip mà **mọi** người gán nhãn trong nhóm cùng gán, mỗi người một bản riêng, để so sánh với nhau       |
| team-gold                         | Bản nhãn chuẩn của nhóm cho overlap clip, chốt sau khi đã thống nhất                                   |
| đồng thuận (IAA)                  | Mức giống nhau giữa nhãn của các người gán nhãn (inter-annotator agreement)                            |
| ID switch                         | Cùng một vật nhưng bị đổi sang ID khác giữa chừng                                                      |
| flicker                           | Thuộc tính nhảy qua lại giữa các frame liền nhau dù ngoài thực tế không đổi (ví dụ đèn đỏ → xanh → đỏ) |
| edge case                         | Ca khó mà quy tắc hiện tại chưa nói rõ phải gán thế nào                                                |
| contact sheet                     | Một ảnh ghép các frame thu nhỏ, để xem nhanh cả clip                                                   |
| bị che khuất (occluded)           | Vật vẫn còn trong cảnh nhưng bị xe hoặc người che một phần                                             |
| Release / Hold / Rework           | Bàn giao được / tạm giữ chờ bổ sung / phải làm lại                                                     |

## 3Dữ liệu cần thu thập

### Lớp nhãn (theo Guideline Road v2.0)

Chỉ gán **phần tử đường**: `lane` (vạch làn, vẽ polyline), `road_curb` (mép đường), `crosswalk` (vạch qua đường), `drivable` (vùng xe chạy được, vẽ polygon), `traffic_light` (khung chữ nhật + màu đèn), `traffic_sign` (khung chữ nhật + nhóm biển), `stop_line` (vạch dừng), `road_arrow` (mũi tên trên mặt đường), `road_text` (chữ trên mặt đường).

**Không gán** xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Khi các vật này che phần tử đường, đánh dấu phần tử đó là `occluded`. Mỗi nhóm chọn **4–5 lớp chính** cho guideline v0 và ghi lý do; không bắt buộc gán đủ 9 lớp. Thuộc tính của từng lớp xem trong Guideline Road v2.0 phát trong buổi.

### Yêu cầu dữ liệu của mỗi nhóm

| Mục                  | Yêu cầu                                                                                                                                                              |
|----------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Số video             | **10 video khác nhau**. Mỗi video chỉ lấy **1 đoạn**                                                                                                                 |
| Clip                 | Đoạn liên tục 4 s, lấy 5 frame mỗi giây → **20 frame / clip**, tổng **200 frame**                                                                                    |
| Góc quay             | Camera nhìn về phía trước, gắn trên ô tô hoặc xe máy: camera hành trình, action cam, hoặc điện thoại kẹp giá cố định. Quay **ngang**                                 |
| Chất lượng           | Video gốc từ 720p trở lên; frame xuất ra rộng 1280 px; nhìn rõ mặt đường ở nửa dưới hình                                                                             |
| Loại cảnh (bắt buộc) | Trong 10 clip phải có: ≥ 2 giao lộ có đèn · ≥ 2 đường có vạch rõ · ≥ 2 hẻm, vạch mờ hoặc không vạch · ≥ 2 đoạn nhiều biển báo. Nên có ≥ 1 clip ban đêm hoặc trời mưa |
| Không dùng           | Video tua nhanh · quay dọc · cầm tay rung mạnh · chữ, logo, sticker che quá 10% hình · camera trong xe quay người · cảnh tai nạn · video đã ghép hoặc chỉnh màu mạnh |

### Chia 10 clip trong nhóm

| Phần                       | Số clip | Frame | Dùng để                                                                                                                                                                                                |
|----------------------------|---------|-------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Overlap clip               | 2       | 40    | Mọi người gán nhãn đều gán, mỗi người một bản, để đo đồng thuận; sau khi thống nhất trở thành team-gold. Chọn 2 clip **khó nhất**: ít nhất 1 giao lộ có đèn và 1 đoạn vạch mờ hoặc bị xe máy che nhiều |
| Clip riêng                 | 8       | 160   | Nhóm 5 người (3 người gán nhãn): mỗi người gán nhãn 2 clip, Reviewer 1, Guideline owner 1. Nhóm 4 người (2 người gán nhãn): mỗi người gán nhãn 3 clip, Reviewer 1, Guideline owner 1                   |
| Clip thêm (không bắt buộc) | ≤ 2     | ≤ 40  | Chỉ dành cho nhóm xong sớm; không tính điểm. Nhóm có camera 360 hoặc mắt cá (fisheye) có thể thử cảnh SVM ở phần này                                                                                   |

Mỗi người gán nhãn làm khoảng 80–100 frame (2 overlap clip + 2–3 clip riêng) trong 30′, tức khoảng 4–5′ cho một clip 20 frame.

### Nguồn video được dùng

| Nguồn                                                                                          | Điều kiện                                                                                                      | Cần ghi vào `sources.csv`                              |
|------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------|--------------------------------------------------------|
| **Tự quay** (nên dùng)                                                                         | Người quay **không phải người lái**; điện thoại hoặc camera kẹp giá cố định; tuân thủ luật giao thông khi quay | Người quay, ngày, quận/tỉnh, thiết bị                  |
| Camera hành trình của người thân, người quen                                                   | Chủ xe đồng ý cho dùng trong lớp học; chỉ dùng trong lớp                                                       | Chủ xe (viết tắt tên), "đồng ý dùng nội bộ", ngày quay |
| Video trên mạng có giấy phép **Creative Commons** (ví dụ YouTube, lọc theo "Creative Commons") | Trang video ghi rõ giấy phép CC BY hoặc tương đương; chỉ dùng trong lớp                                        | URL, tên kênh, giấy phép, thời điểm bắt đầu đoạn cắt   |

**Không được dùng**Video YouTube giấy phép chuẩn (Standard YouTube License) · video đăng lại trên TikTok, Facebook không rõ chủ · clip tai nạn, "camera giao thông hài" · dữ liệu từ dataset có điều khoản riêng mà nhóm chưa đọc (WoodScape, BDD100K…). Clip không có dòng hợp lệ trong `sources.csv` thì **không đưa vào CVAT**.

**An toàn và quyền riêng tư**

- Không quay khi đang lái xe, không dừng đỗ sai luật để quay, không đứng dưới lòng đường.
- Biển số xe và mặt người **không gán nhãn** nhưng vẫn là thông tin cá nhân. Dữ liệu chỉ lưu trong thư mục Drive của lớp; không đăng công khai.
- Ảnh đưa vào slide, form hay bảng chung phải **làm mờ biển số và mặt người** nhìn rõ, và che dòng toạ độ GPS nếu camera có in lên hình.

## 4Chuẩn bị trước buổi học

1.  **Mỗi người mang theo ít nhất 2 video** đúng yêu cầu ở mục 3 (tự quay, hoặc camera hành trình có đồng ý của chủ xe), hoặc ít nhất 2 link video Creative Commons. Video quay khi người quay đang lái sẽ bị loại.
2.  Ghi sẵn nguồn của từng video: ai quay, ngày, nơi quay, hoặc URL và giấy phép.
3.  Cài `ffmpeg` trên máy và chạy thử `ffmpeg -version`. Nếu định dùng video trên mạng, cài thêm `yt-dlp`.
4.  Đăng nhập được CVAT của lớp và thư mục Drive của nhóm (lớp gửi link trước buổi).
5.  Xem lại slide Day 11 (luật vạch, biển, đèn; Phiếu QC 1) và bài giảng Day 20.
6.  Mỗi nhóm cần ít nhất 1 người quen dùng dòng lệnh để chạy ffmpeg.

## 6Nhiệm vụ chi tiết

**Kickoff · Chia vai và quy tắc buổi**10 phút

| Vai (round 1)                       | Việc chính                                                                                                                |
|-------------------------------------|---------------------------------------------------------------------------------------------------------------------------|
| Data lead (một người gán nhãn kiêm) | Điều phối Task 0: giữ `sources.csv`, cắt frame, tạo task CVAT, kiểm đủ 10 × 20 frame; trả lời coach về nguồn và giấy phép |
| Người gán nhãn (annotator) ×2–3     | Kiểm và sửa pre-label trên 2 overlap clip và clip riêng. Khi làm overlap clip **không trao đổi** với nhau cho đến Task 5  |
| Reviewer                            | Kiểm chéo clip của người khác; chốt team-gold cho overlap clip; kiểm tra mẫu ở Task 6, gồm cả nguồn dữ liệu               |
| Guideline owner                     | Giữ guideline v0, v1 và nhật ký thay đổi; gửi form đề xuất; quản lý tên file, thư mục, Sheet nhóm                         |

Ở round 2 (Task 6) cả nhóm **đổi vai** để mỗi người nhìn nhãn từ một góc khác.

**Quy tắc buổi:**

1.  Mọi quyết định về quy tắc gán nhãn đều phải ghi lại.
2.  Không sửa guideline bằng lời nói; mọi thay đổi đi qua form.
3.  Mọi kết luận phải có số liệu cụ thể, không dùng "khoảng", "chắc là".
4.  Clip chưa có nguồn hợp lệ thì chưa gán.

**Task 0 · Thu thập và chuẩn hoá dữ liệu**25 phút

1.  **Gom và lọc (7′):** mọi người đưa video vào thư mục `raw/` của nhóm, đặt tên `v01.mp4`, `v02.mp4`… Data lead loại video không đạt yêu cầu ở mục 3. Nếu thiếu, 1–2 người tìm video Creative Commons, tối đa 7′.

2.  **Chọn đoạn (6′):** mỗi video chọn 1 đoạn 4 s nhìn rõ phần tử đường, ghi thời điểm bắt đầu (`start_time`). Đánh dấu loại cảnh của từng clip để chắc chắn đủ 4 loại bắt buộc. Chọn **2 overlap clip** khó nhất.

3.  **Cắt frame (7′):** mỗi clip ra đúng 20 ảnh JPG. Ví dụ với video `v01.mp4`, đoạn bắt đầu ở phút 1 giây 23:

        mkdir -p frames/c01
        ffmpeg -ss 00:01:23 -i raw/v01.mp4 -vf "fps=5,scale=1280:-2" \
               -frames:v 20 -q:v 2 frames/c01/teamA_c01_%03d.jpg
        ls frames/c01 | wc -l     # phải ra 20

    - `-ss 00:01:23`: thời điểm bắt đầu; `fps=5`: 5 frame mỗi giây; `scale=1280:-2`: rộng 1280 px; `-frames:v 20`: lấy đúng 20 frame.
    - `%03d` đặt tên file 001, 002… để CVAT xếp đúng thứ tự. Thay `teamA` bằng tên nhóm.
    - Video Creative Commons: ghi giấy phép vào `sources.csv` **trước**, rồi mới tải: `yt-dlp -f "bv*[height<=1080]" -o raw/v05.mp4 URL`.
    - Tạo contact sheet (script `make_clips`, mục 11) và xem nhanh: loại clip mờ, chói nắng, hoặc không thấy phần tử đường.

4.  **Điền nguồn và tạo task CVAT (5′):** điền đủ `sources.csv` (các cột ở mục 7). Mỗi clip tạo một task CVAT từ 20 ảnh. Riêng overlap clip, tạo **mỗi người gán nhãn một task** (ví dụ `teamA_c01_ann1`, `teamA_c01_ann2`) để mỗi người gán riêng.

**Coach kiểm lúc 10:05**Coach mở `sources.csv` và thư mục `frames/` của nhóm, kiểm: đủ 10 clip × 20 frame; mỗi clip có nguồn và giấy phép hoặc đồng ý; đủ 4 loại cảnh; không có clip quay khi người quay đang lái. Nhóm chuẩn bị trả lời: "Nhóm đã loại clip nào, vì sao?"

**Kết quả:** thư mục `frames/` (10 clip × 20 frame), `sources.csv`, contact sheet, các task CVAT.

**Task 1 · Guideline v0**15 phút

1.  Xem contact sheet của 10 clip và liệt kê các phần tử đường xuất hiện.
2.  Chọn **4–5 lớp chính** trong Road v2.0 và ghi lý do. Ví dụ: "4/10 clip là hẻm không vạch nên ưu tiên `drivable` và `traffic_sign`".
3.  Viết guideline v0 **một trang**, gồm:
    - các lớp đã chọn và thuộc tính bắt buộc của từng lớp;
    - 5 quy tắc quan trọng nhất cho video: giữ ID thế nào, xử lý khi bị xe máy che, khi nào kết thúc một track, khi nào mở track mới, đổi thuộc tính theo thời gian ra sao;
    - **vùng không gán**: chữ giờ, tốc độ, GPS in trên hình; nắp capo; vết bẩn trên kính;
    - danh sách ca còn chưa rõ.
4.  Gán thử 3 frame trong CVAT theo v0, mỗi người một frame khác nhau. Chỗ nào còn phân vân thì ghi vào edge-case log.

**Tự kiểm tra**Quy tắc nào trong guideline có thể bị hai người hiểu theo hai cách? Nếu chưa thấy, thử gán frame khó nhất của overlap clip.

**Kết quả:** guideline v0 (file hoặc Google Doc), edge-case log có ít nhất 3 dòng.

**Task 2 · Chọn và đánh giá pre-label**15 phút

Nhóm **tự chọn** model; bảng dưới chỉ là gợi ý. Các model này chủ yếu học trên dữ liệu nước ngoài, nên cảnh Việt Nam là phép thử thật.

| Loại nhãn                  | Gợi ý model                                                                                       | Hạn chế cần biết                                                                            |
|----------------------------|---------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|
| Vạch làn, vùng xe chạy     | YOLOP, CLRNet/UFLD, hoặc model segmentation học trên Mapillary Vistas, BDD (OneFormer, SegFormer) | Hay sai khi vạch mờ, hẻm không vạch, xe máy che kín làn, đường ngập, ban đêm                |
| Đèn, biển                  | YOLO học trên COCO (chỉ nhận ra `traffic light` và `stop sign`)                                   | Không cho màu đèn, không biết nhóm biển Việt Nam, không đọc biển phụ, dễ nhầm đèn đếm ngược |
| Vùng, track theo điểm chọn | SAM2/SAM3 cho video (thư viện Hugging Face transformers)                                          | Cần GPU; không tự biết lớp; CVAT bản miễn phí chỉ có SAM cho ảnh, chưa có cho video         |

1.  Chạy model trên **1 clip** 20 frame, nên chọn một clip riêng có giao lộ. Nếu model không chạy được, dùng pre-label dự phòng của lớp và ghi rõ là dự phòng.
2.  Đưa kết quả vào CVAT, xem 10 track đầu tiên và đếm từng track thuộc loại nào:
    - **giữ** (accept): đúng, không cần sửa;
    - **sửa** (edit): phải chỉnh hình vẽ hoặc thuộc tính;
    - **xoá** (delete): sai hoặc không cần;
    - **bỏ sót** (missed): model không nhận ra, người phải vẽ thêm.
3.  Ghi lại: dùng model nào cho lớp nào, tỉ lệ giữ / sửa / xoá, số ID switch trước khi sửa, và **3 chỗ model bỏ sót** (đưa vào edge-case log).
4.  Chốt pre-label dùng cho Round 1 và ghi 2 dòng lý do.

**Kết quả:** bảng đánh giá pre-label của nhóm.

**Task 3 · Round 1: gán nhãn độc lập**30 phút

1.  Mỗi người gán nhãn làm 2 overlap clip **trước**, trên task CVAT của riêng mình, không trao đổi với ai; xong mới làm clip riêng.
2.  Vật còn trong cảnh thì giữ nguyên ID. Vạch bị xe máy che rồi hiện lại: nếu chắc là cùng vạch thì giữ ID cũ; nếu không chắc thì mở track mới và ghi vào edge-case log.
3.  Đèn đổi màu **thật** thì đổi thuộc tính `color` đúng tại frame đổi. Không để màu nhảy qua lại giữa hai frame liền nhau.
4.  Vẽ ở keyframe rồi để CVAT nội suy các frame giữa; chỉ sửa frame nào bị lệch. Không vẽ lại từ đầu mọi frame.
5.  Không vẽ vào vùng không gán đã ghi trong guideline v0.
6.  Export mỗi clip theo định dạng **CVAT for video 1.1**, đặt tên `nhom_clip_nguoigan.xml` (ví dụ `teamA_c01_ann1.xml`).
7.  Reviewer làm xong phần mình thì kiểm chéo clip riêng của người khác và ghi lỗi theo mã QC.

**Cẩn thận khi pre-label trông đã đẹp**Nếu cả nhóm giữ nguyên pre-label mà không sửa, đồng thuận sẽ cao nhưng sai, vì mọi người cùng giữ lỗi của model. Tỉ lệ sửa bằng 0 thường là dấu hiệu chưa xem kỹ từng track.

**Kết quả:** file export CVAT của từng người, danh sách track đã sửa.

**Task 4 · Đo đồng thuận v0**15 phút

Chạy script `iaa_video` (mục 11) trên 2 overlap clip, hoặc tính tay trên 10 frame cách đều (5 frame mỗi clip).

| Chỉ số             | Đo cái gì                                                                                                                                                                                                                     | Đọc kết quả                                                      |
|--------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------|
| F1 theo lớp        | Ghép nhãn của hai người khi hai hình chồng lên nhau đủ nhiều (IoU ≥ 0,5), rồi tính precision (bao nhiêu phần nhãn của người này khớp người kia), recall (bao nhiêu phần nhãn của người kia được khớp) và F1 (gộp hai số trên) | Gần 1 là giống nhau. Lớp nào thấp thì quy tắc của lớp đó chưa rõ |
| Độ lệch đường vạch | Khoảng cách trung bình (px) giữa hai đường vạch hai người vẽ cho cùng một vạch                                                                                                                                                | Đạt khi ≤ 5 px (quy ước Day 11)                                  |
| Cohen's kappa      | Mức giống nhau về thuộc tính (màu đèn, kiểu và màu vạch, nhóm biển), đã trừ phần giống do ngẫu nhiên                                                                                                                          | ≥ 0,8 là tốt; dưới 0,6 cần sửa quy tắc                           |
| ID switch          | Số lần cùng một vật bị đổi ID giữa các frame, hoặc hai người đặt ID khác nhau cho cùng một vật                                                                                                                                | Cao là quy tắc nối track chưa rõ                                 |
| Flicker            | Số lần thuộc tính đổi giữa hai frame liền nhau mà ngoài thực tế **không** đổi                                                                                                                                                 | Cao là nhãn không ổn định theo thời gian                         |

1.  Điền kết quả vào tab "Bảng đồng thuận" trong Sheet của lớp (mỗi nhóm một dòng; ghi cả loại cảnh của 2 overlap clip).
2.  Chọn **3 chỗ đồng thuận thấp nhất** để xử lý ở Task 5.

**Lưu ý khi so với nhóm khác**Mỗi nhóm có dữ liệu riêng. F1 của nhóm có overlap clip là hẻm ban đêm không so trực tiếp được với nhóm có đường lớn ban ngày. Hãy so v0 với v1 của chính nhóm mình, và chỉ so với nhóm khác khi cùng loại cảnh.

**Kết quả:** báo cáo đồng thuận v0 (bảng số liệu + 3 chỗ thấp nhất).

**Task 5 · Xử lý bất đồng và sửa guideline**20 phút

1.  **Phân loại bất đồng (8′):** với mỗi chỗ hai người gán khác nhau, xếp vào một trong bốn loại:
    - \(A\) một người gán sai;
    - \(B\) quy tắc chưa rõ, đọc ra hai cách;
    - \(C\) hình quá mờ, quá khó, nên "không gán" cũng đúng;
    - \(D\) lỗi dữ liệu: chữ in trên hình, chói nắng, kính bẩn, frame trùng do video gốc giật.

    Loại B và C dẫn đến sửa guideline. Loại D ghi vào cột `note` của `sources.csv` và thêm vào vùng không gán; **không thay clip** sau 10:05.
2.  **Edge-case log:** mỗi ca ghi clip, frame, mô tả, cách gán của từng người và loại (A–D). Mục tiêu ít nhất 5 ca.
3.  **Form đề xuất sửa guideline (ít nhất 3 form):** gửi qua Google Form của lớp (các cột ở mục 7). Mỗi form cần: bằng chứng (clip + frame, ảnh đã làm mờ biển số), quy tắc đang dùng, quy tắc đề xuất, và ảnh hưởng đến nhãn đã gán.
4.  **Coach duyệt (8′):** coach xem lần lượt các form trên Sheet và trả lời Approve (duyệt), Reject (từ chối) hoặc Need info (cần thêm thông tin), kèm nhận xét. Ca được duyệt được đưa vào tab Edge Case Registry chung để **mọi nhóm** cùng tham khảo.
5.  Guideline owner cập nhật guideline v1 và nhật ký thay đổi: mỗi dòng thay đổi ghi kèm mã form.

**Form thế nào thì được duyệt**

- **Approve:** có bằng chứng, quy tắc mới viết cụ thể và kiểm tra được.
- **Need info:** chưa nói rõ ảnh hưởng đến nhãn đã gán.
- **Reject:** không có bằng chứng, trái QCVN 41 hoặc Road v2.0, hoặc thực ra chỉ do một người gán sai (loại A).

**Kết quả:** edge-case log, ít nhất 3 form, guideline v1 + nhật ký thay đổi.

**Task 6 · Round 2, kiểm tra mẫu và quyết định**20 phút

1.  **Đổi vai:** người gán nhãn ↔ Reviewer ↔ Guideline owner.
2.  **Round 2 (8′):** theo guideline v1, sửa lại các track bị ảnh hưởng trên 2 overlap clip. Reviewer so các bản và chốt **team-gold**.
3.  Đo lại đồng thuận v1 trên cùng overlap clip, dùng cùng các chỉ số ở Task 4. Ghi kết quả v0 → v1.
4.  **Kiểm tra mẫu (8′):** lấy ít nhất 60 nhãn từ các clip riêng, kiểm bằng Phiếu QC 2 mở rộng (mục 7); so overlap clip với team-gold. Kiểm thêm 3 mã dữ liệu QCD-25…27 trên toàn bộ `sources.csv` và `frames/`.
5.  **Quyết định:** áp quy tắc Release / Hold / Rework (mục 7) và viết memo 5 dòng theo mẫu: số liệu, quyết định, rủi ro còn lại.

**Kết quả:** đồng thuận v1, Phiếu QC 2, memo quyết định.

**Task 7 · Chuẩn bị present**10 phút

Điền **khuôn 5 slide**. Mỗi slide chỉ vài dòng và một bảng hoặc biểu đồ nhỏ; ảnh frame phải làm mờ biển số và mặt người.

1.  Dữ liệu và pre-label: nguồn của 10 clip (tự quay / camera hành trình / Creative Commons), các loại cảnh, clip đã loại; model đã dùng, tỉ lệ giữ / sửa / xoá.
2.  Quy trình và phân vai: ai làm gì, đổi vai thế nào.
3.  Đồng thuận v0 → v1, có số liệu cụ thể.
4.  2 edge case tiêu biểu, form đã gửi và kết quả duyệt.
5.  Quyết định Release / Hold / Rework và 1 bài học.

**Present (nhóm xung phong)**30 phút

Có tối đa 6 suất, mỗi suất 5′ (4′ trình bày + 1′ hỏi đáp). Nhóm giơ tay xung phong trước; nếu còn suất trống, coach bốc thăm trong các nhóm chưa trình bày. **Nhóm xung phong được điểm cộng** (mục 8).

Coach chấm theo bốn ý: số liệu cụ thể, quy trình rõ, bài học, phân vai. Nhóm không lên trình bày vẫn nộp slide và các sản phẩm khác.

## 9Lỗi hay gặp & cách xử lý

| Hiện tượng                                      | Nguyên nhân thường gặp                                                            | Cách xử lý                                                                                                                         |
|-------------------------------------------------|-----------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------|
| Không đủ 10 video đạt yêu cầu                   | Video quay dọc, tua nhanh, ban đêm quá tối; nhiều người quay cùng một tuyến đường | Loại sớm ngay khi gom video; 1–2 người tìm video Creative Commons, tối đa 7′; lúc 10:05 còn từ 8 clip thì làm tiếp với 8 clip      |
| Hết giờ Task 0 vì tìm video trên mạng           | Không mang video quay sẵn; xem hết video dài để chọn đoạn                         | Ưu tiên video mang theo; xem contact sheet thay vì xem cả video; lấy đoạn đầu tiên đạt yêu cầu, không tìm đoạn "đẹp nhất"          |
| Một clip không đủ 20 frame, CVAT xếp sai thứ tự | Quên `-frames:v 20`; tên file không có số 0 đứng trước                            | Dùng đúng lệnh mẫu (có `%03d`); kiểm bằng `ls | wc -l` trước khi tạo task                                                          |
| Không ghi được nguồn hoặc giấy phép             | Lấy video trên mạng không rõ chủ; chưa hỏi người thân                             | Không đưa clip vào CVAT; thay bằng video khác trước 10:05. Sau 10:05 thì ghi QCD-25 và quyết định Hold                             |
| Chữ giờ, tốc độ, GPS che góc hình               | Camera hành trình bật sẵn chế độ in thông tin lên hình                            | Ghi vùng đó là vùng không gán trong guideline v0; che toạ độ GPS khi đưa ảnh ra ngoài nhóm                                         |
| Pre-label gần như không dùng được               | Model học trên dữ liệu nước ngoài; xe máy che kín làn                             | Ghi đúng tỉ lệ xoá và bỏ sót: đây là kết quả có giá trị, đưa vào slide. Vẽ nhanh bằng keyframe + nội suy                           |
| Đồng thuận cao bất thường (F1 \> 0,95)          | Cả nhóm giữ nguyên pre-label; nhìn bài nhau; hoặc overlap clip quá dễ             | Mỗi người ghi ít nhất 2 chỗ đã sửa pre-label; ngồi tách nhau khi làm overlap clip; kiểm lại overlap clip có phải là clip khó không |
| Không kịp Round 1                               | Vẽ lại từ đầu thay vì sửa; không dùng nội suy cho track                           | Sửa ở keyframe, để CVAT nội suy phần giữa; bớt clip riêng nếu trễ quá 5′                                                           |
| Màu đèn flicker nhiều                           | Gán từng frame riêng lẻ, không gán theo track                                     | Chỉ đổi thuộc tính tại frame đèn đổi màu thật, các frame còn lại giữ nguyên                                                        |
| Vạch bị ID switch nhiều                         | Vạch bị xe máy che hoặc đứt đoạn rồi bị mở thành track mới                        | Viết quy tắc nối track trong guideline: bị che tối đa bao nhiêu frame thì vẫn giữ ID cũ                                            |
| Form đề xuất bị trả về "Need info"              | Chỉ ghi "chưa rõ", thiếu bằng chứng hoặc thiếu quy tắc đề xuất                    | Bổ sung clip + frame và viết câu quy tắc cụ thể rồi gửi lại                                                                        |
| Muốn sửa guideline ngay khi đang gán            | Bàn miệng trong nhóm cho nhanh                                                    | Vẫn phải gửi form; sửa quy tắc không qua form bị trừ 5 điểm                                                                        |
| Model không chạy được                           | Máy không có GPU hoặc thiếu thư viện                                              | Dùng pre-label dự phòng của lớp và ghi rõ là dự phòng trong báo cáo                                                                |
| Kappa thấp nhưng F1 cao                         | Khung khớp nhau nhưng thuộc tính khác (màu đèn, nhóm biển)                        | Tập trung form vào thuộc tính chưa rõ; thêm ví dụ minh hoạ vào guideline                                                           |
| Hết giờ khi present                             | Slide quá dài                                                                     | Bỏ chi tiết kỹ thuật; chỉ giữ số liệu, quyết định và bài học                                                                       |

## 11Công cụ hỗ trợ

Lớp cung cấp các script dưới đây trong repo `K5-L23-Day20-SVM-Student`. Script chỉ cần Python có sẵn và ffmpeg. Hướng dẫn chạy ghi trong file README của repo.

| Script                | Dùng ở         | Làm gì                                                                                                                          |
|-----------------------|----------------|---------------------------------------------------------------------------------------------------------------------------------|
| `make_clips`          | Task 0         | Đọc `sources.csv`, cắt mỗi video một đoạn 4 s thành 20 frame 1280 px, đặt tên đúng mẫu, tạo contact sheet                       |
| `check_dataset`       | Task 0, Task 6 | Kiểm đủ 10 clip × 20 frame, kích thước, tên và thứ tự frame, frame trùng, `sources.csv` đủ cột và có giấy phép (QCD-25, QCD-27) |
| `prelabel_acceptance` | Task 2         | So file pre-label với file đã sửa, đếm giữ / sửa / xoá / bỏ sót theo track                                                      |
| `iaa_video`           | Task 4, Task 6 | Tính F1, độ lệch đường vạch, Cohen's kappa, ID switch, flicker từ các file CVAT for video 1.1                                   |
| `check_tracks`        | Task 3, Task 6 | Tự kiểm một phần các lỗi QCV-21…24 trên một file                                                                                |
| `gold_compare`        | Task 6         | So bản của từng người với team-gold và gợi ý Release / Hold / Rework theo quy tắc ở mục 7                                       |

AI20K · AI in Action · VinUni. Tài liệu nội bộ cho lab coach.

