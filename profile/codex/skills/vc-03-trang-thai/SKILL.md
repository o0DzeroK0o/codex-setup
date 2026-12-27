---
name: vc-03-trang-thai
description: "Dùng khi tên trạng thái hoặc hành động có nghĩa khác nhau giữa giao diện, API và dữ liệu. Lập bảng điều kiện nhận diện, hành động được phép và chuyển trạng thái."
---

# QT03 · Mô hình trạng thái

Để giao diện, dịch vụ và dữ liệu cùng hiểu một thuật ngữ nghiệp vụ.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Đối tượng và thuật ngữ
- Dữ liệu nhận diện trạng thái
- Thao tác và điều cấm

## Cách thực hiện

1. Liệt kê những từ có nhiều nghĩa và tìm nơi giao diện, API, dữ liệu dùng chúng.
2. Lập các tổ hợp trạng thái từ các tín hiệu có thể kiểm tra độc lập.
3. Ghi hành động được phép, hành động bị chặn và kết quả sau chuyển trạng thái.
4. Kiểm tra từng tổ hợp bằng dữ liệu mẫu. Tách quy tắc dùng chung khỏi quyết định riêng của tính năng.

Mô tả thao tác có thể gây mất dữ liệu trên mẫu. Chỉ thay đổi dữ liệu thực trong phạm vi được giao.

Khi thứ tự thao tác có thể phá bất biến, thử một chuỗi ngắn nhất gây sai và một chuỗi đối chứng. Nếu đã cài `lauren-statecheck` và các trạng thái hữu hạn, dùng bộ kiểm đó để tìm đường, rồi phát lại trên mẫu thật. Tách trường hợp mô hình sai khỏi lỗi đã tái hiện. Ghi riêng chuỗi chưa tới trạng thái cuối.

## Bàn giao và nghiệm thu

Bảng thuật ngữ và bảng chuyển trạng thái gồm điều kiện đầu, thao tác, trạng thái sau và ngoại lệ.

**Điều kiện đạt**  
Mỗi tổ hợp có tên duy nhất hoặc được đánh dấu bất thường. Hành động làm mất dữ liệu phải có ý nghĩa rõ và đúng quyền.

**Điểm dừng**  
Nếu chưa chốt “xóa” có bao gồm bản ghi hay không, không thực hiện thay đổi dữ liệu.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
