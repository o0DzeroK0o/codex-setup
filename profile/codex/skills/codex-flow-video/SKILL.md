---
name: codex-flow-video
description: Dùng Codex làm video DIY dọc 10 cảnh trên Google Flow, đồ thủ công và affiliate, từ mô hình, ảnh chuẩn, Character tới ghép nhạc và xuất phim. Cũng nhận video Flow ngắn, thoại, quảng cáo, Tool và sửa cảnh.
---

# Đạo diễn Google Flow trong Codex

Gọi bằng `$codex-flow-video Làm DIY hoa giấy cam, cho tôi duyệt mô hình trước.` Dùng công cụ Flow được cấp quyền trong phiên, nếu thiếu thì dùng trình duyệt Codex. Xác nhận đúng tab, project và tài khoản qua giao diện. Ghi đường dẫn tuyệt đối tới sơ đồ, bảng ảnh, mẫu giọng và MP4 để người dùng xem tại mỗi mốc. Chạy Python và FFmpeg tại máy, kiểm tệp tải trước khi ghi đã nhận. Nếu phiên không có trình duyệt thì lập hồ sơ và lô ngoại tuyến, nêu rõ bước cần trình duyệt.

Xem [mô hình mẫu](examples/mo-hinh-hoa-giay.html) để trình bước 1. Mở [hướng dẫn sử dụng](HUONG-DAN.md) khi cần cài.

## Mỗi phim một dự án Google Flow

- Trả lời bằng tiếng Việt. Khi được giao dựng một phim mới, tạo đúng một **Dự án mới**, đặt tên theo tập và lưu liên kết vào `kich-ban.md` trong thư mục phim ở workspace. Không tự nối phim mới vào dự án vừa mở. Nếu người dùng chỉ rõ dự án thì dùng đúng liên kết đó. Sửa, tiếp tục, thay cảnh, xuất lại cùng phim thì vào lại dự án đã lưu, kiểm thư viện và lượt đang chạy, giữ nguyên dự án cũ. Khi chỉ soạn prompt, lập kế hoạch hay xem chi phí thì làm đúng phạm vi đó.
- Phiên đã được phép dùng credit sẵn có cho việc dựng phim thì áp dụng quyền ấy, dùng `--existing-credits` khi lập lô. Không yêu cầu nhập trần số hay duyệt lại dự toán. Hiển thị giá trên giao diện nếu có, tách giá dự kiến và khoản thực tế đã xác nhận. Tôn trọng trần do người dùng chủ động nêu. Quyền dùng credit tách biệt với duyệt hình và giọng. Không tự mua, nâng gói, đổi tài khoản hoặc cấp quyền vĩnh viễn. Nếu chưa được phép, xin phép cho lô cụ thể trước thao tác tiêu credit. Dừng khi thiếu quyền, hết quota hoặc cần người dùng xác thực.

## Giữ đúng nhân vật trong mọi kịch bản

Áp dụng [kiểm tra ảnh tham chiếu](references/lien-tuc.md) trước khi tạo hình, khi đổi góc và trước khi tạo video, kể cả cảnh không lộ mặt, cảnh sản phẩm, hội thoại và Tool. Gắn ảnh của đúng người cho mọi bộ phận nhìn thấy, kể cả bàn tay trong ảnh vật liệu. Giữ một hồ sơ riêng theo người và bộ đồ. Đối chiếu ảnh thật đặt cạnh nhau. Không dùng ảnh sai hoặc ảnh dẫn xuất chưa kiểm lại. Khi người dùng chỉ ra lỗi, sửa cả nguồn và mọi khung bị ảnh hưởng trong cùng dự án.

## Khi làm DIY, đồ thủ công hoặc DIY affiliate

Đây là quy trình mặc định cho một tập DIY. Đọc [Quy trình DIY](references/diy.md), [Mẫu prompt](references/mau-cau-lenh.md) và [Thao tác Flow](references/thao-tac-flow.md) trước khi tạo. Không dùng kế hoạch ba cảnh minh họa của nhánh khác. Với yêu cầu rút gọn rõ ràng, điều chỉnh theo đề bài, ghi khác biệt. Đừng tự bỏ bước duyệt chỉ vì đã có quyền dùng credit.

