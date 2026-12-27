---
name: vc-06-huong-dan-du-an
description: "Soạn hoặc rà hướng dẫn dự án cho coding agent như AGENTS.md, CLAUDE.md hoặc GEMINI.md khi có thao tác lặp lại đã được xác minh. Tách chỉ dẫn theo thư mục khỏi quyết định tạm thời."
---

# QT06 · Hướng dẫn dự án

Biến thao tác kiểm tra lặp lại thành chỉ dẫn ngắn, đúng phạm vi và có thể chạy lại.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Công việc lặp lại
- Vị trí áp dụng và hướng dẫn hiện có
- Cách kiểm tra cùng quyền thay đổi

## Cách thực hiện

1. Đọc quy ước hiện hành và xác định phần nào áp dụng toàn dự án, phần nào chỉ thuộc một thư mục.
2. Tìm lệnh thật từ tài liệu hoặc cấu hình. Nếu được phép chạy, thử từ đúng thư mục và ghi điều kiện môi trường.
3. Thử một đầu vào hợp lệ và một lỗi có kiểm soát để biết lệnh phân biệt được hai trường hợp.
4. Viết chỉ dẫn gồm lúc dùng, nơi chạy, cách đọc kết quả và việc làm nếu thất bại. Chỉ ghi tệp khi được phép.

Tuân thủ hướng dẫn đang có hiệu lực. Chỉ khởi tạo kho mã hay sửa quy tắc cá nhân khi được giao. Giữ quy ước trong hướng dẫn, đưa điều kiện máy kiểm được vào API, lint hoặc kiểm tra lúc chạy. Khi cần kích hoạt tự động, xác nhận sự kiện và công cụ thực sự được môi trường hỗ trợ trước khi chọn hook. Phân biệt việc kiểm bằng tay với bằng chứng tự chạy.

## Bàn giao và nghiệm thu

Đoạn hướng dẫn có phạm vi, lệnh đã xác minh, kết quả mong đợi và dấu hiệu thất bại.

**Điều kiện đạt**  
Người khác làm theo từ phiên mới, dùng đúng công cụ và phát hiện được lỗi mẫu. Có bằng chứng thử lại trước khi công bố.

**Điểm dừng**  
Nếu chỉ có quyền đề xuất, trả bản nháp. Không sửa hướng dẫn toàn cục hay tự thiết lập dự án.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
