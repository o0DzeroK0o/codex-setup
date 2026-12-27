---
name: film-2d-assets
description: "Thiết kế và cải thiện bộ tài sản phim 2D nhất quán theo kênh: nhân vật, biểu cảm, bối cảnh, vật thể và hiệu ứng. Dùng khi tạo model sheet, rig/sprite/vector, set hay đạo cụ cho phim; không áp phong cách chibi cho mọi yêu cầu."
---

# Tích hợp Creator Studio

Khi làm ảnh bìa trong Studio, dùng [references/studio-thumbnail.md](references/studio-thumbnail.md); chỉ áp dụng hướng dẫn ảnh tĩnh phù hợp. Studio có thể nạp phần này trực tiếp vào prompt của công cụ tạo ảnh.

# Tài sản 2D sống trong cùng một thế giới

Đọc STYLE và identity locks của đúng kênh, treatment nếu có. Dùng [references/asset-contracts.md](references/asset-contracts.md) cho hợp đồng tài sản và [assets/asset-record.json](assets/asset-record.json) để ghi manifest. Chỉ tạo những asset cần cho cảnh hoặc benchmark thực.

## Chọn cách tạo

- Base vẽ code: SVG/Canvas/vector/rig code; giữ tài sản có cấu trúc để sửa được tỉ lệ, nét, pose và pivot.
- Base yêu cầu ảnh sinh hoặc người dùng yêu cầu raster: dùng skill/công cụ ảnh hiện có; giữ reference ID, prompt, model nếu biết và provenance. Xem ảnh trước khi edit. Không tự dựng ảnh bằng cách khác khi công cụ ảnh có quy định riêng.
- Ảnh raster cần tách lớp, góc nhìn và khớp để animate. Một tranh đẹp chưa phải bộ rig. Không kéo giãn ảnh một góc để giả mọi góc quay.

## Thiết kế và thử theo nhóm

1. **Nhân vật:** xác định dấu hiệu nhận diện và tính cách qua pose; turnaround góc cần dùng, expression sheet, action poses, kích thước tương đối. Giữ đúng bất đối xứng, bên cầm vật và số mắt/ngón theo thiết kế. Test một biểu cảm khi thu nhỏ và một tương tác gần mặt.
2. **Bối cảnh:** mặt bằng/sơ đồ địa lý cảnh, horizon, cửa/lối đi, mặt sàn, hướng sáng và foreground occluders. Phân lớp để camera có parallax; background không giành tương phản với hành động. Chuẩn bị vùng ngoài khung đủ cho pan/zoom, tránh lộ mép trống.
3. **Vật thể:** silhouette dễ hiểu, kích cỡ có mốc, điểm bám tay, pivot, trạng thái và hướng chức năng. Model cả phía sau nếu cần quay/chuyền. Xác định vật đứng trước/sau bàn tay ở mỗi thời điểm.
4. **Hiệu ứng:** cùng nét/màu/chất liệu với thế giới, sự kiện bắt đầu/đỉnh/tắt rõ; effect không che bằng chứng của hành động. Tia điện, bụi, nước, impact không dùng chung một preset vô nghĩa.
5. **Cảnh tích hợp:** nhân vật + set + đạo cụ + ánh sáng + camera thật, kiểm scale, tương phản và occlusion. Giữ “mẫu vàng” đã được chốt để so lần sau; không gọi bản mới là tốt hơn chỉ vì có thêm chi tiết.

## Tự soi và sửa

Render tổng thể, crop chỗ lỗi, đối chiếu cùng cỡ với mẫu và ghi vấn đề cụ thể. Ví dụ: “ngón cái nằm sau cán ở frame 42 nên tay có vẻ không nắm”; tránh “tay chưa đẹp”. Sửa chỗ gây lỗi và kiểm lại ở pose khác, không chỉ trên đúng frame đã vá.

Trước bàn giao: alpha/viền không bẩn, kích thước/pivot/scale đúng, đường dẫn portable, không thiếu góc/biểu cảm cần cho shot, file nguồn còn chỉnh được. Ghi test thật và giới hạn; asset chưa được animate phải được đánh dấu chỉ kiểm hình tĩnh.
