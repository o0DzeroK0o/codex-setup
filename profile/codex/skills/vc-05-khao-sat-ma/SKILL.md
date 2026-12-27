---
name: vc-05-khao-sat-ma
description: "Dùng khi cần hiểu kho mã lạ, lập bản đồ luồng gọi hoặc khoanh vùng nơi sai trước khi sửa. Phân biệt căn cứ trong mã với dữ liệu khi chạy."
---

# QT05 · Khảo sát luồng mã

Xác định đoạn đầu tiên mà kết quả lệch khỏi yêu cầu trong dự án chưa quen.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Điểm vào và triệu chứng
- Phiên bản, quyền đọc và dữ liệu thử
- Quan sát cần giải thích

## Cách thực hiện

1. Bắt đầu từ thao tác người dùng. Tìm nơi nhận sự kiện và điểm gọi tiếp theo.
2. Lần theo dữ liệu qua hàm tính, nơi lưu và nơi hiển thị. Ghi tệp, tên hàm và phiên bản.
3. So sánh đầu vào và đầu ra tại từng ranh giới bằng test sẵn có hoặc một lần chạy thử được phép.
4. Đánh dấu nơi đầu tiên lệch kỳ vọng. Đề xuất cách xác minh và phạm vi sửa nhỏ nhất, chưa sửa mã.

Mặc định bàn giao bản đồ và đề xuất kiểm tra. Nếu nhiệm vụ bao gồm sửa mã, dùng phát hiện đã xác minh để chọn bước sửa kế tiếp.

## Bàn giao và nghiệm thu

Bản đồ luồng gọi kèm vị trí, giá trị quan sát được, giả thuyết và phép thử tiếp theo.

**Điều kiện đạt**  
Từng mũi tên có căn cứ trong mã hoặc nhật ký. Phân biệt phần đã chạy và phần chỉ suy ra khi đọc.

**Điểm dừng**  
Nếu không có môi trường chạy, bàn giao bản đồ tĩnh và cách tái hiện. Không kết luận nguyên nhân động.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
