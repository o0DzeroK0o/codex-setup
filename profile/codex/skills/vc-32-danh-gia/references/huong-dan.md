# QT32 · Đo hiệu quả agent · Hướng dẫn áp dụng

## Chạy lặp và đọc nhật ký trước khi thay công cụ

So sánh hai cấu hình bằng cùng tập đề và nhiều lần chạy. Xem những bước chọn sai tệp, lặp lại công cụ, hết ngân sách hoặc bỏ qua test. Giữ lại thay đổi đem lại kết quả tốt trên chính dự án.

## Quyết định trong trường hợp dễ nhầm

Tính tỷ lệ từ tổng tử số và mẫu số cùng phạm vi. Khi số lượt giữa các cấu hình khác nhau, tách phần có thể đối chiếu và ghi rõ các lượt không so sánh được.

## Cách đối chiếu

Thử thay từng yếu tố, chẳng hạn dùng mô hình khác để review hoặc mô hình nhẹ hơn để chọn ngữ cảnh. Đó là giả thuyết cần đo. Theo dõi cả lỗi bỏ sót, nhận xét sai, thời gian và chi phí.

## Tính lại từ số liệu đã tổng hợp

Chỉ chạy khi có dữ liệu cùng bộ đề, điều kiện thử và đơn vị chi phí. Dùng Python 3.9 trở lên từ thư mục Skill hoặc thay đường dẫn tương đối bằng đường dẫn đầy đủ. Script chỉ đọc JSON và in kết quả. Tách tệp dữ liệu thực khỏi ví dụ trong Skill.

~~~text
python scripts/tinh_chi_so.py assets/vi-du.json
~~~

| Trường | Cách điền |
| --- | --- |
| tasks, repeats | Mã bài không lặp, số lần dự kiến cho mỗi bài |
| mandatory | Các mã phải đạt mọi lượt. Dùng danh sách rỗng nếu không có |
| unit, max_cost_per_pass | Đơn vị chi phí chung và trần mỗi lượt đạt nếu đã quy định |
| configs | Mỗi khóa là một tên cấu hình riêng |
| completed, passed | Hai bảng cùng khóa mã bài. Ghi số lượt thực sự thực hiện và số lượt đạt. Không thay dữ liệu thiếu bằng 0 |
| total_cost | Chi phí của toàn bộ lượt đạt và trượt trong cấu hình |
| review | Có thể bỏ qua. Gồm judged là số nhận xét đã phân xử, correct là số đúng, known là số lỗi chuẩn và found là lỗi chuẩn tìm thấy |

**Cách đọc kết quả**

- pass_rate bằng lượt đạt chia số lượt thực hiện. stable_rate bằng số bài luôn đạt chia tổng số bài.
- cost_per_pass bằng tổng chi phí chia số lượt đạt. within_cap cho biết chi phí mỗi lượt đạt có vượt trần hay không.
- precision bằng correct chia judged. recall bằng found chia known. Gộp nhận xét lặp trước khi đếm và chỉ so sánh cùng phạm vi. Khi gộp nhiều lượt, ghép mã lượt với mã lỗi.
- Tỷ lệ ở thang từ 0 đến 1. Giá trị null chỉ dữ kiện không có hoặc phép chia chưa xác định. Đọc failed_mandatory trước khi so chi phí. Công cụ không tự chọn cấu hình.
- Dữ liệu thiếu lượt, trùng khóa, số âm hoặc bộ đếm mâu thuẫn làm script dừng với mã 2. Kiểm tra nhật ký gốc trước khi tính tiếp.

Ví dụ kèm theo dùng dữ liệu giả lập. Với A, kết quả phải có passed bằng 8, attempts bằng 12, stable bằng 2, cost_per_pass bằng 3, precision bằng 0,8 và recall bằng 0,5. Bài 04 nằm trong failed_mandatory ở cả ba cấu hình.

## Bổ sung sau thực hành · 15/12/2026

Bản tính dùng giá trị JSON thập phân chính xác cho điều kiện trần. Kết quả cost_per_pass được làm tròn đến sáu chữ số sau dấu thập phân. Đọc within_cap để phân xử trường hợp sát ranh giới. Nếu không có trần hoặc không có lượt đạt, trường này là null. Không tự thay chi phí thiếu bằng 0.

## Nguồn phương pháp

[V20 · Hamel Husain · 17:59](https://www.youtube.com/watch?v=1yAQxMACq0k&t=1079s) · [V20 · Hamel Husain · 20:43](https://www.youtube.com/watch?v=1yAQxMACq0k&t=1243s) · [V29 · AI Engineer · 09:46](https://www.youtube.com/watch?v=4UtrRVtUN_g&t=586s) · [V29 · AI Engineer · 17:34](https://www.youtube.com/watch?v=4UtrRVtUN_g&t=1054s) · [V30 · AI Engineer · 1:01:47](https://www.youtube.com/watch?v=mR-WAvEPRwE&t=3707s) · [V20 · Hamel Husain · 19:48](https://www.youtube.com/watch?v=1yAQxMACq0k&t=1188s) · [V20 · Hamel Husain · 21:54](https://www.youtube.com/watch?v=1yAQxMACq0k&t=1314s) · [V29 · AI Engineer · 04:58](https://www.youtube.com/watch?v=4UtrRVtUN_g&t=298s) · [V29 · AI Engineer · 15:23](https://www.youtube.com/watch?v=4UtrRVtUN_g&t=923s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.
