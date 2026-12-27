---
name: vc-32-danh-gia
description: "So sánh cấu hình, mô hình hoặc quy trình coding agent trên cùng tập bài có nhiều lượt. Tính tỷ lệ đạt, độ ổn định, chi phí mỗi lượt đạt, precision và recall theo bài bắt buộc."
---

# QT32 · Đo hiệu quả agent

So sánh quy trình trên cùng tập đề, chỉ rõ đánh đổi về độ tin cậy và chi phí.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Cấu hình và điều kiện giữ nguyên
- Bộ đề, số lượt, bài bắt buộc và trần chi phí
- Nhật ký, chi phí và số liệu rà soát

## Cách thực hiện

1. Chốt trước yếu tố thay đổi, điều kiện đạt, quy tắc xử lý lỗi hạ tầng, can thiệp và ngưỡng dừng. Giữ tập đề, số lần và đơn vị phí như nhau.
2. Đối chiếu nhật ký đã có hoặc thực hiện các lượt được giao từ trạng thái sạch. Ghi mã lượt, bài, cấu hình, kết quả, thời gian, chi phí, can thiệp, nguyên nhân và bằng chứng.
3. Tính tỷ lệ lượt đạt, tỷ lệ bài đạt mọi lần và tổng phí chia số lượt đạt. Với review, gộp nhận xét lặp rồi chia số đúng cho số đã phân xử, số lỗi tìm được cho số lỗi chuẩn.
4. Kiểm tra bài bắt buộc trước khi xếp theo tiêu chí khác. Đọc nhật ký thất bại, thử lại trên bài giữ riêng và nêu căn cứ để giữ, đổi hoặc thử thêm.

Nếu chỉ được yêu cầu phân tích nhật ký, dùng dữ liệu có sẵn. Không tạo thêm lượt gọi có phí.

Khi có trần chi phí, so sánh trước khi làm tròn. Với phí thập phân và số lượt đạt dương, so tổng phí với trần nhân số lượt đạt bằng giá trị thập phân chính xác. Thử dưới trần, bằng trần, trên trần rất sát và không có lượt đạt. Không suy luận từ con số đã định dạng.

## Bàn giao và nghiệm thu

Bảng so sánh có tử số, mẫu số, chi phí, kết quả từng bài bắt buộc, lỗi còn lại và quyết định kèm điều kiện.

**Điều kiện đạt**  
Không bỏ lượt trượt, không trộn đơn vị phí, ghi chưa xác định khi mẫu số bằng 0. Chỉ so sánh trực tiếp các lượt đủ dữ liệu và tương đương.

**Điểm dừng**  
Nếu thiếu lượt, sai điều kiện ban đầu hoặc mọi cấu hình đều trượt bài bắt buộc, chưa chọn phương án để áp dụng rộng.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
- Khi có số liệu theo bài, đối chiếu định dạng [JSON ví dụ](assets/vi-du.json) và công thức trong [hướng dẫn](references/huong-dan.md). Có thể dùng [script tính chỉ số](scripts/tinh_chi_so.py) trên tệp đầu vào đã chuẩn bị.
