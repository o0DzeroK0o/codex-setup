---
name: vc-17-chon-co-che
description: "Chọn cách tái sử dụng một công việc lặp lại khi chưa rõ nên dùng hướng dẫn, prompt mẫu, skill, script, hook hoặc agent riêng. Đánh giá theo cách kích hoạt và quyền."
---

# QT17 · Chọn cơ chế tái sử dụng

Chọn cơ chế đơn giản nhất đáp ứng đúng cách kích hoạt, quyền và mức phán đoán cần thiết.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Thao tác lặp lại
- Ai kích hoạt và lúc nào
- Quyền và mức phán đoán

## Cách thực hiện

1. Tách quy ước luôn đúng khỏi yêu cầu chỉ phát sinh khi có sự kiện hoặc người dùng chủ động gọi.
2. Chọn hướng dẫn dự án cho quy ước, prompt cho yêu cầu ngắn, skill cho quy trình nhiều bước cần tài nguyên.
3. Làm trọn một đơn vị và giữ kết quả đối chứng. Nếu còn lặp và đáng công bảo trì, tự chọn công cụ sẵn có hoặc viết script nhỏ cạnh Skill hay trong dự án được phép. Đưa quy tắc xác định vào mã, giữ quyết định theo ngữ cảnh trong Skill. Chạy lại đơn vị đầu và ca sai, so đầu ra, diff và test trước khi áp dụng rộng. Chỉ xét hook khi cần kích hoạt theo sự kiện và đã xác minh quyền cùng cơ chế. Chỉ tách agent khi cần vai trò, ngữ cảnh hoặc quyền riêng.
4. So sánh hai phương án gần nhất bằng cùng một ca đúng và một ca không nên kích hoạt.

Với thay đổi theo cú pháp, thử một mẫu thủ công rồi dùng công cụ hiểu cây cú pháp khi phù hợp. Chạy thử trên bản sao, so diff, kiểm ca không được đổi và chạy lần hai để phát hiện sửa lặp.

Khi phân luồng bằng nhãn hữu hạn, so với luật đơn giản trên cùng dữ liệu. Chọn ngưỡng theo hậu quả sai và kiểm trên tập riêng. Chưa có ngưỡng đã kiểm, nhãn lạ, điểm thiếu hoặc dưới ngưỡng thì giữ ca để rà soát. Không suy ra quyền hành động từ điểm. Dùng [bộ đo ngoại tuyến](scripts/route_eval.py) và [mẫu có nhãn](assets/phan-luong.json) để kiểm cách tính.

Đọc đồng thời `routed/total`, `wrong/routed` và số giữ lại theo từng nhãn. Khi không chuyển ca nào, tỷ lệ sai trong số đã chuyển không xác định. Với mẫu kèm theo, ngưỡng 0,8 chuyển 4/6 và sai 1/4. Ngưỡng 0,9 chuyển 3/6 và sai 1/3. Dùng ví dụ để kiểm cách tính, không lấy làm ngưỡng mặc định.

## Bàn giao và nghiệm thu

Phiếu lựa chọn nêu cơ chế, tác nhân kích hoạt, lý do, quyền, phương án dự phòng và phép thử.

**Điều kiện đạt**  
Có người hoặc sự kiện chịu trách nhiệm khởi chạy, tiêu chí thành công và trường hợp bắt buộc bỏ qua.

**Điểm dừng**  
Nếu chưa thể mô tả bước thực hiện thành công bằng tay, giữ quy trình thủ công để thu ví dụ trước.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
