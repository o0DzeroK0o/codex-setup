# QT23 · Tích hợp MCP · Hướng dẫn áp dụng

## Chọn đúng thành phần MCP

Model Context Protocol cung cấp nhiều cách giao tiếp. Tool là thao tác để mô hình đề xuất gọi. Resource là dữ liệu mà ứng dụng có thể đưa vào ngữ cảnh. Prompt là mẫu tác vụ người dùng có thể chọn. Với bước luôn bắt buộc, ứng dụng có thể chủ động thực hiện.

## Quyết định trong trường hợp dễ nhầm

Tách khả năng do máy chủ công bố khỏi khả năng máy khách thực sự sử dụng. Khi thay đổi phiên bản, thử lại một ca cần công cụ và một ca chỉ cần dữ liệu.

## Cách đối chiếu

Trong công cụ tài liệu, biểu diễn trang hướng dẫn bằng resource, tìm theo từ khóa bằng tool và soạn ghi chú phát hành bằng prompt. Kiểm thử lại khi thay đổi mô tả công cụ.

## Nguồn phương pháp

[V27 · AI Engineer · 13:58](https://www.youtube.com/watch?v=kQmXtrmQ5Zg&t=838s) · [V27 · AI Engineer · 14:58](https://www.youtube.com/watch?v=kQmXtrmQ5Zg&t=898s) · [V27 · AI Engineer · 22:26](https://www.youtube.com/watch?v=kQmXtrmQ5Zg&t=1346s) · [V27 · AI Engineer · 1:20:21](https://www.youtube.com/watch?v=kQmXtrmQ5Zg&t=4821s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.

## Nhóm theo công việc và quyền

[Video 4, 60–67 giây](https://www.facebook.com/reel/4736449126671861) và [hướng dẫn thiết kế công cụ](https://www.anthropic.com/engineering/writing-tools-for-agents) gợi ý gom thao tác. Đối chiếu [đặc tả MCP](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) về xác thực đầu vào, phân quyền và xử lý lỗi. Ranh giới đọc và ghi là lựa chọn thiết kế ở đây. Đo độ đúng, số lần gọi, lỗi và tác động ngoài dự kiến trước khi giữ bản gộp.
