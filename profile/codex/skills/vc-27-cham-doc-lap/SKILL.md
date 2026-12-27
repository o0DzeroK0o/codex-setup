---
name: vc-27-cham-doc-lap
description: "Thiết kế và áp dụng quy trình generator–evaluator khi người làm và người chấm cần thống nhất tiêu chí trước khi viết mã, giữ đáp án độc lập và xử lý bất đồng."
---

# QT27 · Nghiệm thu độc lập

Ngăn bên viết lời giải tự thay đổi đáp án để được nghiệm thu.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Quy tắc nghiệp vụ và người duyệt
- Ca bắt buộc và điều kiện ban đầu
- Quyền của bên làm, bên chấm

## Cách thực hiện

1. Bên thực hiện đề xuất hành vi, phạm vi và cách chứng minh trước khi viết mã.
2. Bên đánh giá tìm tình huống phân biệt hai cách hiểu. Đưa quyết định nghiệp vụ còn mở cho người chịu trách nhiệm.
3. Lưu phiên bản tiêu chí đã duyệt riêng với lời giải. Bên làm bàn giao bản sửa và bằng chứng của mình.
4. Đánh giá từ trạng thái sạch, ghi bất đồng theo mã ca. Khi người chấm cũng là người làm, ghi rõ giới hạn tính độc lập. Thử lại sau khi sửa.

Tách vai trò trong tài liệu hoặc lần kiểm tra. Việc dùng agent khác cần có chỉ định phù hợp.

## Bàn giao và nghiệm thu

Biên bản có phiên bản tiêu chí, mã bản sửa, chứng cứ từng ca, quyết định và phần còn chờ.

**Điều kiện đạt**  
Không thay đáp án giữa chừng. Mỗi ca được chấm độc lập và có kết quả quan sát. Tiêu chí mới phải được duyệt trước lần chấm mới.

**Điểm dừng**  
Nếu bên làm đã sửa tiêu chí mà chưa được chấp thuận, đối chiếu với bản đã duyệt và tạm giữ quyết định nghiệm thu.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
