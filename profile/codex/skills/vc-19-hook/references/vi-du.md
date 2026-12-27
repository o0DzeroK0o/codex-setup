# QT19 · Hook theo sự kiện · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-19-hook để thiết kế thử nghiệm hook định dạng sau lưu cho tệp hợp lệ, tệp ngoài phạm vi và lệnh lỗi.
~~~

## Tình huống và đầu vào

- **Sự kiện và loại tệp**  Sau khi lưu tệp mã nguồn
- **Lệnh đã thử và nơi được phép ghi**  Bộ định dạng đã có, chỉ được sửa tệp trong thư mục nguồn thử
- **Cách báo lỗi và ngăn lặp**  Mỗi thay đổi chỉ xử lý một lần, báo mã lỗi

## Đầu ra minh họa

Lưu tệp mã nguồn sai thụt dòng tạo một lần định dạng. Lần ghi do bộ định dạng sinh ra không chạy lại. Lưu ảnh tạo 0 lần gọi.

## Ca phân biệt

Nếu lệnh trả lỗi nhưng giao diện báo thành công, việc tự động hóa chưa đạt dù tệp thử đầu tiên được sửa đúng.
