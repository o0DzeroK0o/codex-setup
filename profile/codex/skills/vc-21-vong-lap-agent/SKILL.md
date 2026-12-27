---
name: vc-21-vong-lap-agent
description: "Xây hoặc kiểm tra hàm điều phối agent dùng công cụ, còn gọi là harness. Kiểm soát vòng lặp, chuyển quan sát, tính hạn mức và nghiệm thu độc lập sau khi mô hình dừng."
---

# QT21 · Vòng lặp agent

Cho mô hình lựa chọn hành động tiếp theo nhưng giữ quyền thực thi và quyết định dừng ở chương trình.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Mục tiêu và cách chấm độc lập
- Công cụ và dữ liệu khởi tạo
- Giới hạn gọi, thời gian và chi phí

## Cách thực hiện

1. Khởi tạo trạng thái gồm mục tiêu, danh sách công cụ, ngân sách còn lại và lần quan sát cuối.
2. Nhận đề xuất từ mô hình. Kiểm tra giới hạn, quyền và tham số trước từng lời gọi, kể cả khi một lượt có nhiều đề xuất.
3. Chạy công cụ hợp lệ, ghi kết quả hoặc lỗi, trừ ngân sách và chuyển phần cần thiết cho lượt sau.
4. Khi nhận câu trả lời cuối hoặc chạm giới hạn, kết thúc vòng gọi. Kiểm tra riêng đáp án bằng tiêu chí đã chốt và ghi lý do dừng.

Nếu chỉ được yêu cầu thiết kế, mô tả luồng và ca thử, ghi rõ phần chưa chạy.

## Bàn giao và nghiệm thu

Dấu vết từng lượt gồm công cụ, tham số đã lọc, kết quả, ngân sách còn lại, lý do dừng và phán quyết độc lập.

**Điều kiện đạt**  
Không vượt giới hạn. Mỗi hành động có kết quả tương ứng. Phân biệt đạt, chưa đạt, bị chặn và hết ngân sách.

**Điểm dừng**  
Nếu lặp cùng một hành động thất bại mà không có dữ kiện mới, dừng theo quy tắc đã định. Không tự cấp thêm ngân sách.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
