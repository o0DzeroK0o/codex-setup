---
name: vc-29-lap-bo-de
description: "Xây bộ đề đánh giá coding agent từ lỗi đã sửa và yêu cầu cũ. Kiểm chứng bản trước và sau sửa, tách mô tả gốc với đáp án và giữ riêng bài kiểm tra độc lập."
---

# QT29 · Bộ đề từ lỗi cũ

Tạo tập nhiệm vụ giống yêu cầu thực tế và có đáp án kiểm tra được.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Lỗi hoặc yêu cầu cũ
- Phiên bản trước và sau sửa
- Hành vi chuẩn cùng cách tách bộ đề

## Cách thực hiện

1. Chọn lỗi đại diện nhiều mức khó và loại tác động. Loại dữ liệu riêng tư khỏi dữ liệu thử.
2. Trên bản sao, xác định phiên bản trước sửa và chạy lại để chứng minh lỗi. Dùng bản đã duyệt làm đối chứng.
3. Viết đề theo thông tin người dùng thực sự có. Tách lời giải, tên tệp gây lỗi và điều kiện chấm riêng nếu đề gốc không cung cấp.
4. Gán mã, phiên bản, loại lỗi và độ ưu tiên. Tách bài dùng để tinh chỉnh khỏi bài độc lập, giữ các biến thể cùng lỗi ở cùng tập.

Đề và đáp án dành cho hai đối tượng khác nhau. Không đưa phần lời giải vào tệp giao cho tác nhân làm bài.

## Bàn giao và nghiệm thu

Danh mục đề và bộ chấm riêng có phiên bản, dữ liệu khởi tạo, kết quả bản cũ và bản chuẩn.

**Điều kiện đạt**  
Mỗi bài phân biệt được bản lỗi với bản đã sửa, không tiết lộ lời giải và có cách khởi tạo lại.

**Điểm dừng**  
Nếu cả hai bản cùng đạt hoặc cùng trượt, tạm loại bài khỏi phép so sánh và kiểm tra lại dữ liệu.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
