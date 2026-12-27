# QT31 · Thiết kế thang chấm · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-31-thang-cham để xây thang chấm thông báo mã hết hạn trên thiết bị di động và giữ điều kiện bắt buộc về số tiền.
~~~

## Tình huống và đầu vào

- **Kết quả phải đạt**  Trang thanh toán tính đúng và giữ tổng khi tải lại
- **Tiêu chí định tính và thang điểm**  Khả năng đọc thông báo trên di động, thang 0–2
- **Mẫu đã phân xử và người quyết định**  Hai người chấm độc lập trên cùng ảnh và thao tác, chủ sản phẩm xử lý bất đồng

## Đầu ra minh họa

Thông báo mã hết hạn được 0 nếu bị che, 1 nếu đọc được nhưng thiếu lý do, 2 nếu nêu rõ lý do và số tiền giữ nguyên. Tổng tiền vẫn phải được kiểm tra riêng.

## Ca phân biệt

Giao diện đạt 2 điểm nhưng lưu 1710 thay vì 1709 thì kết luận chức năng chưa đạt.

## Ca thử bổ sung

Trong 14 lần tìm kiếm, 10 lần đúng nhưng hai biến thể bắt buộc đều sai trên cả hai kích thước. Kết luận nhiệm vụ chưa đạt. Kết quả lặp sau sửa trên chính các ca này là hồi quy, chưa chứng minh khả năng tổng quát.
