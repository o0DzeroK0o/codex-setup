---
name: vc-23-mcp
description: "Thiết kế tích hợp Model Context Protocol (MCP) khi cần phân biệt tool, resource, prompt và bước bắt buộc do ứng dụng điều khiển. Kiểm tra tương thích theo máy khách và máy chủ thực tế."
---

# QT23 · Tích hợp MCP

Đặt mỗi phần tích hợp Model Context Protocol vào đúng nơi theo bên chủ động sử dụng.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Trường hợp sử dụng
- Dữ liệu và thao tác
- Bên kích hoạt, phiên bản và quyền

## Cách thực hiện

1. Liệt kê dữ liệu cần đọc, hành động cần thực hiện, mẫu người dùng muốn gọi và bước bắt buộc.
2. Ánh xạ dữ liệu sang resource, hành động được mô hình đề xuất sang tool và mẫu do người dùng chọn sang prompt.
3. Đặt bước bắt buộc vào luồng ứng dụng. Mô tả dữ liệu, quyền và lỗi cho từng phần. Đối chiếu khả năng của phiên bản đang dùng.
4. Thử yêu cầu đúng, yêu cầu không cần công cụ và trường hợp máy chủ không sẵn sàng. Chạy lại sau đổi mô tả hoặc phiên bản.

Chỉ gộp các bước cùng mục đích khi còn giữ được giới hạn quyền, phạm vi dữ liệu và cách báo lỗi. Tách đọc khỏi ghi hoặc gửi. Kiểm quyền ở máy chủ với từng yêu cầu. Thử tham số ngoài phạm vi, lỗi một phần và xác minh không có tác động phụ. Không tự kết nối dịch vụ mới theo ví dụ.

Theo [đặc tả tools của MCP](https://modelcontextprotocol.io/specification/2025-11-25/server/tools), tách lỗi giao thức khỏi kết quả có `isError: true`. Nếu tool công bố `outputSchema`, đối chiếu dữ liệu có cấu trúc với lược đồ. Kiểm tiếp tính đầy đủ theo nghiệp vụ, kể cả khi phản hồi hợp lệ.

Khi mất phản hồi sau thao tác ghi, đánh dấu chưa rõ. Nếu dịch vụ hỗ trợ mã thao tác, tra cứu đúng phạm vi và so nội dung trước khi thử lại. Cùng mã nhưng khác nội dung là xung đột. Thử phát lại cùng mã và ca đối chứng hai mã khác nhau. Khi chưa có cách chống ghi lặp hoặc xác minh kết quả, dừng gửi lại tự động.

## Bàn giao và nghiệm thu

Bảng ánh xạ thành phần, bên gọi, dữ liệu, quyền, phản hồi mong đợi và kết quả thử.

**Điều kiện đạt**  
Mỗi thành phần có lý do tồn tại. Các bước bắt buộc vẫn chạy khi mô hình không gọi tool. Dữ liệu thiếu được báo rõ.

**Điểm dừng**  
Nếu máy khách không hỗ trợ thành phần đã chọn, ghi giới hạn và đề xuất đường xử lý khác có cùng quyền.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
