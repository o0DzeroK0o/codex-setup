# QT32 · Đo hiệu quả agent · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-32-danh-gia để tính các chỉ số trên nhật ký đánh giá, kiểm tra bài bắt buộc và đề xuất giữ, đổi hay thử thêm.
~~~

## Tình huống và đầu vào

- **Cấu hình và điều kiện giữ nguyên**  A, B, C cùng đề, cùng quyền, cùng phiên bản gốc
- **Bộ đề, số lượt, bài bắt buộc và trần chi phí**  4 bài × 3 lượt mỗi cấu hình, bài 04 phải đạt 3/3, trần 4 đơn vị mỗi lượt đạt
- **Nhật ký, chi phí và số liệu rà soát**  A đạt 3/3/2/0, B đạt 3/3/1/1, C đạt 3/3/3/0. Tổng phí 24, 30, 36. A có 8 nhận xét đúng trên 10, tìm 8 trong 16 lỗi

## Đầu ra minh họa

A và B đạt 8/12, ổn định 2/4, phí mỗi lượt đạt 3 và 3,75. C đạt 9/12, ổn định 3/4, phí 4. A có độ chính xác 80%, phát hiện 50% lỗi. Cả ba trượt điều kiện bài 04.

## Ca phân biệt

Nếu 0 trong 12 lượt đạt thì tỷ lệ bằng 0%, còn chi phí mỗi lượt đạt chưa xác định. Thiếu bản ghi một lượt khác với một lượt trượt.

Dùng [dữ liệu mẫu](../assets/vi-du.json) theo [hướng dẫn tính](huong-dan.md). Nếu xóa một lượt hoàn tất của bài 04 trong bản sao, phép tính phải dừng và báo thiếu lượt.

## Ca thử bổ sung

Với ba lượt đạt và trần 0,09, tổng 0,27 vừa đủ, còn 0,2700001 vượt trần. Cả hai cùng có thể hiển thị 0,09. Kiểm tra within_cap lần lượt là true và false, kể cả khi chuỗi hiển thị giống nhau.
