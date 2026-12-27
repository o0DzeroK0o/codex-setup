# Creator Studio và bộ skill phim

Ứng dụng nạp bộ skill từ `skills/` trong repository. Native video nhận film-2d cùng bốn skill chuyên môn và Lemo; outro nhận bốn skill chuyên môn cùng Lemo, giữ hợp đồng cảnh kết. Thumbnail nạp hướng dẫn ảnh bìa trong `film-2d-assets/references/studio-thumbnail.md` vào prompt tạo ảnh/review. Luồng legacy nhận hướng dẫn dạng văn bản trong context JSON, không được tự chạy lệnh hay ghi tệp từ phiên AI đó.

Mỗi Studio workspace giữ dữ liệu riêng tại `<workspace-data>/film-2d/channels/<slug>/`. Các tệp trong `film-2d/channels/` ở gốc repository là mẫu khởi tạo; sửa mẫu không đồng nghĩa đã sửa hồ sơ đang dùng. Hai mẫu ban đầu được nhập một lần theo mã kênh xác định trong adapter; kênh khác dùng slug suy từ ID cố định, không suy từ tên. Các lesson và bằng chứng thử ở mẫu không được nhập như bài học sản xuất.

Khi phát triển một phong cách đang dùng, xác định đúng workspace ID và thư mục dữ liệu qua cấu hình ứng dụng; sửa đúng hồ sơ đó trong phạm vi người dùng giao. Giữ style draft/candidate cho tới khi có mẫu thực và quyết định chốt. Không tự thay `design` của ứng dụng. Để ảnh bìa dùng thêm quy tắc thị giác của style đã duyệt, đặt phần hướng dẫn ảnh tĩnh trong `channel.json.thumbnail_style`; tránh đưa timeline, camera chuyển động và âm thanh vào đó.

Mỗi job mới lưu snapshot có hash, nhận diện, STYLE, benchmark, accepted lessons và hash phiên bản skill. Runtime chỉ có bản skill dùng chung và snapshot đúng kênh; không có quyền ghi kho kênh gốc. Tác vụ cũ/tiếp tục giữ đầu vào cũ. Source export có `studio-film-2d-snapshot.json`. Bản skill không còn khớp hash không bị thay âm thầm; cần giữ nguồn bản cũ hoặc tạo job mới.

Bài học được gửi theo `film-2d-learn/references/studio-learning.md`. Sau review sản phẩm, Studio nhập candidate và cung cấp bằng chứng trong trang Nhận diện. Các quy tắc được chấp nhận, còn đúng baseline và đúng outputs mới đi vào job sau. Chỉnh nhận diện sẽ làm bài học cũ không còn active; cần đánh giá lại trước khi dùng cho phiên bản mới. Đây là ký ức có kiểm chứng trong ứng dụng, không phải fine-tuning hoặc tự huấn luyện chạy nền.
