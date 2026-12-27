---
name: vc-30-co-lap-luot
description: "Chuẩn bị hoặc kiểm tra môi trường đánh giá agent khi bản sửa, đáp án, bộ nhớ hay dữ liệu thử từ lượt khác có thể làm sai phép đo. Dùng trước khi chạy thử lặp trên cùng bộ đề."
---

# QT30 · Cô lập từng lượt đánh giá

Đảm bảo mỗi lần thử bắt đầu từ điều kiện tương đương và không đọc được lời giải cũ.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Phiên bản gốc và dữ liệu mẫu
- Vùng làm việc, bộ nhớ và quyền
- Nơi lưu đáp án và dấu vết của người chấm

## Cách thực hiện

1. Tạo bản sao mới từ đúng phiên bản gốc cho từng lượt. Ghi phiên bản, cấu hình và dữ liệu bên ngoài ảnh hưởng kết quả.
2. Tách vùng bài làm khỏi đáp án, tài liệu giải thích bản sửa, nhật ký và bộ nhớ từ lượt khác. Chỉ cấp nguồn được nêu trong đề.
3. Kiểm tra bằng dấu nhận diện vô hại rằng dữ liệu lượt trước không xuất hiện. Xác nhận trạng thái đầu trước khi giao bài.
4. Thu kết quả vào nơi chấm riêng, ghi mã lượt và nguyên nhân lỗi hạ tầng. Không tái dùng thư mục có bản sửa cũ.

Dùng thư mục thử mới hoặc bản sao biệt lập được phép. Giữ nguyên dữ liệu của người khác.

## Bàn giao và nghiệm thu

Biên bản từng lượt có mã, phiên bản gốc, trạng thái ban đầu, phạm vi truy cập và nơi lưu kết quả.

**Điều kiện đạt**  
Các lượt cùng đề bắt đầu tương đương. Không thấy dấu của lượt trước và không đọc trực tiếp được đáp án chấm.

**Điểm dừng**  
Nếu phát hiện lời giải cũ trong ngữ cảnh, đánh dấu lượt bị ảnh hưởng, giữ nhật ký, cô lập lại và chạy lượt thay thế theo quy tắc đã chốt.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
