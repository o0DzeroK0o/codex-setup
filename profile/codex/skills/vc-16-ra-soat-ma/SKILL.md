---
name: vc-16-ra-soat-ma
description: "Review diff, pull request hoặc bản sửa theo hậu quả người dùng. Dùng khi cần nhận xét có vị trí, cách tái hiện, mức ảnh hưởng và quyết định nghiệm thu độc lập."
---

# QT16 · Rà soát và nghiệm thu mã

Tìm lỗi ảnh hưởng hành vi và đưa ra kết luận mà người duyệt có thể kiểm tra lại.

## Dữ liệu đầu vào

Lấy từ yêu cầu và dự án. Chỉ hỏi nếu thiếu dữ kiện làm đổi quyết định.

- Bản gốc và bản đề xuất
- Tiêu chí bắt buộc và tình huống rủi ro
- Quyền thử và người duyệt

## Cách thực hiện

1. Đọc yêu cầu đã duyệt, phần thay đổi, nơi gọi, test và các điều kiện xác nhận bị sửa.
2. Xếp ưu tiên theo hậu quả. Với mỗi phát hiện, dẫn vị trí, đầu vào, kỳ vọng, thực tế và cách tái hiện.
3. Tự thử bản đề xuất từ điểm vào thật. Gộp nhận xét cùng nguyên nhân, tách góp ý trình bày khỏi lỗi chặn nghiệm thu.
4. Lập bảng từng tiêu chí đạt, không đạt hoặc chưa thử. Đề xuất hành động tiếp theo cho người duyệt, không tự hợp nhất.

Xác nhận bằng chứng khớp phiên bản và dữ liệu của diff. Nếu lệch, chạy lại phần bị ảnh hưởng khi được phép hoặc ghi chưa xác minh. Kiểm cả tệp mới, bị xóa và test có kỳ vọng thay đổi. Với nhận định rủi ro cao, thử một đầu vào có thể bác bỏ nhận định đó.

Đặt hậu quả người dùng lên trước. Xem bằng chứng chạy thật rồi rà từng dòng, lập bản đồ mô-đun nếu diff lớn. Kiểm tra lỗi bị nuốt, comment cạnh dòng đã đổi, quy tắc bỏ qua test và số ca thực sự chạy. Giữ lý do và ràng buộc còn đúng. Luôn có người duyệt trực tiếp cho hạ tầng, cơ sở dữ liệu và triển khai. Nếu chỉ được giao rà soát, không tự sửa mã hay hợp nhất.

Với hai bản nguồn kiểm thử Python đầy đủ, dùng [python_review.py](scripts/python_review.py) để so điều kiện chạy, biểu thức kiểm tra và cách chọn test theo cú pháp. Khi cảnh báo độ sâu có thể do xuống dòng, dùng chế độ depth để phân biệt khối lệnh với dòng nối. Xem [cách chạy và giới hạn](references/huong-dan.md). Kết quả chỉ gợi ý vị trí cần rà, vẫn kiểm ID thực chạy và thử hành vi bị tác động.

Khi thân test không đổi, kiểm lớp cơ sở, decorator, lệnh ghi đè tên và bộ nạp. So danh sách ID thực chạy với mốc đã chốt ngay cả khi runner báo thành công.

Trong báo cáo `compare`, rà cả mục `selection` khi thay đổi khâu chuẩn bị, dọn dẹp, cờ bỏ qua hay chấp nhận lỗi. Thử cả ca mất test, thay test khác cùng số lượng và ca chỉ đọc thuộc tính. Chú ý thao tác gián tiếp hoặc plugin có thể nằm ngoài phạm vi phân tích tĩnh.

## Bàn giao và nghiệm thu

Biên bản rà soát gồm phát hiện có bằng chứng, trạng thái từng tiêu chí, phần chưa kiểm tra và quyết định đề xuất.

**Điều kiện đạt**  
Mỗi lỗi quan trọng có bước tái hiện hoặc lập luận kiểm tra được. Chỉ đề xuất nghiệm thu nếu toàn bộ tiêu chí bắt buộc đã đạt.

**Điểm dừng**  
Nếu thiếu môi trường hoặc một ca bắt buộc chưa chạy, giữ trạng thái chờ xác minh.

## Tài nguyên theo nhu cầu

- Khi chưa rõ hoặc cần đối chiếu, đọc [hướng dẫn và nguồn](references/huong-dan.md).
- [Ca đúng và ngoại lệ](references/vi-du.md) chỉ dùng để minh họa.
- Bàn giao văn bản theo yêu cầu hoặc điền bản sao [mẫu](assets/mau-ket-qua.md).
