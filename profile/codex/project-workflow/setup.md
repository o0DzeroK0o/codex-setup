# Thiết lập quy trình dự án

Dùng kết quả `inspect` của đúng dự án. Nếu đã có AGENTS.md ở gốc, chỉ cập nhật theo yêu cầu của người dùng. Đọc các hướng dẫn áp dụng trước khi đề xuất để tránh xung đột.

## Xin phép

Nêu đường dẫn gốc, những tệp sẽ tạo hoặc cập nhật và việc khởi tạo Git nếu cần. Giải thích rằng mẫu yêu cầu xác minh qua luồng thật khi đổi hành vi, ghi nhật ký cho mọi nhiệm vụ và commit sau mỗi nhiệm vụ đã xác minh. Lần thiết lập cũng có commit. Hỏi người dùng có đồng ý cho dự án này không.

Chỉ thực hiện khi đã có đồng ý rõ ràng cho đúng dự án. Khi người dùng từ chối, tiếp tục việc chính và chỉ hỏi lại nếu họ đổi ý. Không tạo tệp ghi nhận việc từ chối. Trong lúc chờ, tiếp tục phần công việc độc lập được giao.

## Sau khi được đồng ý

1. Kiểm tra lại hướng dẫn và trạng thái Git, gồm staged, unstaged và untracked. Nếu AGENTS.md vừa xuất hiện, đọc và chỉ hợp nhất trong phạm vi đã duyệt. Hỏi nếu có xung đột.
2. Với `git: none`, chạy `git init` tại gốc đã duyệt. Với `root` hoặc `worktree`, dùng repository hiện có. Với `parent`, nêu gốc repository và hỏi lựa chọn trước khi tạo repo lồng. Khi `inspect` báo lỗi, giải quyết lỗi trước khi quyết định.
3. Dùng toàn bộ đầu ra `python "$env:USERPROFILE/.codex/project-workflow/workflow.py" template` cho AGENTS.md dự án. Giữ quy định riêng tương thích, bổ sung lệnh build/test/lint có thật khi cần. Giữ quy tắc xin phép ở hướng dẫn toàn cục.
4. Cập nhật .gitignore theo công nghệ và quy tắc hiện có. Loại thông tin xác thực, .env riêng, dependencies, cache và build artifacts. Giữ mã nguồn, lockfile, tài nguyên cần thiết và .env.example đã bỏ bí mật. Nếu bí mật đã được theo dõi, báo vị trí, che giá trị và giữ nguyên lịch sử.
5. Tạo mục lục docs/README.md và nhật ký thiết lập theo mẫu dự án. Kiểm tra định dạng, các liên kết khác và .gitignore. Chạy `verify-setup <gốc-dự-án> <tên-nhật-ký.md>` bằng cùng script, cùng các kiểm tra hiện có. Với thư mục chưa có mã nguồn hoặc test, ghi rõ điều đó và các tệp đã xác minh.
6. Xem lại diff và toàn bộ nội dung staged. Chỉ commit phần thiết lập sau khi xác minh đạt, với thông điệp `chore: initialize project workflow and documentation`. Kiểm tra lại commit và trạng thái Git, bàn giao theo mẫu. Khi bị chặn, báo kết quả thực tế.
