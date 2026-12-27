---
name: vc-09-giu-hanh-vi
description: "Viết characterization test hoặc lập đường cơ sở khi refactor phải giữ nguyên hành vi. Cố định dữ liệu và thời gian, tách lỗi đã biết khỏi chuẩn cần bảo toàn."
---

# QT09 · Bảo toàn hành vi

Bảo toàn các kết quả đã được duyệt khi thay đổi cách tổ chức mã.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Chức năng cần giữ
- Bộ dữ liệu và môi trường cố định
- Phần có thể thay đổi

## Cách thực hiện

1. Chọn ca thông thường, ca đúng ngưỡng và ca ngoài ngưỡng. Cố định thời gian, dữ liệu và thứ tự.
2. Chạy bản cũ, lưu kết quả và xác nhận hành vi nào phải giữ. Tách lỗi đã biết khỏi kết quả chuẩn.
3. Viết test đối chiếu kết quả đã duyệt. Chạy trên bản cũ trước khi đổi cấu trúc.
4. Đổi từng phần, chạy lại cùng dữ liệu và so sánh các khác biệt có ý nghĩa.

## Bàn giao và nghiệm thu

Bảng trước và sau, test bảo toàn hành vi cùng danh sách sai lệch đã được giải thích.

**Điều kiện đạt**  
Test đạt trên bản cũ và bản mới cho mọi hành vi cần giữ. Có ca sát ngưỡng để phát hiện thay đổi điều kiện.

**Điểm dừng**  
Nếu bản cũ trái đặc tả, ghi thành lỗi riêng. Không đưa kết quả sai vào bộ chuẩn.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