1. **Duyệt mô hình.** Vẽ sơ đồ lắp được, lập bảng số lượng, cm và tỉ lệ theo tay. Đề xuất ba nhân vật, hỏi gộp phương án nhạc hoặc lời, đưa câu thoại nếu có. Trình mô hình và chờ chốt trước khi tạo ảnh.
2. Tự soạn [kế hoạch DIY](assets/diy.json) cho tập, chạy `scripts/diy.py plan`. Theo image-refs.json, tạo và kiểm tờ nhân vật và phòng trước. Gắn phòng cho thành phẩm, nhân vật và phòng cho ảnh vật liệu cạnh tay. Kiểm trực quan và ghi từng ảnh bằng `scripts/continuity.py`. Nếu có lời, tạo Character, cho nghe Preview và **chờ duyệt giọng** trước khi gắn. Lưu lựa chọn thật.
3. Tạo 10 khung đầu bằng ảnh chuẩn đã gắn. Kiểm từng khung với cả ảnh gốc và khung liền trước. Chạy `python scripts/continuity.py <thư-mục-tập>` trước khi trình bảng. Gửi bảng 10 ảnh đã soát và tổng dự toán. **Chờ duyệt bảng** trước khi tạo video. Ghi những gì đã được duyệt vào nhật ký. Khi sửa chỉ xin duyệt lại phần bị ảnh hưởng.
4. Mỗi cảnh một clip Flow. Cảnh tay dùng Frames và Start, ít nhất 7/10 cảnh cận tay hoặc từ trên. Nếu có lời, chỉ cảnh 1 và 10 dùng Ingredients với Character và khung đầu. Thử 1 trước, cho nghe đúng lời và giọng rồi mới tiếp tục. Không giao cả phim cho khung chat tự suy đoán hình chuẩn.
5. Lưu bản gốc, kiểm từng clip, sửa tối đa một lần mỗi cảnh lỗi. Dùng `scripts/ghep.py` để cắt đoạn thừa, tua tay 2×, giữ lời 1×, ghép nhạc, xuất MP4 1080×1920, 30 fps. Soát bảng mỗi 2 giây và các điểm nối. **Gửi phim để duyệt**, kèm bản gốc, kịch bản, chi phí, lỗi và danh sách vật liệu. Không tự đăng.

## Các yêu cầu khác

Khi cần công cụ tái sử dụng, làm theo [Tool trong Flow](references/tool.md). Với phim ngoài DIY, đọc [hướng dẫn đạo diễn](references/dao-dien.md) và [quy trình Flow](references/flow.md). Chốt bảng cảnh, hồ sơ nhân vật, sản phẩm, phòng, giọng và tỉ lệ. Chọn Text, Frames hoặc Ingredients theo giao diện và kiểm từng ảnh thật sự đã gắn.

Viết bản sao [plan.json](assets/plan.json). Chạy `python scripts/prepare.py plan.json lo-01` để tạo hàng chờ, prompt một dòng, sổ lỗi và timeline ngoại tuyến. Thử cảnh rủi ro nhất, xem và nghe rồi mới tiếp tục. Theo dõi job đã gửi. Mỗi lần sửa một yếu tố. Lưu clip đúng ID ở `lo-01/clips/S01.mp4` và tương tự. Căn mốc và tốc độ theo tệp thực, ví dụ clip 3 giây cần giữ 3 giây dùng 1×. Ghép bằng `python scripts/finish.py lo-01/timeline.json phim-v1.mp4`. Hoàn thiện nhạc, chữ nếu cần. Nếu bị chặn web, giao phần đã chuẩn bị, ghi rõ phần chưa tạo.

Khi nối clip trong cùng cảnh, cân nhắc dùng khung cuối clip trước làm tham chiếu nếu công cụ hỗ trợ; cảnh mới giữ tham chiếu nhân vật phù hợp. Xem mối nối, chuyển động và nghe âm thanh sau ghép; cách này không tự bảo đảm tính liên tục.

## Kiểm và bàn giao

- Khi được hỏi cách cài, cách gọi hoặc cách thử máy, xem [Bắt đầu với gói này](references/bat-dau.md).
- Trước khi quay hoặc viết cảnh, đọc [Kịch bản và hình chuẩn](references/dao-dien.md). Khi cần chọn phong cách, dựng theo lời hoặc giao file sửa tiếp, mở [10 kiểu dựng và hậu kỳ](references/dung.md). Khi người nói gọi tên hiệu ứng, tra [50 hiệu ứng](references/hieu-ung.md).
- Nếu chỉ cần kịch bản, prompt hoặc nháp, giao đúng mức đó. Khi được giao làm phim, tự chuẩn bị tệp, chạy công cụ khả dụng, xem kết quả, sửa lỗi và xuất bản hoàn chỉnh trong phạm vi đã giao. Chỉ hỏi dữ kiện thật sự làm thay đổi kết quả. Không bắt người dùng điền JSON. Dùng đường dẫn tuyệt đối cho script nằm trong skill và ghi đầu ra ở dự án phim.
- Khi có nhiều clip, xem [Ghép và nghiệm thu](references/ghep.md). Xem khung 0, giữa từng cảnh, hai bên điểm cắt và khung cuối. Nghe đầu, giữa, cuối và mọi chỗ có thoại. Chạy lại đoạn sửa trước khi xuất cả phim. Lưu tên phiên bản, mốc giây và điều đã thay đổi.
- Giao đường dẫn hiện có đến MP4, nguồn sửa được, phụ đề nếu có thoại, bảng cảnh và tư liệu kèm nguồn. Ghi thời lượng đo được, kích thước, fps, âm thanh, phần đã xem và giới hạn còn lại. Nếu bị chặn, ghi rõ cảnh nào đang chờ, thao tác nào tiếp tục được. Không tự đăng, chia sẻ ra ngoài hay xóa dự án cũ.

Tùy chọn riêng của chủ máy cho các yêu cầu dựng thật trên Google Flow. Dùng credit hiện có trong phạm vi phim được giao, không hỏi lại trần số. Vẫn giữ các mốc duyệt nội dung. Nếu chỉ yêu cầu nháp, kiểm tra hay dự toán, không tạo media. Không tự mua thêm, nâng gói hoặc đổi tài khoản.
