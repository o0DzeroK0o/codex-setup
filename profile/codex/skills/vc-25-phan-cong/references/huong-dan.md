# QT25 · Phân công agent · Hướng dẫn áp dụng

## Chọn hình thức phối hợp theo phụ thuộc

Một agent phù hợp với thay đổi nhỏ, tuần tự. Dùng agent con khi cần khảo sát độc lập và trả kết luận gọn cho agent chính. Dùng nhóm có trao đổi khi các phần việc cần cập nhật lẫn nhau hoặc cần phân tích nhiều phương án.

## Quyết định trong trường hợp dễ nhầm

Phân biệt số vai trò với số phiên cần chạy. Tính cả thời gian chờ, chi phí bàn giao và trách nhiệm xử lý xung đột. Chỉ khởi chạy agent khác khi được phép.

## Cách đối chiếu

Cho agent con dò nơi gọi hàm và trả danh sách tệp. Nếu hai phần cùng định nghĩa một API, chốt giao diện trước khi cho hai bên triển khai.

## Một đầu mối và các phần việc có thể kiểm

Giữ một đầu mối chịu trách nhiệm tổng hợp. Chỉ tách vai khi có ranh giới thật về dữ liệu, quyền, đầu ra hoặc tính độc lập. Người nghiên cứu nêu nguồn và điểm chưa rõ. Người thực hiện ghi phạm vi và phiên bản. Người chấm nhận tiêu chí đã chốt và hiện vật, tự tìm ca bác bỏ. Đầu mối kiểm lại một bằng chứng quyết định. Nếu thiếu quyền ủy quyền, làm phần có thể làm tại chỗ, ghi rõ tự rà. Xem ca có giới hạn trong [ví dụ](vi-du.md).

Với yêu cầu dài, lưu việc xong, việc lỗi, việc chờ, nguồn đo và điểm dừng. Thống nhất đơn vị ngân sách, gồm cả lần thất bại, lặp và chi phí điều phối. Hạn mức cảnh báo phụ thuộc người giao và dữ liệu đo. Không quy đổi lượt gọi ra token hay phần trăm quota. Dùng chính sách nhánh, duyệt và triển khai của dự án. Không tự tạo ca trực.

## Kiểm bản kế hoạch tùy chọn

Từ thư mục Skill, chạy `python -I -B scripts/check_plan.py assets/plan.json` bằng Python 3.10+ với tệp cục bộ tin cậy. [Mẫu hoàn chỉnh](../assets/plan.json) mô tả ba đầu việc. CLI đọc một tệp JSON UTF-8 tối đa 256 KiB và in một đối tượng JSON. Không mở đường dẫn khai báo trong kế hoạch, không gọi mô hình hay sửa tệp.

- `coordinator` là một mã đầu mối. `remaining_calls` là số lượt gọi mô hình còn được phép dành cho toàn bộ kế hoạch, hoặc `null` khi chưa rõ. `tasks` là danh sách 1–128 việc. Khai báo cả chi phí điều phối dưới dạng việc riêng hoặc tính một lần trong trần của từng việc.
- Mỗi việc có `id` duy nhất viết thường, `owner` là mã người phụ trách, `needs` là danh sách mã việc cần xong trước, `output` mô tả kết quả kiểm được trên một dòng, `max_calls` là trần dự kiến đã gồm thử lại và `writes` liệt kê phạm vi ghi. Dùng mã ASCII 1–64 ký tự, mở đầu bằng chữ hoặc số, có thể chứa gạch ngang và gạch dưới. So mã người không phân biệt hoa thường. Hạn mức là số nguyên từ 0 tới một tỷ.
- `writes` rỗng nghĩa là chỉ đọc. Tối đa 16 tệp hoặc cây thư mục tương đối mỗi việc, đường dẫn tối đa 512 ký tự, không dùng ký tự đại diện hoặc đi ngược thư mục. So từng thành phần, chuẩn hóa Unicode NFC, dấu phân cách và hoa thường theo quy ước bảo thủ. Hai chủ không được nhận phạm vi giao nhau trong cùng kế hoạch. Nếu chuyển chủ, chốt bản bàn giao trước và lập kế hoạch mới.
- Chỉ thêm `review_of` khi yêu cầu chấm độc lập. Liệt kê mã việc được chấm trong cả `needs` và `review_of`. Người chấm chỉ đọc, khác chủ phần được chấm và khác người đã ghi ở các việc đầu vào bắc cầu. Ca đọc chung chưa xác nhận độc lập. Rà riêng ngữ cảnh, nhận diện thật và phần đóng góp ngoài danh sách. Đừng gộp các phụ thuộc chỉ để xếp lịch vào đầu vào tạo sản phẩm khi suy xét độc lập.
- Mã 0 kèm `order` là một thứ tự hợp lệ trên khai báo. Mã 1 nêu vướng mắc đầu tiên ở `reason`. Xem `tasks` nếu có. `cycle` liệt kê các việc trong một vòng theo thứ tự khai báo. `over_budget` hoặc `unknown_budget` giữ việc ở bước lập kế hoạch. Mã 2 báo tệp, cú pháp hoặc lược đồ sai. Không dùng một thứ tự cũ khi đầu vào mới bị từ chối.

Bộ kiểm chỉ so dữ liệu khai báo. Các tên thay thế, liên kết tệp, chính sách thực thi, số đo ngân sách thật, bỏ sót một bước chấm và chất lượng bằng chứng cần kiểm riêng. Tên khác nhau vẫn có thể cùng người. Kế hoạch chỉ có một người vẫn hợp lệ khi không đòi chấm độc lập. Chạy [kiểm thử](../tests/test_plan.py) bằng `python -I -B tests/test_plan.py -v`.

Nguồn gợi ý gồm [Lauren chia sẻ cách tổ chức](https://x.com/poteto/status/2116576229319233596), [phụ đề tự động 25:33–26:40](https://www.youtube.com/watch?v=xZ5TEaleUdg&t=1533s) và [phạm vi của bên điều phối trong pstack](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/README.md). [Morty xác nhận bộ sáu vai là prompt do anh soạn](https://x.com/0xMortyx/status/2135845085602558177). Lược đồ, giới hạn nhập và phép thử là thiết kế cục bộ.

## Nguồn phương pháp

[V05 · Timi · 17:30](https://www.youtube.com/watch?v=8WE8fxVWjXk&t=1050s) · [V05 · Timi · 17:54](https://www.youtube.com/watch?v=8WE8fxVWjXk&t=1074s) · [V03 · Thanh Trần - 5 Phút AI · 52:06](https://www.youtube.com/watch?v=g-ZtK5u-iiw&t=3126s) · [V06 · Missing Semester · 56:26](https://www.youtube.com/watch?v=sTdz6PZoAnw&t=3386s) · [V24 · AI Engineer · 37:15](https://www.youtube.com/watch?v=FwiS44-xyYw&t=2235s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.
