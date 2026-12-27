# QT07 · Chọn mã tham khảo · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-07-chon-mau để đối chiếu mẫu phân trang bằng số trang với API dùng con trỏ và nêu phần phải thay.
~~~

## Tình huống và đầu vào

- **Thay đổi cần làm**  Thêm phân trang vào danh sách đơn
- **Tệp hoặc thay đổi mẫu**  Danh sách sản phẩm đang phân trang theo số trang
- **Khác biệt phải giữ**  Danh sách đơn dùng con trỏ và có bộ lọc trạng thái

## Đầu ra minh họa

Dùng lại trạng thái đang tải và báo lỗi. Thay số trang bằng con trỏ dịch vụ trả về. Khi chuyển từ đơn mở sang đơn đã giao, tải lại từ đầu.

## Ca phân biệt

Nếu con trỏ của bộ lọc cũ còn xuất hiện trong yêu cầu mới, ví dụ đã được áp dụng sai.
