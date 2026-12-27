---
name: vc-14-test-trinh-duyet
description: "Tạo hoặc sửa kiểm thử đầu cuối trên trình duyệt như Playwright. Dùng khi cần dữ liệu xuất phát ổn định, thao tác theo vai trò và bằng chứng phân biệt lỗi sản phẩm với lỗi bộ kiểm thử."
---

# QT14 · Kiểm thử trình duyệt

Biến một luồng người dùng thành test chạy lặp được và giữ nguyên ý nghĩa khi sửa test.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Điểm vào và trạng thái đầu
- Thao tác, kết quả và ca biên
- Công cụ và môi trường thử

## Cách thực hiện

1. Tạo trạng thái mẫu có thể khởi tạo lại. Chạy tay hoặc qua trình duyệt để xác nhận đường thao tác.
2. Viết kế hoạch với từng điểm cần kiểm tra. Chọn phần tử qua tên hoặc vai trò mà người dùng nhận biết.
3. Sinh test theo kế hoạch, chờ trạng thái mong đợi thay vì ngủ một khoảng cố định. Lưu bằng chứng tại bước sai đầu tiên.
4. Khi lỗi, phân biệt lỗi sản phẩm, dữ liệu thử và cách định vị. Đọc lại điều kiện xác nhận sau sửa rồi chạy lại toàn bộ nhóm.

Giữ nguyên tiêu chí đã chốt khi sửa phép thử. Tách lỗi định vị phần tử, lỗi khởi tạo và sai hành vi sản phẩm.

Với giới hạn theo từng dòng, thử dưới ngưỡng, bằng ngưỡng, thao tác vượt ngưỡng, đổi dòng và tải lại. Kiểm tra cả lời báo, khả năng bấm và dữ liệu đã ghi. Phân biệt điều kiện định vị thất bại vì giao diện đang ẩn với lỗi gốc làm mất kết quả.

## Bàn giao và nghiệm thu

Kịch bản chạy được, dữ liệu khởi tạo, kết quả từng bước và bằng chứng về lỗi nếu có.

**Điều kiện đạt**  
Từ trạng thái sạch có thể chạy lại độc lập. Test phát hiện được bản sai, đạt trên bản đúng và không bỏ kiểm tra dữ liệu sau tải lại.

**Điểm dừng**  
Nếu môi trường chưa sẵn sàng, đánh dấu chưa thử. Không bỏ qua bước hỏng hoặc nới điều kiện để tạo kết quả đạt.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
- Khi cần thử trên dữ liệu minh họa, mở [giỏ hàng cục bộ](assets/gio-hang.html) trong hồ sơ trình duyệt thử riêng. Xem [các ca thử](references/vi-du.md).
