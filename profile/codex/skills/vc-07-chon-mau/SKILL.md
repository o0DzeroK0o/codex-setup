---
name: vc-07-chon-mau
description: "Khi cần làm theo một tệp, commit hoặc tính năng có sẵn, so khớp hợp đồng hiện tại với mẫu và xác định các phần có thể tái dùng trước khi áp dụng."
---

# QT07 · Chọn mã tham khảo

Cung cấp ngữ cảnh ngắn mà vẫn chỉ rõ phần có thể tái sử dụng và phần phải thay đổi.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Thay đổi cần làm
- Tệp hoặc thay đổi mẫu
- Khác biệt phải giữ

## Cách thực hiện

1. Tìm ví dụ gần nhất trong cùng phiên bản hoặc lịch sử thay đổi. Ghi vị trí có thể kiểm tra lại.
2. So sánh dữ liệu đầu vào, đầu ra, xử lý lỗi và quyền giữa ví dụ cũ với mục tiêu mới.
3. Chọn đoạn phù hợp, nêu rõ điều không được sao chép và lý do.
4. Đưa một ca kiểm chứng khác biệt. Nêu cách áp dụng trước khi viết mã.

## Bàn giao và nghiệm thu

Gói ngữ cảnh gồm liên kết đến mẫu, bảng dùng lại hoặc thay thế và ca kiểm tra.

**Điều kiện đạt**  
Có đường dẫn hoặc mã thay đổi thật, mô tả khác biệt và phép thử phát hiện việc sao chép sai.

**Điểm dừng**  
Nếu không tìm được ví dụ tương thích, dùng hợp đồng hiện hành và ghi rõ giới hạn của mẫu cũ.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
