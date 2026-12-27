# Hợp đồng kết nối với Lemo-Opuscar

Đã đối chiếu bản thư viện `3a7132b` trong môi trường tạo bộ skill; đây là mốc tương thích, không phải yêu cầu người dùng phải hạ/nâng phiên bản.

## Tìm và dùng thư viện

Ưu tiên đường dẫn do người dùng hoặc môi trường khai báo, rồi `LEMO_OPUSCAR_HOME`, rồi `~/lemo-opuscar`. Xác minh có `AGENTS.md` và `core/render/`; không bịa đường dẫn. Trên máy ban đầu thư viện là `~/lemo-opuscar`, với junction `~/lemo-opuscar`.

Đọc nội dung setup trước khi chạy nếu thư viện có sửa đổi: một số bản setup cập nhật bằng fetch/reset. Không dùng setup để xóa thay đổi người dùng. Với việc chỉ soạn skill và thư viện đã có, đọc trực tiếp là đủ; cài dependency khi thực sự sản xuất. Khi cần cài, làm theo skill đã cài và quyền hiện tại; không đổi sandbox hay chính sách phê duyệt.

Trên Windows kiểm tra đường dẫn Python/FFmpeg thực và `.venv/Scripts/python.exe`. Không suy luận chưa cài từ việc terminal cũ chưa nhận PATH. Dùng process-local PATH; không tự sửa PATH toàn cục. Chạy `node core/render/...` từ LIB với đường dẫn phim tuyệt đối. Nếu dùng `build.sh`, xác minh Git Bash tồn tại; có thể có `build.ps1` tương đương, không để file shell giả chạy thành công.

## Phân chia trách nhiệm

| Nguồn | Vai trò |
|---|---|
| Yêu cầu hiện tại của người dùng | Chủ đề, quyền thao tác, đầu ra và thay đổi họ muốn |
| `channel.json` + STYLE đã duyệt | Nhận diện kênh, bất biến thẩm mỹ và không gian biến thể |
| `film-2d-*` | Asset, staging, continuity, đo/so sánh và ký ức theo kênh |
| Lemo DIRECTOR/TECHNIQUE/core | Đạo diễn, timeline, render, mix, kiểm tra và bàn giao |

Không sửa engine/style upstream cho một kênh. Không coi demo là template câu chuyện. Đọc demo sau treatment, trừ ngoại lệ tạo style riêng và khai thác tư liệu mà Lemo quy định. Kiểm sáu mục chống lặp demo: cấu trúc, mở, signature shot, đường camera, hình dạng score và kết; ít nhất bốn mục khác theo DIRECTOR bản đã đối chiếu.

Một biến thể từ style Lemo phải giữ essence/engine của base. Nếu đổi cả essence, ghi `from-blank-page` với technique base, không tự gọi là biến thể tương thích. Không tự thêm image generation vào base chỉ vẽ bằng code. Base yêu cầu ảnh sinh cần công cụ ảnh thực; không thay bằng placeholder code rồi gọi đạt phong cách.

## Hợp đồng render

Trang phim có `window.DUR`, `window.render(t)`, `window.READY`; có thể xuất `window.EV` và `window.TEXTS(t)` để đồng bộ sound và kiểm chữ. `render(t)` độc lập thứ tự gọi, random có seed, không phụ thuộc frame trước. Dùng một world-to-screen cho chủ thể, vật thể bám tay, iris, nhãn và hiệu ứng.

Các lệnh đã thấy trong thư viện (đọc `core/README.md` tại thời điểm chạy để kiểm flag):

```text
node core/render/still.mjs ABS_FILM --range 0:12:0.2
node core/render/events.mjs ABS_FILM
node core/render/readcheck.mjs ABS_FILM
node core/render/video.mjs ABS_FILM --fps 24 --size 1080x1920 --out ABS_OUTPUT
```

Đó là ví dụ tham số, không phải kích thước/fps bắt buộc. Theo STYLE/brief thực. Review âm thanh trên file mux cuối, không chỉ trên stem. Khoảng −14 LUFS và true peak ≤ −1 dB là mục tiêu Lemo đã đối chiếu; đo và ghi kết quả, không mặc định đạt.

## Lưu style riêng

Đi theo `MY-STYLES.md`: bản nháp → style frame bằng renderer thật → demo 15–30 giây → người dùng chốt giữ style. Sự đồng ý tạo bộ skill không thay thế việc chốt một phong cách hình ảnh chưa thấy. Nếu người dùng đã chốt đúng phạm vi thì tiếp tục, không hỏi lại.

Style được giữ có `style.json`, STYLE đầy đủ, CHANGES, DEMO, nguồn build và CREDITS, styleframe, test movie/poster; đăng ký vào `~/lemo-my-styles/README.md` khi đã được giữ. Không đăng ký draft như approved. `style.json` của Lemo và `channel.json` là hai hợp đồng riêng; không nạp cái này thay cái kia. Ghi `library_version`, `based_on`, `borrows`, `needs`, kích thước theo hướng dẫn thực tế, không điền tên technique base chưa kiểm.

Hồ sơ trong `film-2d/channels/` không tự trở thành cấu hình Creator Studio. Nếu cần tích hợp ứng dụng, đó là thay đổi mã nguồn riêng có kiểm thử; chỉ làm khi được yêu cầu.
