# QT20 · Tác vụ theo lịch · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-20-tac-vu-dinh-ky để thiết kế tác vụ đề xuất cập nhật tài liệu sau thay đổi API và thử trường hợp sự kiện đến hai lần.
~~~

## Tình huống và đầu vào

- **Lịch hoặc sự kiện**  Mã API được hợp nhất vào nhánh chính
- **Dữ liệu đầu vào và khóa nhận diện**  Mã thay đổi R42 và phiên bản tài liệu
- **Quyền, mức thử lại và người duyệt**  Chỉ tạo bản nháp cục bộ, thử lại lỗi đọc một lần, nhóm tài liệu duyệt

## Đầu ra minh họa

R42 đổi tham số bắt buộc làm ví dụ cũ hỏng. Tạo một bản nháp thay ví dụ, dựng thử rồi ghi sẵn sàng duyệt. R42 gửi lại không tạo bản thứ hai.

## Ca phân biệt

Thay đổi chỉ sửa chú thích hoặc do chính tác vụ sinh ra phải kết thúc mà không khởi động vòng mới.
