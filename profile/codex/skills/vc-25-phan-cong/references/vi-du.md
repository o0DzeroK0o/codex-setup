# QT25 · Phân công agent · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-25-phan-cong để đánh giá nên xử lý lỗi giỏ hàng tuần tự hay chia phần khảo sát đọc và ghi cho các vai trò riêng.
~~~

## Tình huống và đầu vào

- **Mục tiêu và thời hạn**  Điều tra giỏ hàng sai số lượng
- **Các phần việc và phụ thuộc**  Tìm nơi ghi, nơi đọc và lớp hiển thị trước khi sửa
- **Quyền, ngân sách và người tích hợp**  Cho phép khảo sát độc lập, một người chịu trách nhiệm tích hợp

## Đầu ra minh họa

Một bên đọc luồng ghi, một bên tìm nơi tính huy hiệu. Mỗi bên trả tên hàm, dữ liệu quan sát và một giả thuyết. Một người chọn lớp cần sửa.

## Ca phân biệt

Nếu cả hai bên cùng phải sửa hàm tổng hợp, giao hàm đó cho một bên. Bên kia có thể thiết kế phép thử độc lập.
