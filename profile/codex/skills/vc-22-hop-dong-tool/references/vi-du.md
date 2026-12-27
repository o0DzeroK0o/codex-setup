# QT22 · Hợp đồng công cụ · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-22-hop-dong-tool để đặc tả công cụ đọc tài liệu với thư mục gốc cố định và kết quả phân biệt tệp thiếu, rỗng, quá dài.
~~~

## Tình huống và đầu vào

- **Thao tác cần cung cấp**  Đọc văn bản trong tài liệu thử
- **Tham số và phạm vi cố định**  Đầu vào là tên tệp tương đối, thư mục gốc do chương trình đặt
- **Định dạng trả về và giới hạn**  Tối đa 2.000 ký tự, có trạng thái và cờ còn dữ liệu

## Đầu ra minh họa

read_doc nhận {"path":"guide.md"}. Với tệp rỗng, trả {"status":"ok","text":"","truncated":false}. Tệp thiếu trả {"status":"missing"}.

## Ca phân biệt

Một tệp 2.300 ký tự chỉ trả tối đa 2.000 ký tự và truncated=true. Không kết luận 300 ký tự còn lại không có nội dung liên quan.
