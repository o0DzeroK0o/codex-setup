# QT21 · Vòng lặp agent · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-21-vong-lap-agent để thiết kế vòng lặp agent chỉ đọc để tìm hàm tính tổng với tối đa bốn lần gọi công cụ.
~~~

## Tình huống và đầu vào

- **Mục tiêu và cách chấm độc lập**  Tìm nơi tính tổng để trả mã tệp và tên hàm
- **Công cụ và dữ liệu khởi tạo**  Liệt kê và đọc trong dự án mẫu, chỉ đọc
- **Giới hạn gọi, thời gian và chi phí**  Tối đa 4 lượt gọi trong 30 giây, không ghi tệp

## Đầu ra minh họa

Lượt 1 liệt kê tệp, lượt 2 đọc mô-đun giỏ hàng, lượt 3 đọc nơi gọi. Chỉ chấp nhận tên hàm khi có thể đối chiếu trong tệp đã chỉ.

## Ca phân biệt

Mô hình trả “xong” ở lượt 2 nhưng thiếu tên hàm. Ghi kết thúc theo mô hình và nghiệm thu chưa đạt.
