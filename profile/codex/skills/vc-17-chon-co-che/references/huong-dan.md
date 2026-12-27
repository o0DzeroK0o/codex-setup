# QT17 · Chọn cơ chế tái sử dụng · Hướng dẫn áp dụng

## Chọn quy tắc, prompt mẫu, skill hay agent riêng

Quy tắc diễn đạt điều luôn áp dụng trong phạm vi xác định. Prompt mẫu giúp gọi lại một yêu cầu. Skill tập hợp chỉ dẫn, tài nguyên và có thể có script cho một loại việc. Agent riêng có vai trò, hướng dẫn và bộ công cụ phù hợp.

## Quyết định trong trường hợp dễ nhầm

Ước lượng công duy trì khi lệnh, tên tệp hoặc phiên bản thay đổi. Nếu lần nào cũng cần người quyết định có chạy hay không, ưu tiên cơ chế gọi chủ động.

## Cách đối chiếu

Quy tắc nêu chuẩn giao diện. Prompt yêu cầu rà một trang. Skill chứa quy trình kiểm tra giao diện. Agent chuyên review có thể chỉ được cấp quyền đọc.

## Nguồn phương pháp

[V02 · Quang Coder · 02:43](https://www.youtube.com/watch?v=K-uyMNSoFhk&t=163s) · [V22 · Visual Studio Code · 25:15](https://www.youtube.com/watch?v=9PUt81AjfmA&t=1515s) · [V22 · Visual Studio Code · 10:18](https://www.youtube.com/watch?v=9PUt81AjfmA&t=618s) · [V22 · Visual Studio Code · 16:09](https://www.youtube.com/watch?v=9PUt81AjfmA&t=969s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.

## Phân luồng có đối chứng

[Video 5, 22–36 và 71–106 giây](https://www.facebook.com/reel/1092107613901040) và [Jev](https://vercel.com/blog/jev-for-python-engineers) mô tả phân loại nhãn hữu hạn. Theo [hướng dẫn chọn ngưỡng](https://scikit-learn.org/stable/modules/classification_threshold.html), tách dữ liệu chọn ngưỡng với dữ liệu báo kết quả. Bộ đo cục bộ chỉ đánh giá dự đoán đã có. Nó không huấn luyện, hiệu chỉnh xác suất hay gửi tác vụ.

1. Xác định nhãn, người chịu trách nhiệm xử lý ca tồn và hậu quả khi chuyển sai hoặc bỏ sót. Tách mẫu cùng nguồn, bản sao và dữ liệu gần trùng trước khi chia tập.
2. So luật đơn giản và bộ phân loại trên cùng tập. Chọn ngưỡng bằng tập hiệu chỉnh theo ngân sách lỗi từng nhãn và sức chứa hàng chờ. Chốt trước khi đo tập kiểm độc lập. Nếu chưa đạt, giữ rà soát thủ công. Với suy luận mở, đừng ép thành nhãn hữu hạn.
3. Báo tỷ lệ tự chuyển = routed / total, sai trong số chuyển = wrong / routed. Nếu không chuyển gì, tỷ lệ sai chưa xác định. Kiểm riêng số chuyển nhầm sang mỗi nhãn, số bỏ lỡ do chuyển sai và số chờ. Thử lại khi nguồn hoặc phiên bản đổi. Không suy ra hiệu năng hay chi phí từ clip.

[Video 6, 61–79 giây](https://www.facebook.com/reel/1183066720831212) gợi ý codemod theo cú pháp. Chỉ tự động khi mô tả được trước và sau, có thể nhận ra ca phải bỏ qua và có đường phục hồi.
