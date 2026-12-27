---
name: vc-22-hop-dong-tool
description: "Đặc tả hoặc kiểm tra một công cụ function calling cho agent. Dùng khi cần lược đồ tham số, phân biệt dữ liệu trống với lỗi và bảo đảm chương trình giữ tham số cố định."
---

# QT22 · Hợp đồng công cụ

Giữ dữ liệu đầu vào của công cụ nhỏ, rõ kiểu và có kết quả phân biệt được lỗi.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Thao tác cần cung cấp
- Tham số và phạm vi cố định
- Định dạng trả về và giới hạn

## Cách thực hiện

1. Viết tên và mô tả khi nào nên gọi. Phân biệt trường mô hình được điền với giá trị máy chủ cố định.
2. Xác định kiểu, trường bắt buộc, giá trị hợp lệ và giới hạn kích thước.
3. Kiểm tra yêu cầu trong chương trình trước khi đọc hoặc ghi. Trả mã kết quả và dữ liệu đủ cho quyết định kế tiếp.
4. Thử tệp hợp lệ, tệp rỗng, tệp thiếu, đầu vào sai kiểu và nội dung quá dài. Đối chiếu tác động ngoài dự kiến.

## Bàn giao và nghiệm thu

Hợp đồng công cụ gồm tên, lược đồ, giới hạn, ví dụ yêu cầu và phản hồi, bảng ca thử.

**Điều kiện đạt**  
Dữ liệu đúng được trả về đúng giới hạn. Tệp rỗng khác tệp không tồn tại. Yêu cầu vượt quyền không được thực thi.

**Điểm dừng**  
Nếu không xác định chắc phạm vi hoặc tham số bị mơ hồ, từ chối lời gọi đó và báo trường cần sửa.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
