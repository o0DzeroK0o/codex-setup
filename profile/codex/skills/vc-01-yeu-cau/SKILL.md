---
name: vc-01-yeu-cau
description: "Đặc tả tính năng khi yêu cầu mới chỉ mô tả ý tưởng, giao diện hoặc khó khăn của người dùng. Viết hành vi và ca nghiệm thu trước khi chọn giải pháp."
---

# QT01 · Viết phiếu yêu cầu

Chuyển đề nghị chung chung thành hành vi có thể quan sát trước khi chọn giải pháp.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Người dùng và điểm vào
- Trở ngại hiện tại
- Kết quả mong muốn và giới hạn

## Cách thực hiện

1. Mô tả thao tác hiện tại và hậu quả đối với người dùng trong một câu.
2. Xác định điều người dùng phải thấy sau thao tác, kể cả khi đầu vào sai.
3. Tách yêu cầu đã được xác nhận khỏi giải pháp giao diện đang được gợi ý.
4. Viết một ca thành công và một ca từ chối dưới dạng trạng thái đầu → hành động → kết quả.

Với mô tả mơ hồ, diễn giải ngắn bằng lời của mình mục tiêu, điều giữ nguyên và cách bác bỏ. Nếu còn hai cách hiểu, nêu dấu hiệu phân biệt rồi đối chiếu dữ liệu trước khi hỏi. Khi cần từ chuyên môn cho kiểm chứng hoặc game, tra riêng mục trong [bảng 43 cụm](references/tu-khoa.md) bằng [công cụ tra cứu](scripts/terms.py). Một từ gợi ý chưa xác định cơ chế, thông số hoặc quyền hành động.

## Bàn giao và nghiệm thu

Phiếu yêu cầu gồm người dùng, lý do, hành vi, phần giữ nguyên, hai ca thử và điều chưa chốt.

**Điều kiện đạt**  
Người khác có thể chạy lại hai ca, chỉ ra thời điểm quan sát và nhận ra thế nào là sai.

**Điểm dừng**  
Nếu chưa biết chính sách giảm giá, ghi quyết định mở và chuyển QT02. Chưa chọn con số thay chủ sản phẩm.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
