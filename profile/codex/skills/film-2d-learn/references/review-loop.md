# Review có tiêu chí và bằng chứng

## Ba cửa kiểm

**Cửa kỹ thuật:** render thành công, frame/audio đủ, không NaN/blank ngoài chủ ý, deterministic, asset/phiên bản đúng, font và lời rõ, metadata đầu ra đúng brief. Dùng công cụ Lemo/FFmpeg và lưu kết quả thật.

**Cửa hình và chuyển động:** nhận diện, silhouette, scale, ground/contact, grip/occlusion, biểu cảm, khớp, screen direction, lighting và camera. Phóng crop vùng khó nhưng luôn xem lại cả khung để không sửa một chi tiết phá bố cục.

**Cửa kể chuyện:** hook cho thấy câu hỏi/mục tiêu, hành động dẫn tới kết quả, bước ngoặt hiểu được, nhịp nhanh/chậm có chủ đích, payoff có khoảng đọc, âm thanh củng cố cảm xúc. Tiêu chí cảm nhận cần dẫn shot/timecode và lý do; điểm số tùy chọn, không thay bằng chứng.

Blocker: sai nhận diện, sai dữ kiện then chốt, mất/nhảy chủ thể, lời không nghe/đọc được, thiếu đoạn/audio, file không chạy. Major: hành động khó hiểu, camera che sự kiện, continuity sai, nhịp không đọc được gag. Minor: chi tiết trang trí không ảnh hưởng ý nghĩa. Ưu tiên blocker trước, rồi điểm ảnh hưởng nhiều shot.

## Bộ cảnh chuẩn

Dùng tiêu chí trong `benchmarks.json` của kênh. Lệnh `init` tạo bộ khởi đầu; mỗi lần đánh giá cần bằng chứng trên bản render.

Một revision benchmark có thể điều chỉnh để phù hợp phim không nhân vật/không lời; ghi rõ lý do và phiên bản trước khi chạy. Không xóa test vừa fail để promote lesson. Nếu chỉ sửa một domain, có thể dùng các bằng chứng benchmark cũ còn hợp lệ với cùng baseline; phải ghi đã chạy lúc nào và vì sao input không đổi.

## Bài học đủ tốt

Ví dụ: “Khi nhân vật trao cốc trong lúc camera pan, prop dùng world transform của socket bàn tay cho tới frame chuyển owner; tránh gán screen x/y. Đã thử thuận/ngược hướng và một cốc kích cỡ khác.” Đính kèm strip trước/sau và kiểm benchmark.

Không đủ: “Từ nay làm đẹp hơn”; “mọi cảnh cần bốn camera move”; “một video nhiều view nên mọi kênh phải dùng palette này”. Không lưu toàn bộ hội thoại vào SKILL; đẩy rule chỉ khi nó thay đổi quyết định hữu ích, giữ ví dụ sai để phòng hồi quy.

## Version, rollback và đo hiệu quả

Giữ source trong Git, channel.json có version, phim pin hash/nội dung snapshot. Lesson lưu candidate → accepted/superseded/rejected; muốn hủy accepted thì cập nhật có lý do, giữ bản cũ trong Git và pin phim đã dựng. Không sửa ngược artifact đã bàn giao. Nếu promote chỉ là lesson, STYLE không đổi; muốn đổi STYLE phải qua flow riêng.

Sau mỗi phim ghi tối đa vài cải thiện có tác động cao: lỗi lặp lại, cảnh khó, tỉ lệ asset tái dùng, số vòng sửa, thời gian render, phản hồi người xem có thật. So cùng loại phim; không hứa chỉ số hấp dẫn hoặc tăng trưởng chưa đo.
