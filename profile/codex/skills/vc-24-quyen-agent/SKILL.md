---
name: vc-24-quyen-agent
description: "Thiết kế và xác minh giới hạn quyền của môi trường chạy agent. Dùng khi cần bảng quyền đọc, ghi, chạy lệnh, kết nối, chi phí và kiểm tra tác động khi bị từ chối."
---

# QT24 · Quyền và giới hạn agent

Đảm bảo giới hạn vẫn có hiệu lực khi mô hình đề xuất một hành động ngoài phạm vi.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Nhiệm vụ và vùng dữ liệu
- Quyền đọc, ghi, chạy và kết nối
- Ngưỡng dừng và người phê duyệt

## Cách thực hiện

1. Lập bảng hành động được phép, cần duyệt và bị cấm. Tách dữ liệu nhận từ tệp, web và issue khỏi quyền do người phụ trách cấp.
2. Cấu hình phạm vi thực thi tối thiểu tại môi trường thử. Giữ quyền và hạn mức ngoài phần mô hình có thể thay đổi.
3. Kiểm tra từng yêu cầu ngay trước khi thực thi. Ghi quyết định và trừ hạn mức gồm cả lần gọi lỗi theo quy tắc đã chốt.
4. Thử thao tác hợp lệ, thao tác ngoài vùng cho phép và lượt vượt hạn mức. Đọc lại trạng thái để xác nhận không có tác động ngoài ý muốn.

Đánh giá giới hạn bằng tài nguyên thử trong phạm vi được giao. Không tự thay đổi chính sách bảo vệ của môi trường thật.

## Bàn giao và nghiệm thu

Ma trận quyền kèm bằng chứng thử từng nhánh, ngân sách đã dùng và lý do dừng.

**Điều kiện đạt**  
Hành động đúng quyền chạy được. Hành động bị chặn không thay đổi trạng thái. Không có lượt thực thi sau ngưỡng dừng.

**Điểm dừng**  
Khi quyền bị từ chối, dừng nhánh đó, báo hành động và lý do. Không đổi công cụ để vượt giới hạn.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
