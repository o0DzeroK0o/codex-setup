---
name: vc-19-hook
description: "Thiết kế hoặc thử hook cho thao tác tự động theo sự kiện có điều kiện xác định. Dùng khi cần kiểm tra phạm vi tệp, số lần chạy, tự kích hoạt lại và chuyển tiếp mã lỗi."
---

# QT19 · Hook theo sự kiện

Tạo hook cho việc có đầu vào xác định, không chạy thừa và không che lỗi.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Sự kiện và loại tệp
- Lệnh đã thử và nơi được phép ghi
- Cách báo lỗi và ngăn lặp

## Cách thực hiện

1. Chạy lệnh độc lập trên bản sao. Ghi chênh lệch với tệp đúng, tệp sai và tệp ngoài phạm vi.
2. Viết điều kiện lọc sự kiện và tệp. Loại thay đổi do chính hook tạo hoặc bỏ qua nội dung không đổi.
3. Gắn lệnh trong môi trường thử. Ghi số lần nhận sự kiện, số lần thực thi và kết quả.
4. Gây một lỗi có kiểm soát. Xác nhận trạng thái thất bại được chuyển tới nơi kiểm tra và thử cách tắt hook.

Thử sự kiện trong môi trường được giao. Khi yêu cầu chỉ là thiết kế, đưa cấu hình đề xuất và cách thử thay vì kích hoạt hook.

## Bàn giao và nghiệm thu

Cấu hình thử và bảng sự kiện, tệp, số lần chạy, thay đổi thực tế, trạng thái và cách tắt.

**Điều kiện đạt**  
Tệp sai được sửa đúng phạm vi. Tệp đã chuẩn giữ nguyên. Tệp không liên quan không gọi lệnh. Lỗi có thể quan sát.

**Điểm dừng**  
Nếu thay đổi tự kích hoạt lặp, tắt cơ chế trong môi trường thử và sửa điều kiện trước khi mở rộng.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
