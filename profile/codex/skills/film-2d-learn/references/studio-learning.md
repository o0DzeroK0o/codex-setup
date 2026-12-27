# Bài học từ một tác vụ Creator Studio

Khi có `film-2d-snapshot.json`, dùng đúng snapshot do Studio cung cấp. Không truy cập kho kênh gốc. Studio chỉ nạp bài học accepted còn đúng baseline, và chỉ theo outputs phù hợp sản phẩm.

Sau một cải thiện được kiểm chứng, ghi `film-2d-learning.json` tại gốc dự án. Nếu không có bằng chứng so sánh thật, ghi `lessons: []`; hoàn tất phim không có nghĩa đã chứng minh một bài học mới. Bản nháp phong cách không tự trở thành approved.

```json
{
  "snapshot_sha256": "sha256 lấy từ snapshot",
  "channel_id": "channel.channel_id lấy từ snapshot",
  "lessons": [{
    "id": "prop-contact-v1",
    "domain": "prop",
    "outputs": ["video"],
    "finding": "Hiện tượng và frame/timecode cụ thể",
    "change": "Thay đổi có thể tái lập",
    "rule": "Quy tắc hẹp có bằng chứng",
    "applies_when": "Tình huống được thử",
    "not_for": "Ngoại lệ hoặc điều chưa kiểm",
    "evidence": [
      {"role": "before", "path": "film-2d-evidence/before.png"},
      {"role": "after", "path": "film-2d-evidence/after.png"},
      {"role": "review", "path": "film-2d-evidence/review.json"}
    ]
  }]
}
```

`domain`: character/environment/prop/camera/motion/story/edit/sound/typography/pipeline. `outputs`: video/outro/thumbnail; phiên outro chỉ đề xuất cho outro. Before/after là tệp PNG/JPG/MP4/WAV khác nhau, tối đa 64 MB, bên trong `film-2d-evidence/`, không dùng symlink. Review JSON dưới 128 KB ghi phép thử, quan sát, kết quả pass/fail/not-run và giới hạn. Với chuyển động/âm thanh, ảnh tĩnh không đủ bằng chứng. Không đưa thông tin tài khoản hay cấu hình runtime vào bằng chứng.

Studio nhập thành candidate sau khi sản phẩm đạt luồng kiểm tra hiện có; review tự viết không cấp quyền accepted. Người dùng xem before/after và kiểm từng benchmark phù hợp trong trang Nhận diện để chấp nhận. Không tick pass cho điều chưa kiểm. Chấp nhận phim khác với chấp nhận một quy tắc dùng lại. Khi style/nhận diện thay đổi, bài học cũ không tự áp vào baseline mới.
