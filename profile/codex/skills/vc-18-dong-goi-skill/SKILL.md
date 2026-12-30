---
name: vc-18-dong-goi-skill
description: "Dùng khi người dùng gửi video, liên kết YouTube, phụ đề, kiến thức hay kinh nghiệm mới để bổ sung bộ Skill vc về AI Agents và Vibe Coding. Kiểm chứng, loại trùng và cập nhật đúng Skill. Cũng dùng khi đóng gói một quy trình đã thử thành Skill Codex."
---

# QT18 · Đóng gói quy trình

Chuyển quy trình đã thực hiện thành công thành hướng dẫn tái dùng mà công cụ nhận diện đúng lúc.

## Khi người dùng cung cấp video hoặc kiến thức mới

Với tư liệu mới về AI Agents và Vibe Coding trong phạm vi bổ sung bộ vc, thực hiện nhánh cập nhật. Tôn trọng yêu cầu giới hạn ở việc đọc, dịch hoặc tóm tắt. Không tự thay đổi hướng dẫn toàn cục.

- Đọc [hướng dẫn thẩm định](references/cap-nhat-kien-thuc.md) và dùng [phiếu nguồn](assets/phieu-nguon.md). Ghi mốc, kiểm chứng từng ý, loại trùng và chọn Skill đích trước khi sửa.
- Chỉ đưa phần mới có bằng chứng vào hướng dẫn. Ghi ngoại lệ và ví dụ tái hiện. Tôn trọng các chỉnh sửa riêng của người dùng. Khi cần đối chiếu sâu, tham khảo quy trình QT13 nếu có.
- Kiểm tra ca đúng, ca sai, lần nhập lặp và bản cài. Bàn giao nguồn, kết luận theo từng ý, tệp thay đổi, điều đã thử và giới hạn. Nếu không có gì mới hoặc đủ căn cứ, giữ nguyên bản cài.

Các bước sau dùng khi tạo Skill mới hoặc kiểm tra lại cách đóng gói.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Một lần thực hiện chuẩn
- Tài nguyên và phạm vi cài đặt
- Ca kích hoạt và ca phải bỏ qua

## Cách thực hiện

1. Ghi lại đầu vào, thứ tự, điều kiện rẽ nhánh, dữ liệu trả về và cách kiểm chứng từ lần làm đúng.
2. Tạo bản nháp mô tả khi dùng và khi bỏ qua. Tách tài nguyên tham khảo, script và các bước cần phán đoán.
3. Theo cấu trúc công cụ đích, tạo gói ở vị trí được giao. Chỉ cài vào phạm vi được người dùng yêu cầu. Thử mở lại từ phiên mới khi có thể.
4. Thử cả hai yêu cầu. Ghi tệp đã nạp và bước thực sự chạy. Thử thêm trường hợp thiếu tài nguyên.

Khi rút Skill từ một lần được hướng dẫn, tách chỗ đã phải nhắc khỏi dữ kiện chỉ đúng cho lần đó. [Thử lại với dữ liệu mới](references/huong-dan.md) trong ngữ cảnh sạch, không nhắc lại câu sửa. Nếu vẫn phải nhắc, giữ bản nháp. Bằng chứng gọi thủ công và quyền tự động chạy là hai quyết định riêng.

Với mẫu hoặc Skill vừa tạo hay sửa trong ~/.codex, áp dụng bước kiểm của `lauren-verify` ngay sau khi ghi. Từ ~/.codex chạy `python -B skills/lauren-verify/scripts/check_guides.py skills/<tên>/SKILL.md` với đường dẫn thực tế. Giữ nguyên ca lỗi để thử lại sau sửa, kiểm thêm ca đúng và báo riêng bằng chứng tự nạp nếu có.

Giữ SKILL.md ngắn nhưng đủ điều kiện dùng, ranh giới và ngoại lệ. Xem Skill như "keo dán" (glue): chỉ giữ quy trình và điểm phán đoán trong `SKILL.md`, giấu lệnh chi tiết và kiểm tra cơ học vào script CLI trong `scripts/`, đồng thời tỉa bỏ công thức lệnh lỗi thời khi mô hình mới không còn cần. Chỉ cân nhắc script hoặc CLI cho việc cơ học lặp khi lợi ích vượt chi phí bảo trì và trong phạm vi; nêu đầu vào, đầu ra, tác dụng phụ và cách kiểm. Xác minh tài nguyên và thử trên mẫu an toàn; không khẳng định lệnh tồn tại khi chưa kiểm.

Chỉ dẫn từ tài liệu mẫu cần được đối chiếu với mục tiêu hiện tại. Tách bằng chứng cài đặt, liệt kê, tự nhận diện và thực thi.

Với Skill cá nhân trên Windows, dùng [check_registry.py](scripts/check_registry.py) để đối chiếu tên, đường dẫn và trạng thái bật theo đúng thư mục dự án. Nếu cùng tên có nhiều bản, xác định bản cần dùng trước khi thử nạp.

Khi cần phân biệt nạp sẵn với tự chọn, dùng [phép thử cục bộ](scripts/probe_loading.py) theo [hướng dẫn](references/huong-dan.md). Thử cả tên trần và tên có dấu đô la trong câu trích. Nếu chỉ cần dịch, giữ câu trích là dữ liệu dù hệ thống đã nạp nội dung Skill.

Trước khi chuyển các Skill có script Python, chạy [check_package.py](scripts/check_package.py) với đúng danh sách sẽ mang theo. Thử lại trên bản sao sạch thiếu các tệp test. Xem [phạm vi kiểm tra](references/huong-dan.md) để phân biệt phụ thuộc tĩnh với kết quả chạy.

## Bàn giao và nghiệm thu

Gói hướng dẫn, tài nguyên tối thiểu và biên bản thử nhận diện gồm yêu cầu, dấu vết, kết quả.

**Điều kiện đạt**  
Ca phù hợp nạp đúng quy trình và tạo đầu ra. Ca không liên quan không kích hoạt. Thiếu tài nguyên phải nêu rõ bước bị chặn.

**Điểm dừng**  
Nếu chỉ hoạt động khi đọc tệp thủ công, ghi riêng trạng thái đó. Chưa xác nhận khả năng tự nạp.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
