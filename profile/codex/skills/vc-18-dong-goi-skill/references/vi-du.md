# QT18 · Đóng gói quy trình · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-18-dong-goi-skill để đóng gói quy trình rà ví dụ API đã chạy được thành một Skill và kiểm tra trường hợp không nên gọi.
~~~

## Tình huống và đầu vào

- **Một lần thực hiện chuẩn**  Kiểm tra ví dụ API đã chạy đúng thủ công
- **Tài nguyên và phạm vi cài đặt**  Hướng dẫn, ví dụ và lệnh dựng trong bản thử dự án
- **Ca kích hoạt và ca phải bỏ qua**  Yêu cầu rà ví dụ phải chạy, yêu cầu sửa màu nút phải bỏ qua

## Đầu ra minh họa

Một yêu cầu rà ví dụ API tạo danh sách ví dụ lỗi kèm kết quả dựng. Một yêu cầu đổi màu không chạy bước dựng tài liệu.

## Ca phân biệt

Tệp SKILL.md tồn tại nhưng phiên mới không đọc nó. Kiểm tra mô tả, phạm vi và đường dẫn trước khi kết luận đã cài xong.

Trong hai phiên bản CLI 0.169.0 và 0.180.0-alpha.5.1, câu dịch chứa tên trần demo-school không nạp thân Skill mẫu. Cùng câu có `$demo-school` trong dấu nháy đã nạp một lần. Giữ cả hai ca. Khi đánh giá hành vi dịch, vẫn yêu cầu chỉ dịch và không thực hiện công việc trong câu trích. Chỉ đếm tác động sau khi kiểm đầu ra thật.

## Một tên có thể dẫn đến nhiều tệp

Thử một Skill cá nhân vc-01-review trong hồ sơ tạm. Khi dự án cũng có .agents/skills/vc-01-review/SKILL.md khai báo cùng tên, kiểm tĩnh ở danh mục cá nhân vẫn có thể đạt. Danh sách tại dự án trả hai bản và công cụ báo ambiguous. Nếu bản cá nhân đổi tên khai báo, danh sách chỉ còn một kết quả đúng tên nhưng đường dẫn sai. Công cụ báo wrong_path. Thay tên khai báo của riêng bản dự án và giữ nguyên bản cá nhân là ca đối chứng đạt.

Khi gặp tên trùng, ghi thư mục, phiên bản và nguồn từng bản. Không suy ra bản nào thắng chỉ từ thứ tự liệt kê. Kiểm riêng nội dung đính kèm rồi mới thử tác dụng của Skill khi được phép.

## Có trong danh sách nhưng thiếu trong đầu vào

Trên hồ sơ thử, demo-manual đặt allow_implicit_invocation thành false. Tên này có trong skills/list và vắng trong bản xem trước. Với demo-school, giảm ngân sách ngữ cảnh của riêng mẫu làm tên biến mất. Khôi phục ngân sách đưa tên trở lại. alpha-000 vẫn xuất hiện qua cả ba lần. Hai nguyên nhân cùng biểu hiện, cần xem chính sách và thử thay đổi duy nhất trên bản sao.

Khi chỉ cần kiểm bản cài, giữ lệnh mặc định. Khi kiểm các tên phải xuất hiện trong đầu vào, dùng --preview. Nếu phải gọi đích danh, kiểm thêm nội dung được đính kèm và kết quả của lượt. Không tự bật chính sách hay tăng ngân sách chỉ để qua phép thử.

## Chạy trên máy gốc vẫn có thể thiếu tệp khi chuyển

Chỉ chọn `sop-05-agent-loop` khi chạy check_package.py. Mã 1 nêu phụ thuộc chưa khai báo tại termination.py, dù máy gốc có sẵn lauren-statecheck. Chọn cả hai Skill thì đường dẫn được ghi ở edges. Với bản sao tin cậy, thử lại bounded.json và spin.json. Chỉ kết luận về các đường chạy đã thử.

Trong ví dụ khác, checkout.py gọi rates.py, còn rates.py lấy số tiền từ test_prices.py. Xóa riêng test khỏi bản sao làm chương trình ngừng chạy. Chuyển logic thật vào mã chạy và để test gọi mã đó. Khi chỉ cần dịch tài liệu, bỏ qua phép kiểm.

Khi chuyển trace_coverage.py riêng, thiếu statecheck.py khiến lệnh --help cũng lỗi vì tệp được nạp ngay lúc khởi động. Bộ kiểm báo missing_peer. Thử riêng bản có đủ hai tệp bằng cả --help và dữ liệu đúng, sai. Một dòng trong edges chỉ chứng minh có đường dẫn tĩnh khớp.

## Ca thử bổ sung

Dùng $vc-18-dong-goi-skill để kiểm chứng đoạn video về bàn giao phiên và cập nhật Skill phù hợp. Nếu chỉ có tiêu đề, để chờ nội dung. Nếu nhận lại cùng đoạn đã xử lý, đối chiếu ý cũ trước khi sửa. Nếu chỉ được yêu cầu dịch phụ đề, chỉ trả bản dịch.

## Ca mới · Từ lời nhắc đến quy tắc tái dùng

Lần đầu trình tra cứu hiểu nhầm số âm thành số thứ tự. Lời sửa cần giữ là chỉ ghép các từ có dấu nối bên trong. Dùng lại `-25` phải bị từ chối, thử thêm `-17` chưa dùng để sửa cũng phải bị từ chối, còn `input-buffering` phải tìm đúng. Câu yêu cầu dịch chứa từ đó chỉ cần dịch. Tách bằng chứng CLI khỏi việc mô hình có nhận ra ý định hay không.
