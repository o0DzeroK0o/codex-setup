# Tạo Tool lặp lại trong Flow

Dùng khi người dùng yêu cầu công cụ hoặc quy trình tái sử dụng như trong video. Nếu đầu ra cần là clip đơn lẻ, vào thẳng quy trình cảnh. Trước khi tạo hoặc sửa Tool, đọc quyền của dự án và xác định tên mới để tránh ghi đè.

## Chốt đầu ra bằng một ví dụ

Viết một bản sao [tool.json](../assets/tool.json) theo brief. Sáu trường goal, inputs, steps, output, limits, keep lần lượt khóa mục tiêu, dữ liệu, thao tác, kết quả, giới hạn và đặc điểm cần giữ. Thêm tên và các ca kiểm tra. Từ thư mục skill chạy `python scripts/tool.py tool.json thu-tool`. Dùng nội dung thu-tool/tool.txt để tạo Tool soạn prompt. Điền kết quả thật vào thu-tool/kiem-thu.md sau khi chạy trong Flow. Trạng thái DRAFT chỉ xác nhận đã tạo hai tệp trên máy. Nếu được giao Tool tạo media, thay phần giới hạn cuối bằng bước xem trước và xác nhận chi phí đúng yêu cầu trước khi dùng.

Hỏi một lượt phần còn thiếu trong sáu ý, rồi viết đặc tả ngắn. Ví dụ nhu cầu “biến ảnh đồ thủ công thành ba cảnh cho shop” có thể dùng nội dung sau làm prompt tạo Tool.

> Tạo công cụ “Ba góc của món đồ”. Mục tiêu là giúp chủ shop xem thử ba cách giới thiệu cùng sản phẩm trước khi quay. Nhận một ảnh thật, một danh sách tối đa ba thông tin đã kiểm chứng, tỉ lệ dọc hoặc ngang và lựa chọn có thoại. Đọc đặc điểm thấy được, giữ một hồ sơ vật thể dùng chung. Tạo lần lượt toàn cảnh, cận chi tiết và thao tác tay. Trả về bảng ba hàng gồm mã, ảnh cần gắn, trạng thái đầu và cuối, câu lệnh một dòng, người nói và nguyên văn nếu chọn thoại. Cho sửa từng hàng và chỉ làm lại hàng đã chọn. Không tự thêm giá, công dụng hoặc nhãn. Nếu thiếu ảnh, báo cần ảnh và giữ nguyên dữ liệu khác. Khi tắt thoại, không thêm lời. Chỉ xuất prompt để duyệt, không tự tạo media.

Đổi ví dụ theo mục tiêu thật. Nếu có bước tạo media trong Tool, tách nút xem trước với nút chạy, hiện số bản và dự toán trước khi gửi. Không lưu khóa, cookie hoặc dữ liệu người dùng khác vào Tool.

## Thao tác và kiểm thử

1. Vào đúng project, tìm Tools hoặc Công cụ, chọn tạo mới khi có, dán đặc tả và kiểm chức năng sẵn có. Trước thao tác phát sinh phí, áp dụng cùng giới hạn như tạo clip. Chưa có quyền hoặc mục này không có thì giao đặc tả, prompt và ca thử, ghi rõ chưa tạo Tool.
2. Chạy thử bằng dữ liệu mẫu không nhạy cảm. Với ảnh hoa giấy màu cam, tắt thoại, kỳ vọng ba mã khác nhau, cùng màu và không có câu nói. Bỏ ảnh thì kỳ vọng báo thiếu, không tiêu credit tạo clip. Bật thoại và nhập tiếng Việt có dấu thì kiểm đúng người, đúng câu, không tự dịch. Sửa cảnh hai, so cảnh một và ba trước và sau.
3. Ghi kết quả mong đợi, thực tế và một thay đổi cho mỗi lỗi. Thử lại ca sai và ca đã đạt sau lần sửa. Dừng sau hai vòng sửa chưa đạt cùng lỗi hoặc sớm hơn khi chạm giới hạn. Đọc lại phiên bản đã lưu trong project. Giao tên, đường dẫn khả dụng, đầu vào mẫu, kết quả đã kiểm và giới hạn. Không tự công khai Tool.
