---
name: vc-26-tich-hop
description: "Lập hợp đồng dữ liệu và kiểm tra tích hợp khi nhiều nhánh hoặc Git worktree cùng thay đổi API và bên sử dụng. Tập trung vào khác biệt tên trường, đơn vị và phiên bản."
---

# QT26 · Tích hợp thay đổi

Đảm bảo hai nhánh chạy được cùng nhau sau khi tích hợp.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Phiên bản gốc và phạm vi tệp
- Hợp đồng dữ liệu và lỗi
- Cách tách vùng làm việc, ghép và kiểm tra

## Cách thực hiện

1. Chốt phiên bản chung, tên trường, kiểu, đơn vị, trạng thái thiếu dữ liệu và mẫu phản hồi trước khi chia việc.
2. Phân chủ sở hữu tệp. Nếu có Git và được phép, dùng nhánh cùng worktree riêng cho phần độc lập. Giao tệp chung cho một đầu mối.
3. Bên cung cấp kiểm tra phản hồi thật theo mẫu. Bên sử dụng chạy với mẫu và ca thiếu trường. So sánh hợp đồng trước khi ghép.
4. Tích hợp trong bản thử theo thứ tự phụ thuộc. Chạy lại test của hai bên và luồng thật trên cùng phiên bản đã ghép.

Các vai trò có thể được xử lý tuần tự. Dùng bản thử cho việc ghép và chỉ thay đổi nhánh đích khi được giao rõ.

## Bàn giao và nghiệm thu

Hợp đồng có phiên bản, danh sách tệp theo chủ sở hữu, kết quả hai nhánh và biên bản kiểm tra tích hợp.

**Điều kiện đạt**  
Hai bên dùng cùng tên và nghĩa dữ liệu. Ca tích hợp thật đạt sau khi ghép và không làm mất thay đổi khác.

**Điểm dừng**  
Nếu hợp đồng lệch, dừng phần phụ thuộc. Thống nhất lại một phiên bản và chạy lại cả hai bộ test.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
