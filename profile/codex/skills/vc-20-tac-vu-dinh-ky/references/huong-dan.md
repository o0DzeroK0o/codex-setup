# QT20 · Tác vụ theo lịch · Hướng dẫn áp dụng

## Thiết kế tác vụ định kỳ bằng ba câu hỏi

Sự kiện nào khởi chạy? Agent cần dữ liệu và quyền gì? Ai xem kết quả, can thiệp hoặc dừng việc? Ví dụ của Claude dùng một tác vụ tạo đề xuất sửa tài liệu và một tác vụ khác review khi đề xuất xuất hiện.

## Quyết định trong trường hợp dễ nhầm

Đặt khóa theo đối tượng và phiên bản nghiệp vụ. Hai thông báo có mã sự kiện khác nhau vẫn có thể nói về cùng thay đổi. Kiểm tra cả khi hai lần chạy chồng thời gian.

## Cách đối chiếu

Khi mã thay đổi, so tài liệu với phần vừa sửa, dựng thử trang rồi gửi bản chênh lệch để duyệt. Nếu không có sai lệch, kết thúc mà không tạo thêm yêu cầu sửa.

## Nguồn phương pháp

[V25 · Claude · 08:40](https://www.youtube.com/watch?v=eSP7PLTXNy8&t=520s) · [V25 · Claude · 08:57](https://www.youtube.com/watch?v=eSP7PLTXNy8&t=537s) · [V25 · Claude · 12:10](https://www.youtube.com/watch?v=eSP7PLTXNy8&t=730s) · [V25 · Claude · 13:19](https://www.youtube.com/watch?v=eSP7PLTXNy8&t=799s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.

## Khi đổi từ kiểm tra định kỳ sang nhận sự kiện

1. Hỏi xem đến hạn mà không có dữ liệu mới thì vẫn cần kết quả nào. Giữ lịch cho báo cáo phải có đúng giờ. Nếu chỉ chờ thay đổi, thử lọc ngay tại nguồn theo loại sự kiện, đối tượng và phiên bản mà nguồn cung cấp. Nếu nguồn thiếu tín hiệu, cần bước đối chiếu theo hạn xử lý.
2. Chốt mốc chuyển và danh sách việc phải xử lý từ nguồn có thẩm quyền. Kiểm cả việc tồn trước mốc, sự kiện đến muộn, lượt gửi lại và phiên bản mới của cùng đối tượng. Thiếu quyền đọc hoặc thiếu dữ liệu để phân loại thì ghi rõ và giữ lại để đối chiếu. Chỉ bỏ qua khi xác định được lý do.
3. Đếm riêng số lần kiểm tra nguồn, số sự kiện nhận, lượt khởi chạy, lần gọi mô hình và kết quả theo khóa. So cùng khoảng thời gian và cùng việc phải hoàn thành. Tính phần trăm giảm token từ tổng token trước và sau, kể cả bước phân loại và thử lại. Thiếu số liệu hoặc mốc trước bằng 0 thì ghi chưa xác định.

[Lauren Tan](https://x.com/poteto/status/2116580481236115933) khuyên lọc trước khi chạy. [Tài liệu Grok Bot](https://docs.grok.com/grok-bot/routine-triggers) nêu giới hạn chỉ nhận hoạt động mới. [Ví dụ tiếp nhận thư nhân sự](https://x.com/bot/status/2127825511091179534) do đội Grok Bot công bố, chưa có số token gốc để tính lại. Cách thử theo khóa bên trên là đề xuất áp dụng cục bộ.
