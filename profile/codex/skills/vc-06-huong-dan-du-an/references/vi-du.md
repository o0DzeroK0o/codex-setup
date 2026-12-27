# QT06 · Hướng dẫn dự án · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-06-huong-dan-du-an để đề xuất hướng dẫn kiểm tra liên kết cho thư mục tài liệu dựa trên lệnh có sẵn trong dự án.
~~~

## Tình huống và đầu vào

- **Công việc lặp lại**  Mỗi lần sửa tài liệu phải kiểm tra liên kết
- **Vị trí áp dụng và hướng dẫn hiện có**  Thư mục tài liệu có bộ kiểm tra nội bộ
- **Cách kiểm tra cùng quyền thay đổi**  Cho phép thử trên bản sao, chỉ đề xuất sửa hướng dẫn

## Đầu ra minh họa

Kiểm tra liên kết của thư mục tài liệu từ gốc dự án. Bản đúng không còn liên kết hỏng. Bản thử trỏ tới mục không tồn tại phải chỉ rõ tệp và mục lỗi.

## Ca phân biệt

Nếu bỏ một đích liên kết mà công cụ vẫn báo đạt, ghi thiếu phạm vi kiểm tra và chưa đưa lệnh đó thành tiêu chuẩn.

## Kiểm đường truy cập dữ liệu

Thư mục giao diện không được import trình điều khiển dữ liệu trực tiếp. Thử luật lint với một import bị cấm và một import qua lớp dịch vụ hợp lệ. Chạy tay đạt chỉ chứng minh luật phân biệt hai mẫu. Muốn ghi đã chạy tự động cần có sự kiện, đường dẫn khớp và kết quả. Không kết nối dữ liệu thật để kiểm ví dụ này.
