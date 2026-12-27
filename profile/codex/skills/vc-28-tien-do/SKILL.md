---
name: vc-28-tien-do
description: "Điều phối dự án chạy qua nhiều phiên bằng bảng trạng thái có phụ thuộc, mốc đã kiểm chứng và việc đang chờ. Dùng khi cần chọn chặng sẵn sàng tiếp theo trong kế hoạch dài."
---

# QT28 · Tiến độ nhiều phiên

Tiếp tục công việc dài mà không bỏ bước nghiệm thu hoặc phụ thuộc vào trí nhớ hội thoại.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Các chặng và phụ thuộc
- Vị trí lưu trạng thái, phiên bản và quyền
- Tiêu chí hoàn thành và giới hạn mỗi chặng

## Cách thực hiện

1. Lập danh sách chặng nhỏ với trạng thái chưa làm, đang làm, bị chặn hoặc đã kiểm chứng. Ghi điều kiện bắt đầu và người nhận.
2. Chọn một chặng đủ đầu vào. Ghi phiên bản gốc, giới hạn và phép thử trước khi triển khai.
3. Chỉ chuyển sang đã kiểm chứng sau khi chạy thử và lưu bằng chứng. Nếu chưa đạt, giữ đang làm hoặc ghi lý do bị chặn.
4. Khi nối phiên, đọc lại mốc cùng bằng chứng. Nếu bản mã thay đổi làm bằng chứng cũ mất hiệu lực, thử lại trước khi giao chặng phụ thuộc.

Tận dụng bảng tiến độ hiện có. Không tự bật lịch hoặc khởi chạy các phiên khác.

## Bàn giao và nghiệm thu

Bảng tiến độ từng chặng có trạng thái, phiên bản, bằng chứng, lý do chặn, bước tiếp và người nhận.

**Điều kiện đạt**  
Từ bảng có thể xác định ngay việc sẵn sàng tiếp theo. Mọi mục đã kiểm chứng đều có kết quả truy cập lại được.

**Điểm dừng**  
Nếu hết thời gian, ghi trạng thái thực và bước tiếp theo. Chưa xác nhận dữ liệu lưu thì chưa đóng chặng lưu đơn.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
