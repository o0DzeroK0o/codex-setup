# Sổ thao tác Google Flow

Vào [Flow](https://flow.google.com/) qua công cụ của nền tảng đang dùng. Tên nút, model và giá phụ thuộc giao diện. Ghi đúng tên thật của từng tệp và liên kết dự án vào thư mục tập. Chỉ tạo một dự án mới cho mỗi phim mới. Tiếp tục cùng dự án khi sửa hoặc tải lại.

## Tạo và tìm ảnh

- Chọn Image, 9:16. Ưu tiên Nano Banana 3 khi có, x1 trước, xem giá trên giao diện. Khi cần nhiều bản, tính theo đúng số bản. Đặt tên ảnh khác nhau. Nếu danh sách Batch khó xem, chọn Grid trong View settings.
- Gắn từng tham chiếu bằng dấu cộng hoặc Start, tìm theo tên rồi Add to prompt. Ưu tiên ảnh đã có trong project. Kiểm lại từng thẻ sau mỗi lượt vì giao diện có thể tự bỏ ảnh. Không suy ra đã gắn ảnh từ nội dung prompt.
- Chỉ nhập khi con trỏ ở đúng ô. Mỗi prompt một dòng. Kiểm phần cuối khối kích thước đã vào đủ trước khi gửi. Soát số vật, bàn tay, ảnh bị gắn dấu sao, chữ hoặc logo. Báo dấu nhận diện của dịch vụ nếu còn.

## Character và giọng

Từ Characters chọn Add from project, tìm tờ nhân vật đã duyệt, chọn Add media rồi đặt tên. Trong Select a voice, nghe giọng nền theo giới tính, âm sắc và cao độ. Nhập Sample dialogue tối đa 120 ký tự theo mẫu gốc, theo giới hạn thật nếu khác. Trong Customize performance mô tả vùng giọng, hơi thở, tốc độ và cảm xúc. Preview và trình âm thanh cho người dùng. Sau khi duyệt mới Save new voice nếu cần, Add to character và Done. Kiểm lại tên giọng đã lưu. Nếu giao diện thiếu tính năng, báo rõ trước khi đổi phương án thoại.

## Tạo video và nhận tệp

- Chọn Video, 9:16, ưu tiên Omni Flash nếu có, 720p, 6 giây, x1. Đổi Length bằng thanh trượt hoặc phím mũi tên, đọc lại số. Dùng Frames với Start cho cảnh không nói. Với thoại chọn Ingredients, gắn Character và đúng ảnh đầu. Khi thừa vật, ghi rõ “exactly ONE” và giảm động tác. Ưu tiên điều khiển từng clip có ảnh. Nếu Tác nhân chỉ nhận chữ, chuyển sang bảng tạo thủ công.
- Sau khi gửi kiểm thẻ tiến trình và thư viện, ghi ID, thời lượng, lần thử. Không bấm lại khi chưa rõ trạng thái. Khi hiện xác nhận đúng lô, chỉ phê duyệt lô được giao. Nếu có cảnh báo hoạt động bất thường thì dừng, làm theo thông báo và không né xác minh.
- Mở clip theo tên, bấm tải ở đầu trình sửa và chọn 720p kích thước gốc nếu đúng nguồn. Kiểm tệp thực sau mỗi lần tải trước khi chuyển clip, đối chiếu nội dung và thời lượng. Nếu thiếu, tải lại đúng clip. Tránh nâng 4K có phí. Không suy đoán bằng tên tệp mới nhất.
- Nếu cần bản dựng trong Flow, mở clip đầu, chọn Thêm đoạn video ở cuối đoạn, chọn đúng clip kế và kiểm tổng thời lượng sau mỗi lần thêm. Dấu cộng đi theo đoạn được chọn. Kiểm vị trí bên phải đoạn cuối kể cả khi đầu phát đã tới cuối phim. Dùng Tải cảnh xuống, kiểm tệp xuất. Giữ bản cục bộ khi cần chỉnh tốc độ và trộn tiếng.
- Nếu đã có Whisper có thể dùng `whisper clips/canh1.mp4 --model medium --language vi --word_timestamps True` để gợi ý mốc cắt. Nghe lại vì nhận dạng có thể bịa lời trên nhạc. Ghi phụ đề theo lời đã nghe.

Chuyển thể từ hướng dẫn thao tác của Non-tech làm AI và lần thử thực tế trên Flow.
