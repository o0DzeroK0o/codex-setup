# QT05 · Khảo sát luồng mã · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-05-khao-sat-ma để lần theo nút thêm hàng tới bộ đếm và chỉ ra nơi cần kiểm tra trước khi sửa.
~~~

## Tình huống và đầu vào

- **Điểm vào và triệu chứng**  Nút thêm sản phẩm, con số ở góc giỏ hàng
- **Phiên bản, quyền đọc và dữ liệu thử**  Bản thử giỏ hàng, cho phép đọc và thử cục bộ
- **Quan sát cần giải thích**  Thêm A, A, B nhưng thấy 2 thay vì 3

## Đầu ra minh họa

Thêm hàng → hai dòng A×2, B×1 → tổng số lượng 3 → bộ đếm hiển thị 2. Kiểm tra biểu thức tính số trên huy hiệu trước.

## Ca phân biệt

Nếu dữ liệu đọc lại chỉ chứa A×1 và B×1, quay về bước ghi hoặc đồng bộ trước khi sửa phần hiển thị.
