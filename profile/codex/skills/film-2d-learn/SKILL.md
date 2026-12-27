---
name: film-2d-learn
description: "Đánh giá phim/tài sản 2D và cải thiện bộ skill bằng bằng chứng trước-sau, benchmark và bài học riêng từng kênh. Dùng sau render, khi sửa lỗi lặp lại hoặc rút kinh nghiệm từ phản hồi; không tuyên bố fine-tuning hay tự học nền."
---

# Học từ phim đã làm

Với job Creator Studio có `film-2d-snapshot.json`, dùng [references/studio-learning.md](references/studio-learning.md) để xuất đề xuất có bằng chứng. Studio giữ kho kênh gốc và xử lý review; không tự ghi lên kho đó từ phiên sản xuất.

Đọc channel snapshot, STYLE, brief và kết quả thật. Dùng [references/review-loop.md](references/review-loop.md). Không ghi một sở thích thành quy tắc phổ quát; không dùng điểm số tự chấm làm bằng chứng duy nhất.

## Vòng cải thiện

1. **Quan sát:** xem full speed với tiếng, contact sheets và vùng chuyển động quan trọng; đối chiếu mục tiêu của shot. Ghi frame/timecode, hiện tượng, tác động tới người xem, mức nghiêm trọng và độ chắc chắn. Tách lỗi kỹ thuật, vấn đề đạo diễn và sở thích.
2. **Giả thuyết:** nêu nguyên nhân có thể kiểm và thay đổi nhỏ nhất có ý nghĩa.
3. **Thử:** giữ input/seed/duration/framing phù hợp để so A/B; lưu before, after và thông số. Test thêm tình huống ngoài đúng shot đã sửa để bắt overfit.
4. **Đánh giá:** chạy bộ benchmark của kênh, kiểm nhận diện và thời gian/chi phí nếu liên quan. Phân biệt pass, fail, not-run và n/a có lý do; không biến not-run thành pass. Một lỗi blocker vẫn chặn dù trung bình điểm cao.
5. **Lưu candidate:** dùng helper bên dưới; bài học có phạm vi áp dụng/ngoại lệ, phiên bản nguồn và bằng chứng thật. Candidate chưa được tự dùng như luật ổn định.
6. **Chấp nhận hoặc loại:** chỉ promote khi review đã chấp nhận và benchmark liên quan đều đạt. Chỉnh nhận diện hoặc style đã chốt cần quyết định của người dùng nếu chưa có ủy quyền. Bài học kỹ thuật trong phạm vi đã giao có thể tự chấp nhận sau kiểm chứng. Ghi người/cách review trung thực.
7. **Lần sau:** đọc accepted lessons của đúng kênh, chọn phần phù hợp shot. Nếu bằng chứng mới bác bỏ, đánh dấu superseded/rejected cùng lý do và giữ lịch sử; không xóa kết quả bất lợi. Rule dùng chung chỉ được cập nhật khi nhiều tình huống/kênh chứng minh và có test hồi quy.

## Công cụ ký ức

Dùng Python 3.11+ và chạy `python scripts/film_memory.py --help` để chọn thao tác. Thêm `--help` sau tên thao tác để xem đối số. Giữ bộ nhớ riêng cho từng kênh.

Dùng [mẫu lesson](assets/lesson-template.json). Chỉ ghi pass sau khi xem bằng chứng. Creator Studio gọi helper qua adapter riêng. Khi sửa STYLE/channel/benchmark, ghi phiên bản rồi tạo candidate mới.

## Giới hạn tự động

Tự chạy vòng này khi một nhiệm vụ phim/review đang được giao; không tạo lịch nền. Không gửi feedback riêng tư sang kênh khác. Analytics chỉ là tín hiệu: ghi cửa sổ quan sát, mẫu số/lượt hiển thị, chủ đề và khác biệt phân phối; không kết luận đổi góc máy gây tăng retention từ một video. Nếu chưa có dữ liệu khán giả, ghi rõ đây là review sản xuất.
