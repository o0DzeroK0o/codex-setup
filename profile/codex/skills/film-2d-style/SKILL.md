---
name: film-2d-style
description: "Xây hoặc cải thiện phong cách phim 2D riêng cho từng kênh bằng gom mẫu, đo thông số, thử cảnh và so sánh. Dùng khi lập style bible, phân tích ảnh/video tham chiếu hay phát triển style cá nhân cùng Lemo-Opuscar; không tự đổi nhận diện kênh đang dùng."
---

# Phòng phong cách 2D

Biến nhận xét thành một quyết định có thể kiểm: nguồn tham chiếu nào, đặc điểm nào, đo bằng gì, áp dụng cho đâu, chấp nhận sai lệch bao nhiêu. Đọc [references/measurement.md](references/measurement.md) khi phân tích mẫu; dùng [assets/reference-card.json](assets/reference-card.json) để lưu kết quả thực.

## Quy trình

1. Đọc hồ sơ kênh hiện hành, bản STYLE đã chốt và brief. Phân biệt logo, mascot, nhân vật tập phim và mẫu chuẩn chất lượng. Mẫu của kênh A không trở thành nhân vật/màu của kênh B.
2. Gom mẫu đủ để phân biệt quy tắc lặp lại với ngoại lệ; khởi đầu 6–12 mẫu đa dạng khi có nguồn, mở rộng khi bằng chứng chưa đủ. Ghi nguồn, timecode/frame, vùng crop, kích thước, quyền sử dụng nếu đưa vào phim. Một đoạn hướng dẫn chỉ có thể chứng minh quy trình, không thay một tập dữ liệu thị giác đại diện.
3. Đo hoặc ghi rõ là ước lượng. Dùng đơn vị chuẩn hóa theo đầu, chiều cao chủ thể, khung hình hoặc thời gian hành động; giữ median/range và mẫu ngoại lệ. Không điền con số tưởng tượng vào ô `measured`.
4. Viết style bible: essence, vật liệu/nét, màu/ánh sáng, type, motion, camera, sound, signature moves, pitfalls, engine, variation space. Tách bất biến nhận diện khỏi tham số thử nghiệm và biến thể theo tập phim.
5. Chọn một technique base thực của Lemo, đọc STYLE đầy đủ. Nếu essence khác, xây từ blank page thay vì sửa gượng base. Tạo style frame và một cảnh khó bằng công cụ thật trước khi nhân rộng.
6. So sánh A/B cùng nội dung, framing, seed và kích thước. Mỗi vòng thử một giả thuyết hoặc một nhóm tham số phụ thuộc nhau; chỉ đổi tối đa vài biến để còn biết nguyên nhân.
7. Đánh giá tính nhận diện, khả năng đọc, biểu cảm, tương tác đạo cụ, độ nhất quán cả set và thời gian sản xuất. Chốt theo `MY-STYLES.md` nếu lưu style cá nhân; chưa có frame/demo/duyệt thì giữ `draft`.

Khi brief và tham chiếu phù hợp, tranh khắc gỗ màu là một hướng cách điệu có thể thử: mảng màu tách bạch, nét gọn. So sánh với ảnh tham chiếu và các khóa nhận diện; không mặc định áp phong cách này khi brief khác.

## Hợp đồng hồ sơ kênh

Gốc do người dùng/workspace chọn, thông thường `film-2d/channels/SLUG/`:

- `channel.json`: slug/name, version/status, source notes, base, palette và identity locks.
- `STYLE.md`: các quy tắc thật có thể vẽ/render theo; ghi rõ đề xuất chưa chứng minh.
- `references/`: bảng nguồn/đo và mẫu do người dùng cho phép lưu; không nhúng cả video vào skill.
- `benchmarks.json`: tình huống kiểm tra bắt buộc và lý do; tăng/giảm theo nhu cầu đã chứng minh.
- `lessons.json`: ký ức của `film-2d-learn`; không trộn với nguyên liệu chưa được kiểm chứng.

Helper khởi tạo ở skill `film-2d-learn`, `scripts/film_memory.py init ROOT SLUG --name NAME`. Không ghi đè hồ sơ có sẵn. Bản sao dùng cho từng phim phải pin version/hash; không tự lấy latest giữa lúc dựng.

## Phiên bản và phạm vi thay đổi

- Chỉnh diễn xuất, bố cục riêng một phim: ghi tại phim, không tự đổi STYLE kênh.
- Sửa lỗi kỹ thuật được tái hiện: tạo lesson có phạm vi và kiểm benchmark.
- Thay tỉ lệ nhận diện, màu chủ đạo, silhouette, camera grammar: thử trong candidate riêng, cho thấy trước/sau rồi chốt theo yêu cầu người dùng; giữ phiên bản cũ.
- Thay rule dùng chung cho nhiều kênh: cần bằng chứng trên nhiều kênh; không biến một sở thích thành luật toàn bộ hệ thống.

Thiếu mẫu vẫn tạo được draft từ brief, nhưng ghi `proposed`/`estimated` và các bằng chứng cần bổ sung; không tuyên bố đã đo/học phong cách từ dữ liệu chưa xem.
