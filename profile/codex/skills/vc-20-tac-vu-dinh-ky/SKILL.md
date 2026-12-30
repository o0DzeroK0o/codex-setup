---
name: vc-20-tac-vu-dinh-ky
description: "Thiết kế hoặc kiểm tra tác vụ định kỳ và quy trình theo sự kiện có lưu trạng thái. Dùng khi xử lý lặp có thể tạo bản ghi trùng, cần quản lý thử lại, duyệt và dừng hoạt động."
---

# QT20 · Tác vụ theo lịch

Đề xuất cập nhật đúng lúc, không tạo tác động trùng và có người kiểm soát kết quả.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Lịch hoặc sự kiện
- Dữ liệu đầu vào và khóa nhận diện
- Quyền, mức thử lại và người duyệt

## Cách thực hiện

1. Xác định thời điểm chạy, múi giờ nếu theo lịch, dữ liệu cần đọc và điều kiện bỏ qua.
2. Tra khóa đã xử lý trước khi tạo tác động. Nếu chưa rõ kết quả lần trước, đối chiếu đầu ra hiện có.
3. Đọc phần thay đổi, so với hướng dẫn và chỉ soạn bản nháp khi có khác biệt. Tách bước dựng và chạy ví dụ để kiểm tra.
4. Ghi trạng thái theo khóa, kết quả kiểm tra và người nhận. Thử sự kiện lặp, thay đổi không liên quan và lần dựng lỗi.

Khi tác vụ chỉ chờ dữ liệu mới, thử lọc bằng trường xác định trước khi gọi agent. Đối chiếu cả việc tồn và việc mới theo khóa. Giữ lịch nếu đến hạn vẫn phải có kết quả dù không có sự kiện. Đếm riêng lượt gọi, kết quả và token thực đo.

Định nghĩa rõ người duyệt và giới hạn tác động trước khi thử. Việc tạo bản nháp không tự cho phép bật lịch, gửi ra ngoài hay hợp nhất.

## Bàn giao và nghiệm thu

Bản thiết kế, nhật ký từng lần, bản nháp nếu cần, kết quả dựng và cách dừng hoặc chạy lại.

**Điều kiện đạt**  
Một thay đổi liên quan tạo nhiều nhất một bản nháp cho mỗi khóa. Không có khác biệt thì không sửa. Chỉ chuyển duyệt khi đủ bằng chứng.

**Điểm dừng**  
Dừng khi hết hạn mức, chưa xác nhận lần ghi hoặc không dựng được trang. Không tự bật lịch, gửi hay hợp nhất khi chưa có quyền.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
