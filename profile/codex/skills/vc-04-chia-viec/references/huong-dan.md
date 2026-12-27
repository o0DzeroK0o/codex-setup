# QT04 · Chia theo hành vi · Hướng dẫn áp dụng

## Chia việc theo một hành vi xuyên suốt

Mỗi phần việc nên đi qua các lớp cần thiết để người dùng hoặc bài test quan sát được kết quả. Làm xong toàn bộ cơ sở dữ liệu rồi mới nối API và giao diện sẽ trì hoãn thời điểm phát hiện sai lệch giữa các lớp.

## Quyết định trong trường hợp dễ nhầm

Đánh dấu dữ liệu nào là giả lập. Nếu chỉ chứng minh được giao diện với phản hồi giả, thêm phép thử tích hợp riêng trước khi dựa vào kết quả của dịch vụ.

## Cách đối chiếu

Lát đầu xử lý một mã hợp lệ từ ô nhập đến tổng tiền. Lát sau xử lý mã hết hạn. Mỗi lát có một cách chạy và một kết quả mong đợi.

## Nguồn phương pháp

[V13 · AI Engineer · 43:21](https://www.youtube.com/watch?v=-QFHIoCo-Ko&t=2601s) · [V13 · AI Engineer · 45:09](https://www.youtube.com/watch?v=-QFHIoCo-Ko&t=2709s) · [V09 · leerob · 07:19](https://www.youtube.com/watch?v=kF2WQgk1LtY&t=439s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.
