# QT25 · Phân công agent · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-25-phan-cong để đánh giá nên xử lý lỗi giỏ hàng tuần tự hay chia phần khảo sát đọc và ghi cho các vai trò riêng.
~~~

## Tình huống và đầu vào

- **Mục tiêu và thời hạn**  Điều tra giỏ hàng sai số lượng
- **Các phần việc và phụ thuộc**  Tìm nơi ghi, nơi đọc và lớp hiển thị trước khi sửa
- **Quyền, ngân sách và người tích hợp**  Cho phép khảo sát độc lập, một người chịu trách nhiệm tích hợp

## Đầu ra minh họa

Một bên đọc luồng ghi, một bên tìm nơi tính huy hiệu. Mỗi bên trả tên hàm, dữ liệu quan sát và một giả thuyết. Một người chọn lớp cần sửa.

## Ca phân biệt

Nếu cả hai bên cùng phải sửa hàm tổng hợp, giao hàm đó cho một bên. Bên kia có thể thiết kế phép thử độc lập.

## Ca mới · Trả việc có giới hạn

Kế hoạch [nhảy bị hụt](../assets/plan.json) gồm trace → patch → audit. Đầu mối lead kiểm ca T1 và đối chứng T2. Nếu R1 kích hoạt hai lần, người chấm trả cho lead mã T1, kỳ vọng một lần, thực tế hai lần, vị trí dấu vết và yêu cầu giữ T2. Lead ghi builder là người cần sửa. Khi có quyền và còn đủ ngân sách, thêm fix2 sau audit rồi retest sau fix2, giữ tiêu chí T1 và T2. Không nối audit ngược lại patch.

Ví dụ dự toán gốc 1 + 3 + 2 = 6 lượt. Thêm hai việc mới có trần 3 và 2 nâng tổng kế hoạch từ đầu lên 11. Nếu lập kế hoạch tiếp từ trạng thái hiện tại, chỉ tính phần còn lại theo số đo mới. Không tự nâng trần. Khi thiếu số đo, trả việc đang mở và nêu điều cần xác minh.
