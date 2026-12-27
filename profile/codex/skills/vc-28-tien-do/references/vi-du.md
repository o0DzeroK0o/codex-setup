# QT28 · Tiến độ nhiều phiên · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-28-tien-do để lập bảng tiến độ qua các chặng đặc tả, xem giá, lưu đơn và rà soát, chỉ ra việc có thể làm ngay.
~~~

## Tình huống và đầu vào

- **Các chặng và phụ thuộc**  Đặc tả, xem giá, lưu đơn và rà soát
- **Vị trí lưu trạng thái, phiên bản và quyền**  Bảng tiến độ nội bộ có mã công việc, phiên bản và bằng chứng
- **Tiêu chí hoàn thành và giới hạn mỗi chặng**  Mỗi chặng cần một ca đạt và một ca biên, dừng khi hết thời gian

## Đầu ra minh họa

P1 đã duyệt 1709, P2 màn hình hiện đúng 1709. P3 đang chờ môi trường lưu đơn. Có thể rà soát giao diện, chưa nghiệm thu toàn bộ.

## Ca phân biệt

Nếu phiên mới chỉ thấy dòng “đã làm P3” mà thiếu mã đơn hoặc kết quả đọc lại, đưa P3 về chờ xác minh.
