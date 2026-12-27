---
name: vc-15-doi-chieu-du-lieu
description: "Khi thao tác đúng tức thời nhưng sai sau tải lại hoặc chỉ số giao diện khác dữ liệu gốc, đối chiếu các lớp theo cùng đối tượng, đơn vị và thời điểm."
---

# QT15 · Đối chiếu dữ liệu lưu

Phát hiện sự khác biệt giữa màn hình, giá trị mà công cụ đọc được và trạng thái bền vững.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Ý nghĩa chỉ số trên màn hình
- Nguồn đối chiếu và dữ liệu mẫu
- Hành động thay đổi và cách mở lại

## Cách thực hiện

1. Định nghĩa đơn vị, phạm vi bộ lọc và thời điểm phải khớp cho mỗi chỉ số.
2. Ghi đồng thời giá trị người dùng nhìn thấy, trạng thái máy đọc được và dữ liệu gốc cùng mã đối tượng.
3. Thực hiện thao tác thay đổi, đợi ghi hoàn tất rồi đọc lại từ phiên hoặc trang mới.
4. Thử một trạng thái sai trên bản kiểm tra để xác nhận phép so sánh bắt được sai lệch. Ghi nơi đầu tiên không khớp.

Khi có giới hạn theo nhóm hoặc theo dòng, tạo hai bộ dữ liệu cùng tổng nhưng khác phân bố. So từng khóa, tổng, trạng thái điều khiển và dữ liệu đọc lại. Thử thêm một thông báo độc lập để phát hiện cảnh báo bị che.

## Bàn giao và nghiệm thu

Bảng trước thao tác, sau thao tác và sau mở lại, có giá trị từng nguồn và kết luận.

**Điều kiện đạt**  
Các nguồn khớp theo đúng đơn vị. Ca cố ý sai được phát hiện. Có bằng chứng lưu nếu tính năng yêu cầu duy trì trạng thái.

**Điểm dừng**  
Nếu thiếu bằng chứng sau khi mở lại, chỉ kết luận phần hiển thị tức thời.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
