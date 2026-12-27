# QT14 · Kiểm thử trình duyệt · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-14-test-trinh-duyet để kiểm tra giỏ hàng qua trình duyệt khi thêm A, A, B, tải lại và xóa dòng A.
~~~

## Tình huống và đầu vào

- **Điểm vào và trạng thái đầu**  Trang giỏ hàng thử, dữ liệu trống
- **Thao tác, kết quả và ca biên**  Thêm A hai lần và B một lần, tải lại, xóa A
- **Công cụ và môi trường thử**  Trình duyệt cục bộ được phép tự động hóa, mỗi lượt dùng dữ liệu riêng

## Đầu ra minh họa

Bấm Thêm A, Thêm A, Thêm B. Đợi bộ đếm lần lượt 1, 2, 3. Tải lại phải thấy 3. Xóa dòng A phải thấy 1.

## Ca phân biệt

Nếu nút đổi nhãn nhưng vẫn thao tác đúng, cập nhật cách định vị sau khi xác minh. Giữ nguyên đáp án 3.

## Thử trực tiếp trong trình duyệt

Mở [trang giỏ hàng](../assets/gio-hang.html) bằng hồ sơ thử riêng. Chọn chế độ rồi xóa dữ liệu thử trước mỗi ca. Quan sát kết quả trước khi đọc đáp án. Chạy lại ở cả hai chế độ.

| Thao tác | Trước sửa | Sau sửa |
| --- | --- | --- |
| Thêm A, A, B | 1 → 1 → 2 | 1 → 2 → 3 |
| Tải lại cùng giỏ, sau đó xóa dòng A | 2 → 1 | 3 → 1 |
| Giỏ mới, thêm A và B, áp OK15 | 17,10 | 17,09 |
| Đổi sang OLD | 20,10 và lý do từ chối | 20,10 và lý do từ chối |

Nếu trình duyệt chặn lưu trữ cục bộ, đánh dấu bước tải lại là chưa thử. Bài kiểm tra này không xác nhận dữ liệu đã ghi lên máy chủ.

## Ca thử bổ sung

Chọn chế độ Sau sửa, khởi tạo 999 A và 0 B. Thêm B chưa được báo đủ A. Thêm A phải báo đủ 1.000 A và khóa riêng nút thêm A. Thêm B, chọn OLD, tải lại. Số lượng phải là 1.002, hai cảnh báo cùng hiển thị. Xóa A thì còn 2 B và có thể thêm A trở lại.
