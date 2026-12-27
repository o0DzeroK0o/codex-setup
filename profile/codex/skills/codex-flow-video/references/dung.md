# Chọn cách dựng, giữ đúng nhịp lời

## Từ video mẫu đến bố cục mới

Video hướng dẫn Tool dùng khung dọc. Giây đầu cho thấy người nói với một câu hỏi ngắn và dòng đáp trên nền vàng. Quanh 9 giây, nửa trên chuyển sang sơ đồ sáng trên nền tối, nửa dưới giữ người nói. Khoảng 18 giây, bốn ô lộ dần. Khoảng 36–55 giây, một tờ ghi chú sáng được điền từng dòng, màu hồng chỉ đúng điều đang nói. Khoảng 64 giây trả về gương mặt. Khoảng 82 giây bảng quy trình trở lại trước đoạn kết trực diện.

Ứng dụng cho nội dung mới bằng 3 trạng thái **người nói → bảng giải thích và người nói → trở về người nói**. Giữ một đường tiếng liên tục. Để chữ ở ranh giới hai vùng khi chia đôi hoặc vùng ngực khi toàn màn hình. Đặt điểm nhấn vào thời điểm nói đến nó, chỉ vẽ sóng âm nếu bám tín hiệu thật. Không sao chép mặt, giọng, nhãn hay câu chữ của video mẫu.

## 10 cách dựng

| Kiểu | Cần có | Quy tắc biến ý thành hình |
|---|---|---|
| 01 Người nói tự nhiên | Video trực diện | Giữ màu da, thay cỡ khung nhẹ tại điểm cắt, phụ đề dẫn nhỏ và từ khóa lớn. |
| 02 Chữ sau người | Video và số liệu gốc | Cùng crop, cùng frame cho nền và lớp người. Đặt số giữa hai lớp, đối chiếu ảnh nguồn. |
| 03 Neon | Video có lời nhanh | Lõi gần trắng, quầng màu nhiều bán kính. Chọn một màu nhấn, nghỉ sau 2–4 lớp đồ họa. |
| 04 Thẻ tối giản | Video và ảnh giao diện | Người trong thẻ bo góc, sau đó cắt sang hai ô đối chiếu. Giữ nền thoáng, chữ ngắn. |
| 05 Cắt giấy | Giọng và kịch bản | Cắt theo đường viền vật, bỏ đệm alpha, thêm viền giấy mỏng, bóng mềm, nền giấy kẻ. |
| 06 Bản tin | Nguồn gốc có ngày | Trích đúng số, đơn vị, thời kỳ, đặt nguồn cạnh số. Chỉ phóng vào phần làm bằng chứng. |
| 07 Linh vật | Bộ biểu cảm được phép dùng | Chuyển mắt theo điểm chú ý, đổi biểu cảm sau sự kiện, cùng nhân vật suốt phim. |
| 08 Người que | Ý cần giải thích | Nét bút nối dần đúng nhịp, phân vai bằng đạo cụ, đặt chân tại điểm tì. |
| 09 Nhân vật tròn | Lời về cảm xúc | Dáng co trước khi bật, trọng tâm rơi xuống khi tiếp đất. Đổi màu theo chuyển biến. |
| 10 Tài liệu | Tư liệu và quyền sử dụng | Dựng theo chương, lưu nguồn từng cảnh và mốc chương. Ghi rõ phần tái hiện. |

**Neon.** Đo vùng tóc từng đoạn. Khi không đủ chỗ sau đầu, chuyển chữ sang khoảng trống hoặc thẻ riêng. Chừa mép trên khoảng 9%, mép dưới 20% và cột nút bên phải trên video dọc, kiểm lại ở màn hình nhỏ. Thử zoom 1,00→1,025 trong 12 frame ở 30 fps, tâm gần mắt. Cảnh quay rung thì ổn định bằng điểm nền rồi mới tách lại người. So trước và sau, tránh chớp trắng. Cho từ đang đọc sáng dần, không hiện trước câu trả lời.

**Cắt giấy.** Mỗi câu là một nhịp, chọn một nhãn neo và một cụm bút dạ xuất hiện tại từ khóa. Mốc trong cảnh bằng `round(từ_bắt_đầu × fps) - frame_đầu_cảnh`. So viền trên nền sáng và tối. Luân phiên kéo, đóng dấu, lật, xé. Thêm độ trễ, chuyển động dư và tiếng giấy riêng tùy lực. Giữ phụ đề đầy đủ trong SRT nếu cần, tránh tranh với từ nhấn.

## Từ video quay đến bản sửa được

1. Lập danh sách đoạn giữ sau khi nghe, so các lần nói lại và ưu tiên lượt hoàn chỉnh cuối. Cắt hình và tiếng chung một lần. Giữ khoảng thở có nghĩa. Lấy lại mốc từ trên bản đã cắt, dùng Whisper tiếng Việt nếu có. So tên riêng, số và câu khó nghe. Lưu SRT theo cụm đọc, có thể chia 1–4 từ cho chữ động.
2. Khi có **Tiệm edit nhỏ** do người dùng cung cấp, đọc định dạng bản cài, lưu bản sao dự án trước khi sửa. Chờ lưu xong thao tác tay. Với bản mẫu, `du-an/<slug>/du-lieu.json` chứa `muc` từ dưới lên, media tương đối từ `public/`, 30 fps. Mỗi khối có id riêng, loai, from, durationInFrames. Dời cả nhóm lienKet sau điểm cắt, tăng trimBefore cho phần còn lại và tính lại doDai bằng điểm cuối xa nhất. Mốc từ trong PhuDe tính từ đầu khối. Xem lại trên timeline.
3. Với **Remotion sang CapCut**, giữ composition mặc định all, tách base, chữ sau người, person alpha, scenes, captions, outro và từng lớp tiếng. Cùng một chuyển đổi cho người và nền. Xuất chữ với thời gian, tâm, kích thước, phông và màu riêng. Khi có bộ chuyển đã kiểm, đối chiếu layer, cc và CAPCUT theo phiên bản của nó. Tạo dự án mới, không đè dự án thật hoặc tự đóng phiên đang sửa. Mở lại, kiểm media, gõ sửa một ô chữ thử và so khung với bản gốc. Thiếu bộ chuyển thì giao các lớp, WAV và SRT, ghi rõ chưa có dự án CapCut.

Tổng hợp từ video mẫu, tài liệu 10 kiểu dựng, Vox, Neon, Tiệm edit nhỏ và Remotion sang CapCut của Non-tech làm AI (@nontechlamai). Các bộ chuyển đổi và ứng dụng bên ngoài không được đóng gói kèm.
