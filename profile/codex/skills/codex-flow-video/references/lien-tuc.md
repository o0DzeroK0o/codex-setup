# Kiểm tra nhân vật khi đổi góc máy

Áp dụng cho cả ảnh gốc, ảnh sản phẩm có người, ảnh so cỡ, cảnh chèn, đối thoại và clip cuối. Trợ lý tự thực hiện các bước so ảnh, không yêu cầu người dùng tìm lỗi hộ.

## Xác định chủ thể

1. Từ mô hình và nhân vật đã chọn, lập hồ sơ riêng cho từng người và từng lần đổi phục trang có chủ ý. Dùng mô tả và ảnh của kịch bản hiện tại. Không mang màu áo, làn da, kiểu móng hay phụ kiện của tập trước sang. Lưu tên nguồn thật trên Flow.
2. Với từng góc, ghi ai xuất hiện và phần nào nhìn thấy. Kể cả bàn tay, cẳng tay, vai, bóng trong gương, chân ở mép hình. Xác định bên trái hoặc phải theo cơ thể, đối chiếu hướng máy và chiều phản chiếu. Người nói có thể khác người trong hình. Nếu hai tay của hai người, ghi vị trí và đặc điểm từng người. Không dùng ảnh của một người để suy diễn người còn lại.
3. Kiểm dấu hiệu nhìn được trên ảnh. So màu da dưới cùng ánh sáng, hình bàn tay, móng, nhẫn, vòng, đồng hồ, hình xăm, độ dài tay áo, nếp xắn, chất vải, cổ áo, tóc, kính, giày. Chỉ mô tả chi tiết có căn cứ. Nếu ảnh gốc không thấy rõ, tạo thêm góc trung gian từ ảnh gốc, ví dụ từ mặt xuống hết hai cổ tay. Không ép chi tiết ngoài khung xuất hiện. Khi tay áo xắn ở khuỷu, cảnh cận cổ tay chỉ thấy da. Với tay áo dài, giữ cổ tay áo đúng kiểu. Giữ đúng tay đeo đồng hồ khi xoay người.

## Gắn nguồn trên Flow

- Kiểm các thẻ ảnh bằng mắt ngay trước khi bấm tạo. Không xem tên trong prompt là ảnh đã gắn. Khi chọn vật liệu có bàn tay, gắn tờ nhân vật và phòng trước. Nếu phải sửa, gắn thêm ảnh lỗi chỉ để giữ bố cục, chỉ rõ ảnh nào quyết định ngoại hình. Tạo lại bằng đúng model, khổ và tỉ lệ. Gắn bản sửa đã kiểm thay cho bản lỗi trong mọi cảnh sau.
- Nếu thiếu ô, giữ ảnh gốc của chủ thể, tạo một ảnh tham chiếu kết hợp từ các nguồn đã đạt và so lại. Không bỏ nguồn người chỉ để đủ chỗ. Không dùng ảnh sai làm nguồn cho cảnh mới. Với Frames, gắn ảnh người khi tạo khung rồi dùng khung đã kiểm làm Start hoặc End. Với Ingredients, kiểm Character và khung thuộc cùng người. Không thêm ảnh thứ ba vào ô chỉ nhận Start và End.
- Bố cục kiểm nên đặt tờ nhân vật, vùng ảnh đang so, góc trước và ảnh sản phẩm cạnh nhau. Xem cả kích thước thật khi ảnh thu nhỏ chưa đủ. So lại đầu, giữa, cuối video và hai phía mỗi điểm nối. Nếu chi tiết trôi, khoanh đúng lần đầu lệch, giữ ảnh đúng, thay nguồn sai, kiểm lại ảnh phụ thuộc và chỉ làm lại cảnh lỗi. Lưu bản cũ riêng để tránh gắn nhầm. Ghi một dòng cho mỗi lỗi trong log.csv.

## Kịch bản bất kỳ

Với `scripts/prepare.py`, khai báo `cast` theo [mẫu](../assets/plan.json). Mỗi người có `reference` là tên nguồn và `details` là dấu hiệu cần giữ. Ghi `visible` vào từng cảnh, ví dụ `{"Minh":"cổ tay trái cầm cốc","An":"tay phải cầm quai"}`. Cảnh thuần đồ vật dùng `{}`. Nếu có người xuất hiện, không dùng Text độc lập. Với Ingredients, thêm đủ nguồn người vào refs. Với Frames, image_refs trong queue.json chỉ dẫn ảnh dùng để tạo và so khung. refs vẫn chỉ gồm khung video. Hồ sơ cũ thiếu cast vẫn đọc được, bổ sung trước khi dựng cảnh có người.

## Ghi kiểm tra DIY

`diy.py plan` xuất image-refs.json. Dùng PNG thật trong anh/. Tên ảnh Flow có thể khác tên tệp trên máy. Mỗi khi đã xem và xác nhận một ảnh phù hợp, chạy lệnh với tên thực và ghi lại đúng điều quan sát được. Ví dụ minh họa cách dùng cho một tập có áo dài tay.

```text
python scripts/continuity.py tap nhan-vat --source "Tờ nhân vật B" --note "Áo nâu dài đến cổ tay, đồng hồ bên trái"
python scripts/continuity.py tap phong --source "Phòng B" --note "Nguồn sáng trái, bàn đá"
python scripts/continuity.py tap co-chuan --reject --note "Thiếu đồng hồ bên trái"
```

Lưu bản bị loại riêng. Sau khi sửa trên Flow và kiểm bằng mắt, đặt ảnh mới vào anh/co-chuan.png. Đổi tên nguồn nhưng giữ nguyên tệp bị loại sẽ bị chặn.

```text
python scripts/continuity.py tap co-chuan --source "Ảnh B sửa lần 1" --note "Đúng tay áo và đồng hồ, đồ vật đủ số lượng"
python scripts/continuity.py tap co-chuan
python scripts/continuity.py tap
```

Lệnh cuối kiểm toàn bộ trước khi trình bảng và trước khi gửi clip. Khi báo STOP, xác định nguồn thiếu, bị loại hoặc đã đổi, so lại và ghi từng ảnh phụ thuộc. Kiểm tra dựa trên mã SHA-256 của tệp cùng nguồn và ghi chú đã lưu. Phần mềm không tự nhận diện khuôn mặt hoặc tự duyệt ảnh. Không dùng kết quả REVIEWED thay cho sự đồng ý của người dùng. Nếu quay lại tập cũ, lưu riêng nguồn gốc, bổ sung bản đồ tham chiếu cho đúng tập rồi kiểm lại.
