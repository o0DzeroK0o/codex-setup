---
name: vc-04-chia-viec
description: "Phân rã tính năng xuyên giao diện, dịch vụ và dữ liệu thành các phần có thể nghiệm thu riêng. Dùng khi cần kế hoạch triển khai theo phụ thuộc hoặc tiêu chí chuyển chặng."
---

# QT04 · Chia theo hành vi

Sắp thứ tự triển khai để từng phần cho ra kết quả có thể kiểm tra qua điểm vào thật.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Đặc tả và ca thử
- Thành phần và phụ thuộc
- Ưu tiên và giới hạn

## Cách thực hiện

1. Chọn hành vi nhỏ nhất mà người dùng có thể thực hiện và quan sát kết quả.
2. Lần theo các lớp thật sự cần cho hành vi này. Chốt dữ liệu trao đổi và phần chưa cần xây.
3. Ghi ca đầu vào, điều phải thấy và điều cần giữ cho từng phần việc.
4. Sắp xếp theo phụ thuộc và chỉ ra kết quả nào phải được kiểm tra trước khi bắt đầu phần tiếp theo.

Với thay đổi nhiều bước, áp dụng vòng lặp RPI: Research bối cảnh codebase → Plan và duyệt spec trước khi viết mã → Implement từng phần nhỏ kèm kiểm chứng độc lập.

## Bàn giao và nghiệm thu

Danh sách phần việc có thứ tự, điểm vào, đầu ra, phụ thuộc, cách thử và điều kiện chuyển bước.

**Điều kiện đạt**  
Mỗi mục có một thao tác kiểm tra được riêng. Phần việc sau nêu rõ dùng kết quả nào của phần trước.

**Điểm dừng**  
Nếu một mục chỉ tạo bảng dữ liệu mà chưa có cách quan sát, ghép với hành vi nhỏ nhất sử dụng bảng đó hoặc định nghĩa phép thử API.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
