# QT09 · Bảo toàn hành vi · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-09-giu-hanh-vi để ghi nhận kết quả lọc lịch hẹn theo giờ cố định trước khi tách hàm.
~~~

## Tình huống và đầu vào

- **Chức năng cần giữ**  Lọc lịch hẹn sắp tới
- **Bộ dữ liệu và môi trường cố định**  Đồng hồ cố định lúc 09 giờ ngày 15/12, cùng múi giờ
- **Phần có thể thay đổi**  Tách hàm lọc khỏi giao diện, giữ quy tắc từ hiện tại trở đi

## Đầu ra minh họa

Với lịch 08:59, 09:00 và 09:01, cả hai bản phải chỉ hiện 09:00 và 09:01, đúng thứ tự.

## Ca phân biệt

Nếu bản mới dùng điều kiện lớn hơn thay cho lớn hơn hoặc bằng, lịch 09:00 biến mất và test phải trượt.
