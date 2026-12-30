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

## Cùng đầu ra nhưng khác số lượt xử lý

Khi chuyển sang nhận sự kiện, còn R41 chưa xử lý. Sau mốc chuyển có X9 ngoài phạm vi, R42 đến hai lần, R43 là phiên bản tiếp theo và R44 không đọc được. Báo cáo tuần W1 vẫn đến hạn.

Đối chiếu R41, xử lý R42 một lần, giữ R43 và tạo W1. Ghi lỗi R44 riêng để xử lý sau. Nếu lọc X9 và lượt lặp R42 bên trong hàm xử lý thì vẫn có bốn tệp nhưng hàm chạy sáu lần. Lọc trước khi gọi cho bốn lượt. Nếu bỏ hẳn lịch, W1 biến mất. Không có bộ đếm token thì chỉ báo số lượt.

Ca đối chứng khi đo chi phí gồm hai cấu hình giả định, cùng kết quả. 100 lượt × 10 token là 1.000 token. 10 lượt × 120 token là 1.200 token. Số lượt giảm 90% trong khi tổng token tăng 20%.
