# QT15 · Đối chiếu dữ liệu lưu · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-15-doi-chieu-du-lieu để kiểm tra huy hiệu giỏ hàng, tổng số đơn vị và trạng thái sau khi mở lại cùng giỏ.
~~~

## Tình huống và đầu vào

- **Ý nghĩa chỉ số trên màn hình**  Huy hiệu đếm đơn vị hàng, danh sách đếm dòng
- **Nguồn đối chiếu và dữ liệu mẫu**  Hai dòng A×2, B×1, bộ đếm và dữ liệu đã lưu
- **Hành động thay đổi và cách mở lại**  Tải lại cùng giỏ, xóa toàn bộ dòng A

## Đầu ra minh họa

Trước khi xóa, hai dòng hàng và huy hiệu 3 là đúng. Xóa A còn một dòng B×1, huy hiệu 1. Tải lại vẫn còn B×1.

## Ca phân biệt

Nếu nhãn máy đọc được là 3 nhưng chữ trên màn hình là 2, phần giao diện chưa đạt dù dữ liệu gốc đúng.

## Ca thử bổ sung

Cùng tổng 1.000, chỉ giỏ có một loại đủ 1.000 mới khóa thêm loại đó. Nếu tổng đúng mà nút khóa sai, ghi lỗi ở quy tắc trạng thái. Không kết luận dữ liệu mất khi chỉ có thông báo hiển thị sai.
