# QT06 · Hướng dẫn dự án · Hướng dẫn áp dụng

## Viết hướng dẫn dự án từ việc hay lặp lại

Nếu sau mỗi lần agent sửa bạn luôn phải tự chạy cùng một lệnh kiểm tra, đó là ứng viên tốt để đưa vào hướng dẫn dự án. Hướng dẫn chung chứa cách build, test và quy ước ổn định. Chỉ dẫn riêng áp dụng cho một phần kho mã.

## Quyết định trong trường hợp dễ nhầm

Xác định nơi lệnh được gọi và nơi tệp cấu hình được tìm. Nếu chúng khác nhau, hướng dẫn phải cho biết thư mục chạy. Giữ bản nháp khi phạm vi chỉ cho phép đề xuất.

## Cách đối chiếu

Tùy công cụ, chọn AGENTS.md, CLAUDE.md, GEMINI.md hoặc hướng dẫn theo phạm vi. Chỉ ghi lệnh đã kiểm tra trong chính kho mã đó.

## Nguồn phương pháp

[V07 · OpenAI · 11:24](https://www.youtube.com/watch?v=px7XlbYgk7I&t=684s) · [V08 · Anthropic · 10:34](https://www.youtube.com/watch?v=gv0WHhKelSE&t=634s) · [V10 · Google for Developers · 05:11](https://www.youtube.com/watch?v=zEMXCoqJodE&t=311s) · [V11 · GitHub · 03:09](https://www.youtube.com/watch?v=onVn-lnHZ9s&t=189s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.

## Đặt quy tắc ở đúng nơi

[Video 1, 33–54 giây](https://www.facebook.com/reel/29548185434811449) minh họa đường truy cập dữ liệu và hook trong Claude Code. Đối chiếu [Lauren Tan](https://www.youtube.com/watch?v=A63sedG-p5Q) và [sự kiện Codex](https://developers.openai.com/codex/hooks/) theo phiên bản đang dùng. Hook sau thao tác có thể phát hiện vi phạm sau khi đã ghi. Muốn ngăn thay đổi từ đầu, dùng API giới hạn quyền hoặc cơ chế chặn trước đã thử. Không tự bật hook.
