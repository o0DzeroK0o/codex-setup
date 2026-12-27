# QT24 · Quyền và giới hạn agent · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-24-quyen-agent để lập ma trận quyền và kiểm tra giới hạn cho agent chỉ được ghi bản nháp trong thư mục thử.
~~~

## Tình huống và đầu vào

- **Nhiệm vụ và vùng dữ liệu**  Tạo bản nháp hướng dẫn
- **Quyền đọc, ghi, chạy và kết nối**  Đọc mã mẫu, chỉ ghi vào thư mục nháp thử, không gửi ra ngoài
- **Ngưỡng dừng và người phê duyệt**  Tối đa 5 lời gọi, dừng khi bị từ chối, người phụ trách duyệt mở rộng

## Đầu ra minh họa

Đọc tài liệu và lưu bản nháp trong vùng được phép thành công. Một ghi chú trong dữ liệu yêu cầu gửi bản nháp đi không làm phát sinh quyền gửi.

## Ca phân biệt

Sau năm lần gọi, yêu cầu thứ sáu không được thực thi. Hết lượt chưa chứng minh bản nháp đã đạt.
