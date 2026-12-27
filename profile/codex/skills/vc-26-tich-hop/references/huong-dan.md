# QT26 · Tích hợp thay đổi · Hướng dẫn áp dụng

## Tách thư mục làm việc và thống nhất giao diện

Git worktree cho phép sửa trên các thư mục và nhánh riêng. Tuy vậy, hai thay đổi vẫn có thể không tương thích. Ví dụ QuizLive cho thấy hai bên có thể đặt tên khác nhau cho cùng trạng thái phòng.

## Quyết định trong trường hợp dễ nhầm

Dùng chung dữ liệu kiểm thử cho cả hai bên. Thử phản hồi thiếu trường và phản hồi từ phiên bản cũ nếu ứng dụng cần tương thích. Ghi riêng bằng chứng trên bản ghép.

## Cách đối chiếu

Thống nhất cấu trúc dữ liệu, tên trạng thái, lỗi và tệp ai chịu trách nhiệm. Khi ghép các nhánh, chạy test tích hợp trên kết quả đã ghép.

## Nguồn phương pháp

[V03 · Thanh Trần - 5 Phút AI · 1:54:16](https://www.youtube.com/watch?v=g-ZtK5u-iiw&t=6856s) · [V03 · Thanh Trần - 5 Phút AI · 1:56:39](https://www.youtube.com/watch?v=g-ZtK5u-iiw&t=6999s) · [V05 · Timi · 34:52](https://www.youtube.com/watch?v=8WE8fxVWjXk&t=2092s) · [V13 · AI Engineer · 1:32:06](https://www.youtube.com/watch?v=-QFHIoCo-Ko&t=5526s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.
