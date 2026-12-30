# QT01 · Viết phiếu yêu cầu · Hướng dẫn áp dụng

## Giải thích lý do trước khi nêu giải pháp

Nói rõ người dùng đang gặp trở ngại gì, mục tiêu thay đổi và một tình huống có thể chứng minh mục tiêu đã đạt. Agent dùng lý do này để cân nhắc các phương án khi yêu cầu còn thiếu.

## Quyết định trong trường hợp dễ nhầm

Thử thay giao diện bằng một cách khác. Nếu mục tiêu vẫn đạt, đưa chi tiết giao diện xuống phần gợi ý trừ khi đó là ràng buộc đã duyệt.

## Cách đối chiếu

Thay “thêm ô giảm giá” bằng “người mua cần thấy số tiền phải trả trước khi xác nhận đơn và hiểu vì sao mã bị từ chối”.

## Từ mô tả đến phép đo

Khi nghe “mượt”, hỏi bằng chứng nào sẽ khác giữa hai giả thuyết. Độ trễ phím cần thời điểm nhận đầu vào và phản hồi. Khung hình giật cần phân bố thời gian dựng hình trên cùng đoạn. Giữ tốc độ di chuyển cố định khi so sánh. Xem [bảng theo tình huống](tu-khoa.md) hoặc chạy `python -I -B scripts/terms.py "input buffering"` từ thư mục Skill để chỉ lấy mục cần thiết.

[Lauren về việc nói lại mục tiêu](https://x.com/poteto/status/2116576229319233596) và [pstack về nhận diện vấn đề qua dấu hiệu](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/reframe/SKILL.md) gợi ý phương pháp. Các ví dụ và phép thử ở đây do bộ VC biên soạn.

## Nguồn phương pháp

[V14 · Matt Pocock · 05:43](https://www.youtube.com/watch?v=hX7yG1KVYhI&t=343s) · [V02 · Quang Coder · 12:03](https://www.youtube.com/watch?v=K-uyMNSoFhk&t=723s) · [V07 · OpenAI · 18:40](https://www.youtube.com/watch?v=px7XlbYgk7I&t=1120s) · [V07 · OpenAI · 18:27](https://www.youtube.com/watch?v=px7XlbYgk7I&t=1107s) · [V12 · Microsoft Developer · 22:41](https://www.youtube.com/watch?v=VfBLlAN5zdQ&t=1361s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.
