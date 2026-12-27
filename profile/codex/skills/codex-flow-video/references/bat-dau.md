# Cài và gọi codex-flow-video trong Codex

Giải nén codex-flow-video.zip vào `.agents/skills` tại gốc dự án phim. Kiểm tra đường dẫn `.agents/skills/codex-flow-video/SKILL.md`. Mở dự án trong Codex, gõ `$` để chọn skill. Nếu chưa thấy, kiểm tra tên thư mục và khởi động lại phiên. Xem [hướng dẫn Codex](https://learn.chatgpt.com/docs/build-skills).

Gõ `$codex-flow-video` trước yêu cầu thử bên dưới. Sau khi thử, hãy thay chủ đề, thời lượng và tư liệu của riêng bạn.

## Làm một tập DIY chuẩn

> Làm DIY hoa giấy tám cánh trên Google Flow. Mỗi phim một dự án mới. Trình sơ đồ, ba nhân vật và phương án âm thanh để tôi chọn. Dừng ở bảng 10 khung trước khi tạo clip.

Dùng [hướng dẫn DIY](diy.md). Từ thư mục skill, thử ngoại tuyến bằng `python scripts/diy.py plan assets/diy.json thu/hoa`. Gói mẫu chưa có giá nên trả UNKNOWN mã 2 và vẫn tạo 24 prompt, bảng gắn ảnh cùng timeline 36 giây. Lệnh không tạo ảnh hoặc clip trên mạng. Khi đã có quyền dùng credit sẵn có mà không có trần số, thêm `--existing-credits` khi lập lô ở một thư mục mới. Cờ này không cấp quyền. Giữ nguyên các mốc duyệt nội dung.

## Thử lập lô và tạo Tool

> Chuẩn bị clip dọc gấp hoa giấy. Cho tôi ba cảnh, prompt và dự toán. Soạn thêm Tool tạo ba góc quay từ ảnh. Chưa gửi gì lên Flow.

Từ thư mục có SKILL.md, chạy bằng Python 3.10+ với đích mới. Cả hai lệnh chạy ngoại tuyến.

```text
python scripts/prepare.py assets/plan.json thu/lo-01
python scripts/tool.py assets/tool.json thu/tool-01
```

Lệnh đầu trả UNKNOWN và mã thoát 2 vì chưa có giá. Xem queue.json, prompts.txt, log.csv và timeline.json trong thu/lo-01. Lệnh sau tạo tool.txt và kiem-thu.md cho bốn ca thử. Xem [cách tạo Tool](tool.md) và [cách điền giá](flow.md). Trước khi tạo thật, kiểm tra đúng tài khoản, chế độ, hạn mức và quyền dùng credit. Để [ghép các clip](ghep.md), chuẩn bị FFmpeg và FFprobe.
