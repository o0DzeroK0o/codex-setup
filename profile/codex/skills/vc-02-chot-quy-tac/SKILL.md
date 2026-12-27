---
name: vc-02-chot-quy-tac
description: "Làm rõ đặc tả mâu thuẫn hoặc có nhiều cách tính hợp lý. Xếp câu hỏi theo phụ thuộc, tìm ví dụ cho kết quả khác nhau và ghi quyết định của người có thẩm quyền."
---

# QT02 · Chốt quy tắc nghiệp vụ

Loại bỏ những cách hiểu có thể khiến AI tạo hai kết quả khác nhau từ cùng dữ liệu.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Yêu cầu ban đầu
- Quy tắc và tài liệu có sẵn
- Người quyết định và dữ liệu phân biệt

## Cách thực hiện

1. Tra tài liệu và ví dụ hiện có. Ghi nguồn cho từng điều đã rõ.
2. Liệt kê các quyết định còn mở theo quan hệ phụ thuộc, chẳng hạn cơ sở tính trước, làm tròn sau.
3. Với mỗi nhánh, tính hai kết quả có thể xảy ra rồi hỏi người phụ trách câu làm thay đổi nhiều nhánh nhất.
4. Lưu lựa chọn, lý do và người chốt. Chuyển từng lựa chọn thành một ca nghiệm thu độc lập.

## Bàn giao và nghiệm thu

Bảng quyết định gồm câu hỏi, phương án, ví dụ phân biệt, căn cứ và mã ca thử.

**Điều kiện đạt**  
Mỗi quy tắc ảnh hưởng kết quả có một đáp án được xác nhận hoặc được đánh dấu chờ. Chỉ triển khai phần đã rõ.

**Điểm dừng**  
Nếu các tài liệu mâu thuẫn, dẫn cả hai và dừng phần phụ thuộc cho tới khi có quyết định.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
