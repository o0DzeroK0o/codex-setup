# QT13 · Xác minh nguồn trả lời · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-13-xac-minh-nguon để kiểm tra chatbot có dùng dữ liệu hồ sơ mới và phản hồi thế nào khi hồ sơ không có đáp án.
~~~

## Tình huống và đầu vào

- **Nguồn dữ liệu được phép**  Hồ sơ dự án thử vừa cập nhật mã MÂY-47
- **Câu có đáp án và câu ngoài phạm vi**  Hỏi mã dự án và hỏi doanh thu chưa công bố
- **Dấu vết truy cập được**  Nhật ký đã che nội dung riêng, mã yêu cầu, thông tin bộ nhớ đệm

## Đầu ra minh họa

Trả MÂY-47, sau cập nhật trả MÂY-48. Với doanh thu, báo hồ sơ chưa cung cấp. Có thể đánh giá nội dung đạt trong phạm vi hai câu.

## Ca phân biệt

Câu trả lời đúng nhưng được phục vụ từ bộ nhớ đệm chưa chứng minh có lượt gọi mô hình mới.

## Ca thử bổ sung

Đoạn 03:53–04:41 của V21 trong bộ 30 video hỗ trợ việc tạo bản bàn giao gọn có vị trí mã. Loại khẳng định rút ngắn thời gian một tỷ lệ cụ thể vì đoạn này không đưa ra phép đo đó. Chuyển phần có bằng chứng cho QT08.

## Hai mốc so sánh trong cùng một video

Reel 200Lab 1798024131665199, 01:00–01:05. Với clip 6 giây trên RTX 5060, không làm mờ chuyển động, seek2mp4 mất 0,90 giây. Playwright dùng JPEG q90 mất 4,52 giây và PNG mất 14,06 giây. Báo riêng 5,02 lần so với JPEG và 15,62 lần so với PNG. Bác bỏ nhận định “nhanh hơn JPEG 16 lần”. Nếu chỉ biết thời lượng clip, chưa thể tính mức tăng so với Playwright.
