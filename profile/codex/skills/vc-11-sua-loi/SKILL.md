---
name: vc-11-sua-loi
description: "Gỡ lỗi khi có triệu chứng nhưng chưa chắc nguyên nhân. Tái hiện, phân biệt giả thuyết bằng dữ liệu chạy thật, sửa trong quyền được giao và kiểm tra hồi quy."
---

# QT11 · Chẩn đoán và sửa lỗi

Tìm nguyên nhân có thể kiểm chứng trước khi chỉnh mã.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Triệu chứng và thao tác
- Dữ liệu ban đầu và kỳ vọng
- Quyền, môi trường và giới hạn thử

## Cách thực hiện

1. Tái hiện từ trạng thái đã biết. Ghi giá trị sau từng thao tác và sau mở lại nếu tính năng có lưu trữ.
2. Khi nguyên nhân chưa rõ, so các giả thuyết cạnh tranh. Với mỗi giả thuyết, chọn phép đo có thể bác bỏ nó.
3. So đầu vào, dữ liệu trung gian, phản hồi và đầu ra người dùng thấy. Khoanh vùng nơi sai đầu tiên bằng bằng chứng chạy thật.
4. Ghi test hồi quy cho cách tái hiện. Sửa lớp có bằng chứng nếu nhiệm vụ cho phép, bỏ log tạm, lặp lại ca gốc và ca biên. Kiểm tra lưu trữ khi có liên quan.

Nếu hai lượt sửa cùng dựa trên một giả định vẫn thất bại, dừng vá tiếp; kiểm lại giả định bằng quan sát, xét giả thuyết khác và báo giới hạn.

Với lỗi nhập liệu, giữ chính xác chuỗi người dùng gõ và thử cả cách viết tương đương lẫn giá trị gần giống phải bị loại. Kiểm tra đầu vào, dạng đã chuẩn hóa, tập kết quả và mục thực sự được chọn.

## Bàn giao và nghiệm thu

Báo cáo có điều kiện tái hiện, giả thuyết, bằng chứng loại trừ, nguyên nhân, thay đổi và kết quả sau sửa.

**Điều kiện đạt**  
Phép thử phát hiện được lỗi cũ. Sau sửa, luồng gốc và ca biên đạt. Với tính năng lưu trạng thái, kiểm chứng sau khi mở lại.

**Điểm dừng**  
Nếu chưa tái hiện, báo điều kiện đã thử và phép đo tiếp theo. Nếu chưa có quyền sửa, dừng ở báo cáo chẩn đoán.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
