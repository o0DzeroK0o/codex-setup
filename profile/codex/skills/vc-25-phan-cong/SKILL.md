---
name: vc-25-phan-cong
description: "Lập kế hoạch phân việc giữa một agent, các tác vụ khảo sát độc lập và nhiều agent phối hợp. Dùng khi cần phân định đầu ra, quyền, chi phí trao đổi và người tích hợp."
---

# QT25 · Phân công agent

Phân việc chỉ khi từng phần có thể bàn giao và kiểm tra với chi phí hợp lý.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Mục tiêu và thời hạn
- Các phần việc và phụ thuộc
- Quyền, ngân sách và người tích hợp

## Cách thực hiện

1. Liệt kê đầu ra từng phần, dữ liệu cần nhận, tệp có thể sửa và ai dùng kết quả tiếp theo.
2. Vẽ quan hệ phụ thuộc. Đánh dấu phần chỉ đọc, phần trùng tệp và quyết định cần thống nhất trước.
3. Giữ một agent cho chuỗi phụ thuộc chặt. Khi tách được đầu ra, đề xuất phân vai. Chỉ thực sự ủy quyền khi có chỉ định và công cụ phù hợp.
4. Quy định định dạng trả về, hạn mức chung và cách ghép. Đánh giá lại nếu mất nhiều thời gian chờ hoặc sửa xung đột.

Khi có nhiều vai, giữ một đầu mối nhận kết quả, kiểm bằng chứng và trả lời người dùng. Trả ca sai cho đúng người phụ trách qua đầu mối, giữ mã ca và kiểm lại trên bản mới trong hạn mức. Dừng khi thiếu quyền hoặc chưa đủ bằng chứng để nghiệm thu.

Với kế hoạch nhiều phụ thuộc, có thể dùng [mẫu](assets/plan.json) và [bộ kiểm ngoại tuyến](scripts/check_plan.py) theo [hướng dẫn](references/huong-dan.md). Kết quả chỉ xét khai báo. Kế hoạch hợp lệ không khởi chạy agent hay chứng nhận tính độc lập.

## Bàn giao và nghiệm thu

Sơ đồ phụ thuộc, bảng phân công, quyền mỗi vai trò, người tích hợp và căn cứ chọn cách làm.

**Điều kiện đạt**  
Mỗi phần có một người chịu trách nhiệm, một đầu ra kiểm tra được và nơi tiếp nhận. Tổng quyền và chi phí trong giới hạn.

**Điểm dừng**  
Nếu chưa được phép giao việc cho agent khác, chỉ lập phương án và làm tuần tự trong phạm vi hiện có.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
