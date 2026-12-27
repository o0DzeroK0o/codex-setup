# Hợp đồng tài sản và sự liên tục

Mọi asset có ID ổn định trong kênh, version và nguồn. Thay asset cho phim mới không sửa file đang được phim cũ sử dụng. Asset tham chiếu phải nằm trong manifest, không dựa vào tên file giống nhau giữa hai kênh.

## Character contract

Ghi hệ tọa độ, đơn vị, root/pivot, hierarchy khớp, drawing order, bounds và sockets. Root để đặt cả nhân vật; socket bàn tay/đầu/mắt để giữ vật hoặc target; camera xử lý sau world transform. Khi lật hình, kiểm chi tiết bất đối xứng và handedness thay vì lật mọi asset một cách mù quáng.

Model sheet gồm góc thật cần cho phim (front/3-quarter/profile/back khi cần), neutral và các cảm xúc có dùng, palette, silhouette thu nhỏ và 2–3 động tác khó. Không bắt tất cả nhân vật phải có cùng số góc hoặc sáu cảm xúc nếu shot không cần. Logo không tự biến thành mascot; mascot không phải diễn viên bắt buộc mọi cảnh.

## Environment contract

Ghi kích thước world, đường chân trời, camera bounds, các lớp chiều sâu, mặt sàn và vật cản, hướng/key light, các landmark giúp giữ địa lý. Xác định các vùng caption an toàn theo bố cục cảnh thực. Kiểm mặt đất và perspective của đạo cụ thống nhất; không làm bối cảnh đẹp tách rời nhân vật.

## Prop contract

Ghi pivot, grip sockets, các state (`closed/open`, `empty/full`...), kích cỡ theo world units và luật chuyển chủ sở hữu. Một prop chỉ có một owner ở một thời điểm trừ lúc chuyển giao có chủ ý. Handoff có khoảng tiếp xúc và hai bàn tay được tính từ cùng transform; khi thả, vật chuyển sang world space không bật vị trí.

Drawing order là theo hành động: cánh tay sau → cán → ngón trước là một ví dụ, không phải z-index toàn cục. Đừng sửa mọi lớp của nhân vật để chữa một prop. Lưu continuity table trước/sau mỗi shot: vị trí, hướng, tay cầm, trạng thái đạo cụ, cảm xúc và nguồn sáng.

## Effects contract

Ghi event ID, start/peak/end, world anchor, seed, vùng phủ và mức che chủ thể cho phép. Dùng impact tại điểm chạm thật. Text/impact star/khói cần kiểm cùng tay và mặt ở frame đỉnh; không chỉ kiểm khi hiệu ứng đã tắt.

## Stress scenes gợi ý

- Vươn tay qua mặt, cúi nhặt và đưa vật lên cao: bắt lỗi shoulder/pivot/occlusion.
- Đi qua vật cản tiền cảnh rồi dừng: bắt lỗi chân trượt, scale, layer và parallax.
- Chuyền vật trong khi camera pan: bắt lỗi hai hệ tọa độ và chuyển owner.
- Góc gần với cảm xúc thay đổi: bắt lỗi identity drift và thay pose đột ngột.

Chọn đúng cảnh cho lỗi đang sửa. Đây là gợi ý bộ kiểm, không buộc phim kể chuyện theo những tình huống này.
