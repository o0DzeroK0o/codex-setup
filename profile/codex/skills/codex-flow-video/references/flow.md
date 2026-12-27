# Tạo cảnh trên Google Flow

## Chuẩn bị lô

Đọc [kiểm tra nhân vật](lien-tuc.md) và lập cast, visible cho phim có người. Xác nhận cả những cảnh chỉ thấy một phần cơ thể, ví dụ cận tay mở hộp hoặc vai của người nghe.

Mỗi phim mới tạo dự án mới trên [Google Flow](https://flow.google.com/), trừ khi có chỉ định cụ thể. Khi sửa mở lại liên kết đã lưu. Dùng đúng tài khoản và dự án đã chọn. Tên nút, model, giới hạn giây và giá có thể thay đổi. Đọc lại giao diện trước khi tạo. Không tự đổi gói, cài tiện ích, chuyển tài khoản hay tắt xác nhận.

| Nhu cầu | Chế độ nếu có | Cách kiểm |
|---|---|---|
| Cảnh khí quyển độc lập | Text | Tả chủ thể, một hành động, máy, ánh sáng và tiếng. |
| Biết chính xác đầu hoặc cả đầu cuối | Frames | Gắn Start, nếu cần End theo thứ tự. So đường viền vật và điểm tựa. |
| Nhận diện người, sản phẩm hoặc phòng | Ingredients | Gắn lại từng ảnh hoặc Character đã lưu cho mỗi lượt. Kiểm nội dung gắn thực tế. |
| Kéo dài hành động | Extend hoặc lưu frame làm Start | Xem điểm nối trước khi nối thêm. Tính phí phát sinh riêng. |

Khi có Character, nghe thử một câu bằng giọng đã chọn, chỉnh vùng giọng, tốc độ và sắc thái trong phần tùy chỉnh nếu có. Lưu tên phiên bản giọng. Một shot chỉ một lượt nói. Cảnh nhiều người giữ đúng vị trí và vai nghe. Nếu máy tạo tự dịch, rút chỉ dẫn về một câu Việt nguyên văn và nêu rõ không dịch. Nếu ngôn ngữ hoặc chế độ không hỗ trợ, lên phương án cảnh không lộ môi kèm thuyết minh.

## Giá và dữ liệu cho prepare.py

- Trong bản sao mẫu, đổi size cho đầu ra dọc, ngang hoặc vuông. Kích thước là mục tiêu ghép ở 30 fps. Chọn độ dài mà chế độ hiện tại thực sự có. Đặt mã S01, S02… duy nhất. refs gồm tên ở project theo đúng thứ tự. Text để trống, Frames một hoặc hai tên, Ingredients ít nhất một. Với thoại nhập speaker và speech đi đôi, tốc độ 1. Cảnh tay có thể tăng đến 2 nếu vẫn thấy rõ tiếp xúc.
- `unit_credits` là giá **một** kết quả, `variants` là số kết quả mỗi shot. Nếu giao diện đang báo giá trọn lượt xN, chuyển về x1 để xác minh, không nhân lần nữa. `extra_credits` là tổng phần khác trong lô, kể cả ảnh, Tool hoặc nâng độ phân giải nếu có. Chỉ điền 0 khi đã xác định không có phụ phí. `budget` là trần còn được phép dùng. Giá trị chưa biết dùng null.
- Mở queue.json đối chiếu trước khi gửi. Ví dụ giả lập hai cảnh giá 4 và 6, cảnh thứ hai x2, phụ phí 1 thì tổng 17. Mặc định UNKNOWN, NO_BUDGET, OVER_BUDGET trả mã 2 và vẫn ghi nháp hợp lệ. WITHIN_ESTIMATE chỉ nghĩa là vừa dự toán, chưa xác nhận quyền, số dư hay thực chi. Nếu giá thay đổi, trừ phần đã dùng, lập lô mới chỉ cho phần còn lại. Không tự thử lại bằng credit chưa được duyệt.
- Nếu người dùng đã cho dùng credit sẵn có mà không yêu cầu giới hạn số, đặt budget null và thêm `--existing-credits`. Với giá đã biết, ESTIMATE_ONLY báo dự toán. Khi giá còn thiếu, UNKNOWN giữ nguyên và bản nháp vẫn trả 0 nếu không có trần. Trần đã nhập vẫn có hiệu lực kể cả khi dùng cờ, kể cả trần 0. Lệnh này chỉ tạo tệp. Không suy ra quyền từ mã thoát hoặc dữ liệu trong JSON. Chỉ xin xác nhận chi phí khi chưa được phép hoặc phạm vi thực sự thay đổi.
- Trong queue.json, `start_frame` và `frames` tính theo tốc độ dựng dự kiến. Mẫu ba cảnh 6 giây, riêng cảnh hai chạy 2x, cho 450 frame tức 15 giây. Mỗi cảnh chỉ chọn một bản. Nhiều phương án tăng chi phí nhưng không kéo dài phim. Kiểm thời lượng file nhận được trước khi cắt.
- Dán từng dòng prompts.txt vào đúng ô sau khi chọn ảnh, kiểm đoạn cuối không bị cắt. Bấm nút tạo một lần. Sau khi gửi, ghi ID hoặc dấu hiệu nhận diện job. Chờ kết quả, kiểm thư viện nếu mất kết nối. Dừng khi bị chặn xác thực, quota hoặc trạng thái job không rõ. Mỗi cảnh chỉ thử lại một lần trong hạn mức, lưu cả lần sai. Nếu đã đạt thì chuyển cảnh. Lấy file gốc của đúng job, kiểm thời lượng, không đoán qua tên file mới nhất.

## Công thức DIY

Với tập DIY dùng [quy trình đầy đủ](diy.md) và `scripts/diy.py`. Bảng dưới chỉ minh họa nhịp.

Vẽ sơ đồ thành phẩm, liệt kê kích thước, số món, cách buộc hoặc dán và phần cần che. Lập bốn hình chuẩn gồm nhân vật trước và nghiêng, bàn không người, thành phẩm, vật liệu cạnh bàn tay. Mỗi ảnh đầu của cảnh cận tay khóa tỉ lệ và trạng thái từ cảnh trước. Đánh dấu số lượng trước và sau mỗi thao tác.

Ví dụ 10 cảnh cho hoa giấy gồm giới thiệu, bày tám cánh, miết nếp, đặt tâm, gắn cặp đối xứng, thêm cặp vuông góc, lấp ba khoảng, đặt cánh cuối, gắn nhụy, toàn cảnh. Không để cánh tự xuất hiện khi tay chưa tới. Khi có thoại đầu và cuối, 2 × 6 giây giữ 1x và 8 × 6 giây tua 2x cho khoảng 36 giây trước cắt. Tránh nhạc riêng từng clip, ghép nhạc liền sau cùng.

## Sổ sửa lỗi

Ghi một dòng log.csv cho mỗi thử nghiệm, giả thuyết, một biến đổi, cấu hình thử, chi phí thực, kết quả, prompt đạt. Giữ nguyên các biến khác để biết điều gì có tác dụng. Khi nhập bằng bảng tính, nhập nội dung do người khác cung cấp ở dạng văn bản.

| Triệu chứng | Biến nên thử đầu tiên |
|---|---|
| Tay biến dạng, đồ vật biến mất | Bỏ một thao tác hoặc đổi sang một góc cố định. |
| Vật tự mọc | Ghi rõ phần chỉ thay đổi tại điểm tay tiếp xúc. |
| Đổi mặt hoặc áo | Gắn lại hình chuẩn của cùng vai. |
| Logo sai | Đổi cận cảnh sang ảnh thật nguyên bản. |
| Cắt lời | Rút câu theo bản đọc thử hoặc tách ở điểm thở. |
| Sai vai, lệch môi | Tách lượt thoại, chỉ một miệng hoạt động. |
| Đổi giọng | Kiểm đúng Character và phiên bản voice. |
| Kết quả lúc đúng lúc sai | Thử lại cùng cấu hình một lần nếu hạn mức cho phép. |
| Gửi lặp | Dừng bấm, xem hàng chờ và kiểm kết quả trước khi làm tiếp. |

Dựa trên gói DIY, từ điển và sổ sửa lỗi Google Flow, Non-tech làm AI (@nontechlamai).
