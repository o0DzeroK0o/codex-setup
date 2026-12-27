# Ghép và nghiệm thu tại máy

Dùng Python 3.10+, FFmpeg có libx264, AAC và FFprobe trong PATH. Kiểm `ffmpeg -version`, `ffprobe -version`. Chạy tại thư mục skill hoặc thay bằng đường dẫn tuyệt đối. Mọi tệp nguồn phải là media cục bộ tin cậy.

Tự tạo `timeline.json` bên cạnh thư mục clips. Ví dụ hai clip 6 giây cho 9 giây thành phẩm.

```json
{
  "size": [1080, 1920], "fps": 30,
  "shots": [
    {"file":"clips/S01.mp4", "speaker":"Lan"},
    {"file":"clips/S02.mp4", "start":0, "end":6, "speed":2}
  ]
}
```

`python scripts/finish.py timeline.json phim-v1.mp4`

- Các mốc tính bằng giây trên clip nguồn, khoảng [start,end). Bỏ end để lấy đến cuối. Hệ số 0,5–2 áp dụng cho cả hình và tiếng. Shot có speaker giữ 1x và cần audio. Tệp thiếu tiếng được ghép với khoảng lặng nếu không có thoại. Dùng `"mute":true` cho cảnh cần bỏ tiếng hiện trường. Bộ ghép giữ trọn hình, chèn biên đen nếu khác tỉ lệ. Muốn phủ kín thì dựng lại bố cục từ trước. Với nguồn fps thấp, chuyển fps chỉ đổi lịch phát.
- Cộng dồn thời lượng các cảnh đã chỉnh tốc độ rồi làm tròn vị trí điểm cắt về frame gần nhất. Khi đặt phụ đề, cộng thời gian các cảnh trước với `(giây nguồn - start) / speed` trước khi nhân fps và làm tròn. Xem lại từng mốc sau khi cắt. So tốc độ thật và thời lượng dự kiến, đặc biệt các đoạn tua.
- Đây là bộ nối cắt thẳng. Khi cần thuyết minh, nhạc, chồng chữ hay chuyển cảnh, dựng thêm bằng timeline có nhiều lớp. Khóa lời trước, hạ nhạc lúc có câu, lùi âm đập để đỉnh trúng điểm chạm. Giữ đỉnh dưới ngưỡng vỡ, đo lại sau mã hóa. Đừng ghép thêm bản lồng tiếng lên chính lời đang phát.
- Mở MP4 mới, kiểm bằng `ffprobe -v error -show_streams -show_format -of json phim-v1.mp4`. Có audio stream chưa chứng minh đã có giọng. Nghe đối chiếu lời, vai, ngắt câu và tiếng nền. Dùng `ffmpeg -i phim-v1.mp4 -af volumedetect -f null -` để phát hiện im lặng và đỉnh âm.
- Rút ảnh bằng `ffmpeg -ss 1.5 -i phim-v1.mp4 -frames:v 1 -update 1 moc-1-5.png`, thay thời điểm theo từng shot. So với hình chuẩn, xem ở kích thước điện thoại. Ghi mốc lỗi và nguyên nhân, sửa một biến rồi đối chiếu trên cùng mốc. Giao bản xem trước riêng nếu người dùng cần duyệt.
