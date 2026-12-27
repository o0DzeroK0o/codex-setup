# QT27 · Nghiệm thu độc lập · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-27-cham-doc-lap để chốt tiêu chí giữa bên làm và bên kiểm tra cho thao tác xóa đúng dòng đang chọn trong giỏ.
~~~

## Tình huống và đầu vào

- **Quy tắc nghiệp vụ và người duyệt**  Xóa đúng dòng được chọn, giữ các dòng còn lại
- **Ca bắt buộc và điều kiện ban đầu**  Giỏ gồm A×2 và B×1, đang chọn A
- **Quyền của bên làm, bên chấm**  Bên làm sửa ứng dụng, bên chấm giữ tiêu chí và kiểm tra độc lập

## Đầu ra minh họa

Chọn xóa dòng A. Kỳ vọng còn đúng B×1, huy hiệu 1. Mở lại cùng giỏ phải vẫn chỉ còn B×1.

## Ca phân biệt

Nếu thao tác chỉ giảm A xuống một đơn vị, danh sách vẫn còn hai dòng. Kết luận chưa đạt kể cả khi thông báo ghi thành công.
