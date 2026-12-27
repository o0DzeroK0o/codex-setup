# QT09 · Bảo toàn hành vi · Hướng dẫn áp dụng

## Ghi nhận hành vi trước khi chỉnh cấu trúc

Khi cần bảo toàn chức năng cũ, viết characterization test để ghi nhận đầu ra hiện có trên dữ liệu đại diện. Kiểm tra với người phụ trách xem hành vi nào thực sự cần giữ. Một lỗi cũ cũng có thể bị test ghi nhận nhầm thành yêu cầu.

## Quyết định trong trường hợp dễ nhầm

Chỉ chuẩn hóa trường thực sự không liên quan như mã ngẫu nhiên. Nếu thứ tự, múi giờ hoặc dấu thập phân là một phần hợp đồng, giữ nguyên chúng trong phép so sánh.

## Cách đối chiếu

Cố định dữ liệu, đồng hồ hoặc mốc ngày trong bài test lịch hẹn. Tránh để kết quả đổi chỉ vì ngày chạy test đã thay đổi.

## Nguồn phương pháp

[V16 · freeCodeCamp.org · 53:05](https://www.youtube.com/watch?v=ajfQWhGQGLE&t=3185s) · [V16 · freeCodeCamp.org · 56:07](https://www.youtube.com/watch?v=ajfQWhGQGLE&t=3367s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.
