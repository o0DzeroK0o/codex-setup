# QT11 · Chẩn đoán và sửa lỗi · Hướng dẫn áp dụng

## Gỡ lỗi bằng giả thuyết và bằng chứng

Mô tả điều kiện ban đầu, thao tác, kết quả mong đợi và kết quả thực tế. Đặt giả thuyết, thu nhật ký đúng vị trí rồi tái hiện lỗi. Dùng dữ liệu lúc chạy để thu hẹp nguyên nhân trước khi sửa.

## Quyết định trong trường hợp dễ nhầm

Đổi một yếu tố trong mỗi lần thử. Nếu lỗi gián đoạn, ghi số lần tái hiện trên tổng số lần thử trước và sau chỉnh sửa. Một lượt thành công chưa đủ kết luận đã hết lỗi ngẫu nhiên.

## Cách đối chiếu

Nếu huy hiệu giỏ hàng sai, đối chiếu số dòng, tổng số lượng và giá trị thực tế trên giao diện. Xóa log tạm, thêm test hồi quy rồi chạy lại thao tác ban đầu.

## Bổ sung sau thực hành · 15/12/2026

So một đầu vào hợp lệ ở dạng chuẩn với biến thể thường gặp và một mã không tồn tại. Xác nhận đúng kết quả duy nhất và lệnh gắn với kết quả đó. Chỉ chuẩn hóa phần có quy tắc xác định để tránh biến mã sai thành mã hợp lệ.

## Nguồn phương pháp

[V09 · leerob · 15:43](https://www.youtube.com/watch?v=kF2WQgk1LtY&t=943s) · [V09 · leerob · 16:00](https://www.youtube.com/watch?v=kF2WQgk1LtY&t=960s) · [V15 · codebasics · 21:35](https://www.youtube.com/watch?v=5tvsM6l7TiU&t=1295s) · [V06 · Missing Semester · 11:15](https://www.youtube.com/watch?v=sTdz6PZoAnw&t=675s) · [V06 · Missing Semester · 29:01](https://www.youtube.com/watch?v=sTdz6PZoAnw&t=1741s) · [V17 · Matt Pocock · 03:22](https://www.youtube.com/watch?v=hYZdIwFIy-c&t=202s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.
