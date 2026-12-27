# QT04 · Chia theo hành vi · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-04-chia-viec để chia tính năng áp mã giảm giá thành từng phần có thể thử từ giao diện đến dữ liệu.
~~~

## Tình huống và đầu vào

- **Đặc tả và ca thử**  Xem giá sau giảm, từ chối mã hết hạn, lưu đơn
- **Thành phần và phụ thuộc**  Biểu mẫu, API tính giá, cơ sở dữ liệu
- **Ưu tiên và giới hạn**  Làm trước phần xem giá, chỉ dùng dữ liệu thử

## Đầu ra minh họa

P1 nhập mã hợp lệ, thấy 17,09. P2 nhập mã hết hạn từ giỏ ban đầu, thấy 20,10 và lý do. P3 đặt đơn với mã hợp lệ, đọc lại thấy 17,09.

## Ca phân biệt

Nếu P1 chưa thống nhất đơn vị tiền giữa API và giao diện, giữ P3 ở trạng thái chờ.
