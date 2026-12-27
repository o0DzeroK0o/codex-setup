---
name: vc-10-tdd
description: "Dùng khi phát triển theo TDD hoặc cần chứng minh bằng vòng red-green-refactor một hành vi có đáp án độc lập đã rõ. Kiểm tra lý do thất bại trước khi triển khai."
---

# QT10 · TDD theo hành vi

Thực hiện một vòng TDD với kết quả mong đợi độc lập với mã đang viết.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Quy tắc đã duyệt
- Đầu vào và đáp án độc lập
- Phạm vi sửa và cách thử

## Cách thực hiện

1. Viết một test cho ca dễ phân biệt đúng sai. Dùng đáp án từ đặc tả, không gọi hàm đang kiểm tra để tạo đáp án.
2. Chạy bản cũ. Xác nhận lỗi đến từ hành vi cần sửa, lưu kỳ vọng và giá trị thực.
3. Sửa tối thiểu để test đạt. Thêm từng ca biên theo cùng chu trình khi cần.
4. Chỉnh cấu trúc nếu hữu ích. Chạy lại test mục tiêu, nhóm liên quan và luồng người dùng.

Với hai phiên bản Python tin cậy và một phép đo đã duyệt, dùng [pair.py](scripts/pair.py) để kiểm đúng lỗi cũ, bản sửa và một ca phải giữ nguyên. Xem [cách chốt dữ liệu và giới hạn](references/huong-dan.md). Nếu bản cũ đã đúng hoặc lỗi do môi trường thì dừng kết luận về bản sửa.

## Bàn giao và nghiệm thu

Bản sửa cùng test hồi quy, kết quả thất bại trước sửa, kết quả sau sửa và các ca chưa chạy.

**Điều kiện đạt**  
Có bằng chứng test từng phát hiện sai lệch đúng lý do. Điều kiện xác nhận giữ nguyên sau sửa và ca liên quan vẫn đạt.

**Điểm dừng**  
Nếu test đạt ngay, kiểm tra dữ liệu hoặc xác định tính năng đã tồn tại. Không cố làm hỏng mã để tạo lần thất bại.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
