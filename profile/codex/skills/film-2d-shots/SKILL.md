---
name: film-2d-shots
description: "Dàn cảnh, diễn xuất, chuyển động, góc máy, dựng và âm thanh cho phim 2D. Dùng khi chuyển kịch bản thành shot/animatic hoặc sửa cảnh cứng, thiếu nhịp, sai tương tác/continuity; kết nối renderer Lemo-Opuscar khi sản xuất."
---

# Đạo diễn cảnh 2D

Đọc treatment, STYLE, asset contracts và [references/staging.md](references/staging.md). Dùng [assets/shot-record.json](assets/shot-record.json) làm hợp đồng shot, điều chỉnh theo phim thay vì nhân một mẫu shot.

## Từ ý nghĩa tới chuyển động

1. Với mỗi beat, viết người xem cần hiểu/cảm thấy gì và điều gì đã thay đổi. Hành động có mục tiêu → trở ngại → phản ứng → kết quả. Nếu chỉ có thoại giải thích trong khi nhân vật đứng yên, tìm hành động hình ảnh thay thế.
2. Chọn bố cục và khoảng cách máy để đọc hành động. Wide đặt địa lý; medium đọc tương tác; close đọc cảm xúc; insert đưa bằng chứng. Angle/move phải có lý do. Sự đa dạng phục vụ câu chuyện, không ép đủ số góc làm vỡ nhịp.
3. Khóa blocking, screen direction, eyeline và continuity trước chi tiết motion. Dùng sơ đồ top-down đơn giản nếu cảnh có nhiều nhân vật/vật cản. Khi đổi trục, dùng shot nối hoặc chuyển máy cho người xem hiểu.
4. Xây key poses, anticipation, hành động chính, reaction, follow-through và settle. Pose đọc được bằng silhouette. Bước chân phải có contact; vật cầm gắn socket. Không thay pose bằng câu `if` gây teleport trừ comic pop được thiết kế.
5. Đặt camera sau khi diễn xuất đọc được trong khung tĩnh. Tính camera và hiệu ứng từ cùng world-to-screen. On-twos cho pose nếu STYLE yêu cầu; camera vẫn trơn theo frame nếu STYLE không quy định khác.
6. Dựng animatic theo một timeline; voice, subtitle, music, foley cùng event/cue IDs. Để khoảng thở trước/sau thông tin quan trọng. Tiếng tạo nghĩa cho vật liệu và tác động; tránh phủ whoosh vào mọi cut.
7. Render đoạn khó; xem full speed có tiếng rồi frame strip 0.2 giây hoặc dày hơn ở contact/impact. Sửa nguyên nhân, không chỉ che lỗi bằng rung máy/khói.

## Âm thanh và dựng

Dùng voice hợp ngôn ngữ thực; không giả tiếng Việt được hỗ trợ bởi một engine chỉ có cấu hình tiếng Anh/Trung. Kiểm khả năng công cụ, pronunciation, ngắt câu và timing. Giọng ghi sẵn của người dùng được ưu tiên theo brief. ASR giúp tìm sai nhưng không thay nghe khi chốt chất lượng.

Tách voice/ambience/foley/music để chỉnh được. Duck nhạc quanh lời và chi tiết âm thanh quan trọng; silence có chức năng, J/L-cut khi chuyển ý. Tôn trọng sound palette kênh và cue map Lemo. Chọn nhịp nhanh/chậm theo độ phức tạp hình và thời gian hiểu, không gán một độ dài cố định cho mọi shot.

Kiểm phụ đề ở kích cỡ cuối, đúng dấu tiếng Việt, không che tay/mặt/chi tiết chứng minh, đủ thời gian đọc sau animation chữ. Kiểm mix trên file cuối và loa nhỏ; measurement âm lượng không chứng minh cảm xúc hoặc độ dễ hiểu.

## Bàn giao cho renderer

Giữ `render(t)` deterministic và có thể gọi frame bất kỳ. Render thử cùng timestamp theo thứ tự thuận, ngược và ngẫu nhiên; kết quả không đổi ngoài sai số codec. Timeline xuất chung event/voice/subtitle; `DUR` bao phủ phần đuôi âm/thị giác có chủ ý. Theo bridge trong `film-2d`, không sao chép nguyên câu chuyện demo Lemo.

Có thể copy [scripts/motion.mjs](scripts/motion.mjs) vào nguồn phim: `track(keys,t)` cho keyframe tuyến tính/smooth/hold, `socketWorld` chuyển socket theo rig, `worldToScreen` dùng chung camera, `transfer` chuyển vật giữa hai socket. Góc dùng radian; toạ độ y theo canvas. `transfer` chỉ nội suy vị trí vật, không tự solve hai bàn tay: dàn bàn tay gặp nhau/IK và kiểm contact để tránh vật bay qua khoảng trống. Helper không quyết định phong cách, pose hay drawing order thay đạo diễn.

[assets/diagnostic/index.html](assets/diagnostic/index.html) là cảnh kiểm hình học 3 giây, không phải style/mascot của kênh. Copy nó cùng `motion.mjs` vào một thư mục thử riêng, chạy renderer Lemo với `--fps 24 --size 640x360`. Kiểm lúc 0/1.5/2.9 giây: tay tiến tới cùng điểm, chuyển vật, rút về trong khi camera đổi vị trí. Dùng để phát hiện lỗi môi trường/helper, không dùng làm sản phẩm phim cuối.
