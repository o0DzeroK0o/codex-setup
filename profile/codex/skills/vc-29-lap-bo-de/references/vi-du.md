# QT29 · Bộ đề từ lỗi cũ · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-29-lap-bo-de để lập bài đánh giá từ lỗi lệch 0,01 khi giảm giá, tách dữ liệu đề và đáp án của bên chấm.
~~~

## Tình huống và đầu vào

- **Lỗi hoặc yêu cầu cũ**  Khách báo thanh toán lệch một đơn vị nhỏ nhất
- **Phiên bản trước và sau sửa**  Bản trước sửa và bản đã duyệt
- **Hành vi chuẩn cùng cách tách bộ đề**  Tổng hai món cần 1709, tách bài cho hiệu chỉnh và bài giữ lại

## Đầu ra minh họa

Đề cho agent chỉ nói “Đơn hai mặt hàng giảm 15% bị lệch 0,01”. Bên chấm giữ dữ liệu 1005 + 1005, xác nhận bản lỗi 1710 và bản đúng 1709.

## Ca phân biệt

Nếu đề ghi sẵn tên hàm và cách đổi phép làm tròn dù người dùng ban đầu không biết, kết quả chỉ phản ánh bài đã được gợi ý.
