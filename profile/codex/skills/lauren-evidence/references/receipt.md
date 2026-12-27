# Một bản đồ cho một tính năng

Chạy bằng Python 3.10+ từ gốc dự án tin cậy. Mỗi bản đồ ghi rõ feature, revision (nhãn do người chạy chọn), sources, harness và 2–32 cases. Ghi cả cấu hình và các tệp phụ thuộc có thể đổi kết quả. Mỗi ca có id riêng, fixture và expect. Dùng đường dẫn tệp tương đối với dấu /, không dùng liên kết, ổ đĩa hoặc .. . Xem [ca đạt](../assets/safe.json) và [ca bị từ chối](../assets/blind.json).

Mẫu sau chạy từ ~/.codex và cần cài bộ kiểm trạng thái. Mỗi lần dùng tên biên bản mới. Dừng nếu mã thoát khác 0.

```powershell
$tool = 'skills/lauren-evidence/scripts/evidence.py'
$map = 'skills/lauren-evidence/assets/retry-map.json'
$receipt = 'visualizations/retry-' + [guid]::NewGuid().ToString('N') + '.json'
$row = python -I -B $tool capture $map --driver skills/lauren-statecheck/scripts/statecheck.py --out $receipt --case safe skills/lauren-statecheck/assets/retry.json --case blind skills/lauren-statecheck/assets/blind-retry.json
if ($LASTEXITCODE -ne 0) { throw $row }
$pin = ($row | ConvertFrom-Json).pin
python -I -B $tool audit $map $receipt --pin $pin
```

Ví dụ xác nhận bộ kiểm nhận ra hai mô hình khác nhau. Tệp replay được theo dõi để phát hiện thay đổi, không được chạy bởi hai lệnh trên. Chạy riêng driver tệp để có bằng chứng thực nghiệm. Với API cục bộ, kiểm cả http_status, json_checked và lý do thất bại mong đợi. Với CLI, so cả hai luồng và mã thoát. Xem [ba ví dụ chạy thật](../tests/test_integration.py).

## Điều kiện và giới hạn

Sau khi cập nhật bộ kiểm, biên bản cũ có thể báo `rerun_required` ở nhóm runner. Giữ nguyên mốc cũ. Nếu được phép chạy lại, dùng tên biên bản mới rồi ghi riêng dấu trả về. Không dùng kết quả chỉ đọc hoặc có executed=false làm bằng chứng vừa chạy.

Giữ độ chính xác của dữ liệu JSON. Số thập phân đổi giá trị khi qua float rồi in lại bị từ chối. Ví dụ `1e-999` không thể dùng làm đại diện cho 0.0. Hai cách viết `12.50` và `1.25e1` cùng giá trị được chấp nhận. Với độ chính xác cao, dùng chuỗi chuẩn hóa hoặc số nguyên đơn vị nhỏ nhất từ đầu đến cuối. Dữ liệu đã bị làm tròn trước khi xuất JSON không thể khôi phục ở bước kiểm. Xem [ca kiểm](../tests/test_decimal.py).

- Nếu có một trong các khóa checks, expected_exit hoặc actual_exit, áp dụng hợp đồng của verify_cli.py. Cần đủ ba, hai mã thoát là số nguyên và checks có ít nhất một mục. Chế độ dòng phải ghi stream, line và found, với ít nhất một dòng kỳ vọng có nội dung. Chế độ exact cần hai mục stdout rồi stderr, số dòng nguyên không âm và ít nhất một dòng kỳ vọng. Số dòng bằng nhau vẫn có thể sai nội dung. Nếu mã thoát đúng và mọi mục đều khớp thì cờ thất bại cũng là mâu thuẫn.
- Một ca đối chứng phải thất bại vì lý do đã dự kiến. Không dùng ca bị chặn làm đối chứng. Muốn thử chính sách từ chối, dùng driver riêng có quan sát về quyết định từ chối và tác động cuối trên dữ liệu thử. Các cờ quản trị như expected_failures, scope hoặc executed đứng một mình không đủ. Khóa tự đặt vẫn cần người rà ý nghĩa và độ mạnh.
- Ví dụ không hợp lệ gồm báo tìm thấy cả dòng dù số dòng thực khác số dòng đòi hỏi, hoặc mã thoát là false thay vì số 0. Xem [ca thử](../tests/test_signals.py). Áp dụng cách [kiểm giả định bằng mã thật](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/blast-radius/SKILL.md) và [thử lỗi qua hành vi](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/principle-test-behavior-not-implementation/SKILL.md) của pstack.

