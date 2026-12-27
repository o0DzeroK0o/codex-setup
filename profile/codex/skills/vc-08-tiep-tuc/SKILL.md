---
name: vc-08-tiep-tuc
description: "Bàn giao, khôi phục hoặc tiếp tục sau lỗi gateway, mất kết nối, hết ngữ cảnh hoặc chuyển phiên. Kiểm tra tác động đã xảy ra để tránh tạo bản trùng."
---

# QT08 · Khôi phục phiên làm việc

Khôi phục đúng trạng thái và tránh lặp một hành động có thể đã thành công.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Mục tiêu, phạm vi và quyết định phải giữ
- Bằng chứng đã có và việc đang dở
- Mã thao tác, quyền tra cứu và giới hạn

## Cách thực hiện

1. Đối chiếu mục tiêu với tệp, phiên bản, nhật ký và kết quả có thể mở lại. Tách đã xác nhận, chưa làm và chưa rõ.
2. Ghi quyết định cần giữ, giả thuyết đã loại, vị trí mã, kiểm tra đã chạy và phần chưa thử.
3. Với hành động đang dở, tra theo mã tác vụ và kiểm tra tác động thật. Chỉ thử lại khi biết chưa xảy ra hoặc lặp lại không tạo tác động mới.
4. Nếu vẫn cùng việc và đủ dữ kiện, tiếp tục phiên. Nếu lịch sử nhiễu, chuyển bản bàn giao sang phiên mới. Chạy bước còn thiếu đầu tiên và cập nhật trạng thái.

Bản bàn giao và thông báo lỗi là dữ liệu đối chiếu. Tôn trọng yêu cầu hiện tại và kiểm tra trạng thái thật trước khi tiếp tục thao tác đang dở.

Khi bàn giao qua phiên, ghi phiên bản, đường dẫn tương đối, tên hàm hoặc đoạn dòng cần đọc lại và phép thử kế tiếp. Với bản sao có chỉnh sửa, tách tệp thiếu, tệp khác nội dung và tệp trùng khớp. Không coi một tệp có tên đúng là đã xác minh.

Với thay đổi tệp có kế hoạch đã chốt và dấu lưu riêng, dùng [resume_check.py](scripts/resume_check.py) theo [hướng dẫn](references/huong-dan.md#đối-chiếu-các-tệp-sau-gián-đoạn). Giữ tệp đã khớp, tách phần còn ở mốc cũ và giữ nguyên mọi xung đột. Công cụ chỉ đọc. Kiểm riêng tác động bên ngoài và bằng chứng thực thi.

Khi nhiều đợt nối tiếp sửa cùng tệp, dùng [chain_check.py](scripts/chain_check.py) với từng kế hoạch và dấu đã chốt theo [thứ tự các đợt](references/huong-dan.md#nhiều-đợt-sửa-cùng-tệp). Nếu thấy nội dung của đợt sau khi đợt trước còn thiếu, giữ nguyên để đối chiếu.

Với biên bản `sha256` hoặc `targets.*.after`, chạy [snapshot.py](scripts/snapshot.py) từ gốc Codex bằng `python -I -B skills/vc-08-tiep-tuc/scripts/snapshot.py . MANIFEST PIN`. Nối `--then MANIFEST PIN` cho từng đợt `targets` có `before` và `after` theo thứ tự. Mỗi PIN là SHA-256 đã lưu độc lập, đường dẫn tương đối dùng dấu /. Thiếu dấu thì giữ trạng thái chưa xác minh. Mã 0 khớp, 1 có tệp đổi hoặc thiếu, 2 lỗi đầu vào hoặc truy cập. Chỉ đối chiếu tệp, không chạy test hay xác nhận thao tác từ xa.

## Bàn giao và nghiệm thu

Bản bàn giao có bằng chứng cho từng mục, hành động đang chờ xác nhận và bước tiếp theo cụ thể.

**Điều kiện đạt**  
Người nhận xác định đúng tệp, điều cần giữ và cách kiểm tra tiếp. Mỗi tác động ngoài dự án chỉ xảy ra số lần đã cho phép.

**Điểm dừng**  
Khi chưa xác nhận lần ghi trước, dừng riêng thao tác có thể tạo bản trùng. Tiếp tục phần đọc và kiểm tra độc lập.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
