---
name: vc-12-moc-phuc-hoi
description: "Lập mốc kiểm tra hoặc kế hoạch phục hồi cho thay đổi nhiều tệp. Dùng khi cần tách bản vá, checkpoint, commit và dữ liệu bên ngoài, nhất là khi có thay đổi của người khác."
---

# QT12 · Mốc phục hồi

Giữ được một trạng thái đã chạy đúng mà không làm mất công việc của người khác.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Danh sách thay đổi
- Mốc gốc và phần việc có sẵn
- Kiểm tra và quyền lưu mốc

## Cách thực hiện

1. Kiểm kê phiên bản, tệp đã có thay đổi và dữ liệu ngoài kho mã. Đánh dấu phần không thuộc nhiệm vụ.
2. Chia thay đổi theo hành vi có thể kiểm tra. Chọn cách lưu mốc đã được cho phép.
3. Sau mỗi phần, đọc chênh lệch, chạy kiểm tra kiểu, định dạng và test phù hợp nếu dự án có. Ghi mốc khi đạt.
4. Thử cách phục hồi trên bản sao. Xác định điều gì cần xử lý riêng đối với dữ liệu, dịch vụ và tác động bên ngoài.

Chỉ tạo commit, ghi đè hoặc hoàn tác phần đã được phép. Ưu tiên bản sao độc lập cho lần diễn tập.

## Bàn giao và nghiệm thu

Danh sách mốc gồm phạm vi tệp, cách kiểm tra, kết quả và cách khôi phục đúng phần.

**Điều kiện đạt**  
Khôi phục thử trả đúng hành vi cũ, giữ nguyên thay đổi không liên quan và chỉ rõ phạm vi không phục hồi được.

**Điểm dừng**  
Nếu không tách được thay đổi của người khác, dừng thao tác ghi đè hoặc hoàn tác. Lưu báo cáo chênh lệch để xử lý riêng.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
