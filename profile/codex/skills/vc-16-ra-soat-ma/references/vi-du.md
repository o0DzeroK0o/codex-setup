# QT16 · Rà soát và nghiệm thu mã · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-16-ra-soat-ma để rà soát thay đổi cách tính tổng giỏ, đối chiếu với tiêu chí đã duyệt và báo các lỗi chặn nghiệm thu.
~~~

## Tình huống và đầu vào

- **Bản gốc và bản đề xuất**  Bản đề xuất chuyển sang làm tròn từng món
- **Tiêu chí bắt buộc và tình huống rủi ro**  Tổng hai món 1005 sau giảm phải là 1709, số lưu khớp màn hình
- **Quyền thử và người duyệt**  Được xem và thử trên bản sao, chủ sản phẩm duyệt

## Đầu ra minh họa

T1 cho 1710 thay vì 1709. Hàm tính làm tròn trước khi cộng. Đề nghị chuyển điểm làm tròn, thêm ca hai dòng rồi chạy lại thao tác đặt đơn.

## Ca phân biệt

Nếu test mới cũng bị đổi đáp án thành 1710, test đạt vẫn chưa giải quyết xung đột với đặc tả.

## Một assert có thể yếu đi

Thử 1710 trên hai điều kiện `total == 1709` và `total > 0`. Chỉ điều kiện cũ bắt được sai lệch. Log xanh trước khi đổi phép so sánh không chứng minh bản mới còn chặn lỗi. Ghi tệp test, vị trí cũ và kết quả thử với cùng dữ liệu.

## Cùng thân test nhưng không còn chạy

Trong lớp `Invoice(unittest.TestCase)`, cho `test_due` so 1710 với 1709. Bộ nạp chuẩn chạy một ca và ghi một thất bại. Chỉ bỏ lớp cơ sở hoặc thêm `Invoice.test_due = None` cuối tệp sẽ làm số ca chạy về 0. Đối chứng đổi khoảng trắng vẫn phải chạy và thất bại như cũ. Chỉ thử trên dữ liệu tổng hợp. Khi chỉ dịch ví dụ này, giữ nguyên tệp và bỏ qua lệnh rà mã.
