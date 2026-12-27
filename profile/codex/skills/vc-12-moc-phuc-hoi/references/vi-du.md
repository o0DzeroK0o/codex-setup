# QT12 · Mốc phục hồi · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-12-moc-phuc-hoi để lập cách lưu riêng thay đổi hàm tính giá và thử phục hồi trên bản sao mà vẫn giữ phần sửa giao diện có sẵn.
~~~

## Tình huống và đầu vào

- **Danh sách thay đổi**  Sửa hàm tính giá rồi cập nhật giao diện
- **Mốc gốc và phần việc có sẵn**  Có bản sửa màu nút của người khác trong cùng dự án
- **Kiểm tra và quyền lưu mốc**  Được lưu bản vá riêng, chưa được tạo commit

## Đầu ra minh họa

M1 lưu bản vá hàm tính giá sau khi test đạt. M2 sửa giao diện. Nếu M2 hỏng, thử quay về M1 trên bản sao và kiểm tra màu nút vẫn giữ nguyên.

## Ca phân biệt

Khôi phục tệp không thu hồi một yêu cầu đặt đơn đã gửi. Đối soát mã đơn trước khi thử lại.