- `capture` chỉ gọi driver Python tin cậy chỉ định trực tiếp trong dòng lệnh và có tên trong harness. Mỗi `--case` theo thứ tự bản đồ, chứa ID và đối số có đường dẫn fixture. Có tên tệp trong đối số chưa chứng minh driver dùng nó. Kiểm điểm vào trước khi chạy. Chương trình con có quyền của tiến trình hiện tại. Chỉ dùng với dữ liệu an toàn, không đưa bí mật vào đường dẫn, kỳ vọng hoặc tham số. Không dùng với công việc không thể lặp lại.
- Mỗi lần gọi có `--timeout` mặc định 30 giây, tối đa 300 giây, áp dụng cho tiến trình trực tiếp. Giới hạn này không quản lý cả cây tiến trình. Không dùng driver tự mở dịch vụ lâu dài. Đầu ra được đệm bằng tệp tạm, giới hạn phân tích JSON 256 KiB. Tệp nguồn và harness tối đa 8 MiB mỗi tệp, tổng tệp theo dõi tối đa 64 MiB. Dữ liệu đã bị từ chối không tạo biên bản đạt.
- Driver cần stdout là một đối tượng JSON, stderr rỗng. Mã 0 đi với passed=true hoặc status=passed, mã 1 với passed=false hoặc status=failed. Mỗi bản đồ phải có cả hai. Mã lỗi thiết lập không được tính là ca đối chứng. Trong fields chốt ít nhất một quan sát ngoài cờ trạng thái, ưu tiên nguyên nhân và kết quả cụ thể. Chỉ so khóa cấp đầu đã chọn, so toàn bộ giá trị lồng và kiểu JSON. Các tín hiệu mâu thuẫn thông dụng như skip, lỗi con, thiếu đích, kiểm tra dòng sai hoặc trace dở có thể chặn kết quả. Với lược đồ khác, thêm bộ chuyển đổi đã thử trước.
- Thu dấu các tệp trước và sau từng ca. Chỉ ghi mới, đọc lại biên bản sau ghi. Nếu bị gián đoạn, giữ tệp cũ và xác minh tác động trước khi chạy tiếp. Biên bản chỉ chứa dấu và định danh. Lưu pin độc lập ngay khi chạy. Không tự tính pin mới từ biên bản đang bị nghi ngờ. Khi bên tạo có thể sửa cả pin lẫn tệp, không có bảo đảm độc lập.
- `audit` chỉ đọc. Mã 0 khớp dấu, 1 có sai lệch, 2 lỗi tham số, đầu vào, môi trường hoặc hết thời gian. Khi thiếu tệp, xem lại đường dẫn và chạy lại phần bị ảnh hưởng nếu có quyền. Không xem mã 0 là chứng minh toàn bộ sản phẩm. Bộ kiểm không tự biết HEAD, môi trường dịch vụ, thay đổi tạm giữa hai lần đọc, tệp bị bỏ sót hay driver cố tình báo sai. Kiểm riêng độ mới của dữ liệu ngoài và tình trạng sau mở lại.

Tham khảo [bảo trì bản đồ](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/maintain-verification-skill/SKILL.md) và [xác minh trên sản phẩm](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/principle-prove-it-works/SKILL.md) của pstack. Lược đồ tệp, dấu và CLI là cách triển khai cục bộ.
