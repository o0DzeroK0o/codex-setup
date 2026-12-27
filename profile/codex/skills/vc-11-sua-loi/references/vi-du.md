# QT11 · Chẩn đoán và sửa lỗi · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-11-sua-loi để điều tra lỗi huy hiệu giỏ hàng hiện 2 sau khi thêm A, A, B và kiểm tra lại sau khi tải trang.
~~~

## Tình huống và đầu vào

- **Triệu chứng và thao tác**  Huy hiệu hiện 2 sau khi thêm A, A, B
- **Dữ liệu ban đầu và kỳ vọng**  Giỏ trống, phải đếm tổng số đơn vị là 3
- **Quyền, môi trường và giới hạn thử**  Bản thử cục bộ, được đo và sửa bộ đếm

## Đầu ra minh họa

Trước sửa thấy 1, 1, 2. Dữ liệu có A×2, B×1. Sửa cách đếm số dòng thành tổng số lượng. Thử lại cần 1, 2, 3, tải lại vẫn 3, xóa A còn 1.

## Ca phân biệt

Nếu tải lại tự đổi từ 2 thành 3, kiểm tra thứ tự cập nhật giao diện. Đừng thay công thức chỉ dựa vào triệu chứng.

## Ca thử bổ sung

Trong thư viện, QT08, QT 08 và qt8 đều cần mở đúng $vc-08-tiep-tuc. QT80 phải cho danh sách rỗng. Chuyển qua QT15 rồi về QT08, kiểm tra nội dung lệnh đang soạn còn nguyên trong cùng phiên.
