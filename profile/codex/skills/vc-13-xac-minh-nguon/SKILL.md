---
name: vc-13-xac-minh-nguon
description: "Kiểm tra phát biểu trong video, phụ đề, tài liệu hoặc kiến thức mới trước khi đưa vào Skill. Xác minh nguồn câu trả lời AI, độ mới, bộ nhớ đệm và dấu vết gọi dịch vụ."
---

# QT13 · Xác minh nguồn trả lời

Kiểm tra độc lập độ đúng của câu trả lời và đường dữ liệu đã tạo ra nó.

## Khi nguồn là video, văn bản hoặc kinh nghiệm mới

Nếu nhiệm vụ là thẩm định kiến thức, dùng nhánh này. Các bước thử phiên và truy vấn bên dưới dành cho ứng dụng hỏi đáp.

- Tách phát biểu, xác định mốc hoặc đoạn nguồn và điều kiện áp dụng. Kiểm tra đoạn liền kề. Với lời kể, nêu giả thuyết và cách bác bỏ.
- Đối chiếu với tài liệu phù hợp hoặc tái hiện có ca đối chứng. Ghi rõ điều nguồn nói, phần suy ra, phần đã thử và phần chưa xác minh.
- Bàn giao từng ý kèm nguồn, kết luận, giới hạn và Skill phù hợp. Khi mục tiêu là bổ sung thư viện vc, áp dụng quy trình cập nhật của QT18 nếu có. Chỉ nhận xét về nội dung đọc được.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Nguồn dữ liệu được phép
- Câu có đáp án và câu ngoài phạm vi
- Dấu vết truy cập được

## Cách thực hiện

1. Chốt câu trả lời chuẩn và cách phản hồi khi nguồn thiếu thông tin. Dùng dữ kiện thử mới, không nhạy cảm.
2. Gửi hai câu hỏi từ phiên sạch. Ghi thời điểm, mã yêu cầu, câu trả lời và tài liệu được dẫn.
3. Đối chiếu mã yêu cầu với bước truy xuất, trạng thái bộ nhớ đệm và lời gọi dịch vụ nếu có quyền xem.
4. Thay đổi một dữ kiện trên bản thử rồi hỏi lại. Kết luận riêng về độ đúng, độ mới và bằng chứng gọi dịch vụ.

Dùng dữ liệu thử được phép. Không đưa thông tin xác thực hay nội dung riêng chưa che vào báo cáo.

## Bàn giao và nghiệm thu

Bảng từng câu hỏi có đáp án chuẩn, phản hồi, nguồn thực dùng, dấu vết và kết luận theo từng khía cạnh.

**Điều kiện đạt**  
Dữ kiện có nguồn được trả đúng. Câu ngoài nguồn không bị bịa. Chỉ xác nhận gọi mô hình khi nhật ký tương ứng chứng minh được.

**Điểm dừng**  
Nếu thiếu nhật ký, ghi chưa xác minh đường gọi. Không suy đoán chỉ từ nội dung trả lời.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
