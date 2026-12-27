# Kiểm sau sửa trong project thử

[Hook](guide_hook.py) và [mẫu](project-hooks.example.json) chỉ dùng khi đã rà mã. Mẫu chứa đường dẫn máy cục bộ. Khi thử, dùng bản script nằm trong project tại skills/lauren-verify/scripts và đường dẫn tuyệt đối của bản đó trong .codex/hooks.json của project. Không đặt trong CODEX_HOME. Không ghi đè cấu hình cũ.

Từ gốc project thử trong terminal tương tác, mở codex, xác nhận đúng project, dùng /hooks để xem nguồn, matcher, lệnh, timeout và chỉ duyệt mục của project thử. Kiểm lại khi đổi mã kể cả khi lệnh không đổi. Nếu thiếu mục, dừng và kiểm tra nguồn. Không tự sửa trạng thái trust.

1. Dùng apply_patch sửa skills/demo/SKILL.md để liên kết tới missing.md. Kiểm phản hồi Guide lint failed và xác nhận bản ghi vẫn tồn tại. Mã 2 của hook gửi phản hồi sau thao tác, không hoàn tác. Guide check unavailable nghĩa là chưa kiểm được.
2. Dùng apply_patch sửa liên kết thành notes.md. Tìm systemMessage Guide lint OK và đối chiếu với CLI. Ghi lại hai sự kiện từ Codex. Im lặng không chứng minh đã kiểm.
3. Tắt mục project bằng /hooks. Chỉ áp dụng ở đúng cwd gốc, đúng chữ hoa thường, AGENTS.md hoặc skills/<tên chữ thường, số, gạch ngang hoặc gạch dưới>/SKILL.md. Không theo dõi shell, IDE hay thay đổi tài nguyên riêng. Thử trực tiếp CLI khi nằm ngoài phạm vi. Không chạy văn bản patch hoặc nội dung liên kết.

[Tài liệu Codex](https://learn.chatgpt.com/docs/hooks#posttooluse)
