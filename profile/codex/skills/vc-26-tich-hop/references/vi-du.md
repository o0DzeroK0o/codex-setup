# QT26 · Tích hợp thay đổi · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-26-tich-hop để đối chiếu hai nhánh API và giao diện theo hợp đồng lineCount, unitCount và thử bản ghép trên giỏ A, A, B.
~~~

## Tình huống và đầu vào

- **Phiên bản gốc và phạm vi tệp**  Hai bên cùng xuất phát từ bản giỏ hàng đã duyệt
- **Hợp đồng dữ liệu và lỗi**  lineCount là số dòng, unitCount là tổng đơn vị
- **Cách tách vùng làm việc, ghép và kiểm tra**  Hai thư mục làm việc riêng khi được phép, người tích hợp chạy lại giỏ A, A, B

## Đầu ra minh họa

Phản hồi {"lineCount":2,"unitCount":3} làm danh sách hiện hai dòng và huy hiệu hiện 3. Sau khi xóa A, cả hai trường còn 1.

## Ca phân biệt

Nếu dịch vụ trả unitCount còn giao diện đọc quantity, nhánh riêng có thể đạt với dữ liệu giả. Bản ghép phải phát hiện lệch này.
