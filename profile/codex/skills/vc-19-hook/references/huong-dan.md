# QT19 · Hook theo sự kiện · Hướng dẫn áp dụng

## Dùng hook cho thao tác có điều kiện rõ

Hook liên kết sự kiện với lệnh, chẳng hạn chạy trình định dạng sau khi sửa tệp. Chọn đúng lúc kích hoạt và đúng phạm vi tệp. Kết quả hook cần cho biết đã chạy hay thất bại, đặc biệt nếu đó là bước kiểm tra bắt buộc.

## Quyết định trong trường hợp dễ nhầm

Tách số sự kiện nhận được khỏi số lần lệnh chạy. Nếu có hai lần lưu hợp lệ liên tiếp với nội dung khác nhau, cơ chế chống lặp vẫn phải xử lý thay đổi thứ hai.

## Cách đối chiếu

Thử trong thư mục mẫu với tệp hợp lệ, tệp sai định dạng và tệp ngoài phạm vi. Kiểm tra lệnh có tự kích hoạt lặp vô hạn hay không.

## Nguồn phương pháp

[V05 · Timi · 21:18](https://www.youtube.com/watch?v=8WE8fxVWjXk&t=1278s) · [V22 · Visual Studio Code · 22:50](https://www.youtube.com/watch?v=9PUt81AjfmA&t=1370s) · [V24 · AI Engineer · 47:56](https://www.youtube.com/watch?v=FwiS44-xyYw&t=2876s) · [V03 · Thanh Trần - 5 Phút AI · 1:38:27](https://www.youtube.com/watch?v=g-ZtK5u-iiw&t=5907s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.
