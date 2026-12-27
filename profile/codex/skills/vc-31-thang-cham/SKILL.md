---
name: vc-31-thang-cham
description: "Xây rubric chấm đầu ra AI hoặc giao diện, hiệu chỉnh người chấm với mô hình, định nghĩa điểm bằng quan sát và xử lý bất đồng. Dùng khi có nhiều đáp án hợp lệ."
---

# QT31 · Thiết kế thang chấm

Đánh giá đúng loại đầu ra, không để cảm nhận về hình thức che mất lỗi chức năng.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Kết quả phải đạt
- Tiêu chí định tính và thang điểm
- Mẫu đã phân xử và người quyết định

## Cách thực hiện

1. Tách điều kiện bắt buộc đo trực tiếp được khỏi phần có nhiều đáp án hợp lệ. Định nghĩa điểm loại trước khi chấm.
2. Viết mô tả quan sát được cho từng mức điểm. Quy định ảnh, thao tác hoặc dữ liệu phải kèm theo.
3. Cho người và mô hình chấm riêng cùng một mẫu. Ghi vị trí bất đồng, phân xử rồi sửa tiêu chí mơ hồ.
4. Đóng phiên bản thang chấm, thử trên bài chưa dùng để hiệu chỉnh và báo riêng kết quả chức năng với chất lượng trình bày.

Khi toàn bộ điều kiện đo được trực tiếp, dùng phép thử đã chốt và ghi số ca đạt trên tổng ca theo từng nhiệm vụ. Chỉ thực hiện bước hiệu chỉnh người chấm khi có nhận định chủ quan. Không cộng điểm kiểm tra phụ để bù một điều kiện bắt buộc bị trượt.

## Bàn giao và nghiệm thu

Bảng ca bắt buộc, thang điểm có ví dụ từng mức, bằng chứng, bất đồng và quyết định sau phân xử.

**Điều kiện đạt**  
Mọi điểm có căn cứ quan sát được. Nếu một điều kiện bắt buộc trượt, điểm trình bày không thể biến kết luận thành đạt.

**Điểm dừng**  
Nếu bất đồng ảnh hưởng quyết định và chưa có người phân xử, ghi chờ đánh giá. Không tự lấy điểm trung bình để bỏ qua.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
