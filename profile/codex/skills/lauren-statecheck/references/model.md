# Kiểm một mô hình hữu hạn

Chạy tại thư mục Skill bằng Python 3.10+. Chỉ dùng tệp cục bộ trong phạm vi được giao.

```powershell
python -I -B scripts/statecheck.py assets/retry.json --mermaid
python -I -B scripts/statecheck.py assets/blind-retry.json
python -I -B scripts/statecheck.py assets/retry.json --limit 2
python -I -B scripts/replay_retry.py
```

Hai tệp mẫu chỉ khác ở hành động thử lại mù. Đầu vào JSON UTF-8 tối đa 256 KiB mỗi tệp. Tên, biến và giá trị là chuỗi gồm chữ Latin ASCII, chữ số, gạch dưới hoặc gạch nối, tối đa 48 ký tự và không bắt đầu bằng gạch nối. Không chấp nhận khóa lặp.

| Trường | Nghĩa |
|---|---|
| initial | 1–16 biến có giá trị đầu xác định. Liệt kê cả tín hiệu lưu trữ mà tác nhân chưa biết. |
| actions | 1–64 hành động. Mọi cặp trong when phải khớp, {} luôn cho phép. set gán đồng thời các hằng cho ít nhất một biến có sẵn. |
| forbid | 1–24 mẫu bị cấm. Khi mọi cặp của một mẫu cùng khớp, ghi đường ngắn nhất đến vi phạm. |
| require | 1–24 mẫu cần đạt ít nhất một lần trên một đường nào đó. Dùng mục tiêu tích cực ở phía sau rủi ro để tránh đạt do bỏ mất nhánh. |
| terminal | 0–16 mẫu kết thúc. Mỗi mẫu phải tới được và không còn hành động. Dùng [] cho hệ chạy liên tục. |

Trừ when, các mẫu đều khác rỗng. Duyệt theo chiều rộng từ initial. Mỗi đường tính bằng số hành động. Một nút có thể vi phạm nhiều quy tắc. Kiểm thêm trạng thái kẹt ngoài đích, hành động không thể gọi và đích không thể tới (chỉ số từ 0). Mô hình có vòng lặp vẫn có thể đạt. Không suy ra mọi lịch đều kết thúc. Kiểm giới hạn mặc định 1.000 trạng thái, có thể đặt 1–5.000. Khi bị cắt, transitions gồm cả cạnh được xét nhưng không lưu đích. Chỉ vẽ sơ đồ khi duyệt hết và tối đa 32 nút, 64 cạnh.

Với `--trace log.json`, ghi 1–1.024 bước theo thứ tự từ hệ thống thật. Mỗi bước có action và observed chứa đủ biến sau bước. Xác định phép ánh xạ trước khi chạy. Dùng dữ liệu đọc lại độc lập với bảng chuyển. Ví dụ dưới đây bắt đầu từ pending, khớp hai bước đầu nhưng còn thiếu reuse.

```json
[
  {"action":"lose_ack","observed":{"phase":"unknown","copies":"one"}},
  {"action":"read_back","observed":{"phase":"found","copies":"one"}}
]
```

Mã 0 đạt trong mô hình và nếu có trace thì trace đã đến đích. Mã 1 có phản ví dụ, sai khớp, hành động hoặc mục tiêu không tới được. Mã 2 lỗi đầu vào. Mã 3 chạm giới hạn hoặc trace khớp nhưng chưa kết thúc. Ưu tiên lỗi đã thấy khi bị cắt. complete chỉ mô tả duyệt mô hình. runtime_verified luôn false. Lưu riêng kết quả driver và mã băm mô hình.

## Đọc kết quả mẫu

Bất biến là tối đa một bản cho một thao tác và không báo xong khi chưa có bản. Bản tốt có 4 trạng thái và 4 cạnh. Bản xấu thêm một cạnh và một trạng thái. Sau lose_ack rồi blind_retry có hai bản. [Thử trên tệp tạm](../scripts/replay_retry.py) giả định một tiến trình ghi, một khóa ổn định và nguồn đọc cục bộ đáng tin. Ba luồng có trace gắn với mô hình. Bốn ca trước ghi, ghi dở, xung đột, không đọc được chỉ thử riêng trên tệp. Kiểm lại cả tên lẫn byte. Khi không biết tác động, giữ nguyên và điều tra. Không suy từ vắng dữ liệu trong cache ra chưa ghi. Mẫu không mô phỏng mạng, ghi đồng thời hay khôi phục sau mất điện.

Nếu một bước không xảy ra trên hệ thật, kiểm tra giả định, mã ánh xạ và mô hình trước. Nếu lỗi lặp được, thêm test hồi quy ở sản phẩm. Giữ điều kiện gốc để người duyệt đối chiếu. Với bài toán cần công bằng, thời gian hay chứng minh tổng quát, chọn bộ kiểm chuyên dụng. Đây là bộ duyệt hữu hạn tự xây theo ý tưởng [statechart](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/statechart/SKILL.md) và [bảo trì mô hình](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/maintain-formal-verification-skill/SKILL.md) của pstack.

## Đối chiếu nhiều nhật ký với các bước chuyển

Khi cần biết nhánh nào còn thiếu bằng chứng sau khi đổi mô hình hoặc mã, chạy [trace_coverage.py](../scripts/trace_coverage.py) cùng thư mục với statecheck.py. Dùng 1–64 nhật ký theo định dạng của `--trace`, mỗi tệp bắt đầu lại từ initial. Ví dụ sau dùng hai tệp do người thử thu riêng. replay_retry.py tự dọn tệp tạm nên chỉ có thể dùng hai lệnh này sau khi đã có nhật ký độc lập.

```powershell
python -I -B scripts/trace_coverage.py assets/retry.json normal.json
python -I -B scripts/trace_coverage.py assets/retry.json normal.json reused.json
```

Mỗi cặp (toàn bộ trạng thái trước bước, tên thao tác) hợp lệ chỉ tính một lần. Cùng một thao tác từ hai trạng thái khác nhau tính hai lần. Nếu bước không khớp, chỉ tính phần khớp trước đó của nhật ký. `logs` theo thứ tự tham số, vị trí sai tính từ 1. `model_passed` chỉ xét mô hình. `complete` cho biết việc duyệt đã hết hay chưa. Khi bị cắt bởi `--limit`, missing là null và không dùng transitions làm mẫu số.

- Mã 0 khi mô hình đạt, mọi nhật ký khớp, đủ tất cả bước chuyển tới được và mỗi nhật ký kết thúc nếu mô hình có đích. Với terminal rỗng chỉ xét các đoạn hữu hạn.
- Mã 1 nếu có vi phạm, nhánh không thể tới hoặc nhật ký lệch. Mã 2 cho lỗi đầu vào. Mã 3 khi còn thiếu bằng chứng, một nhật ký dở hoặc vượt giới hạn mà chưa thấy lỗi.
- Nếu còn thiếu và đã duyệt hết, `next_actions` gợi ý chuỗi ngắn nhất từ đầu đến một bước chuyển chưa thấy. Không tự thực thi gợi ý. Xác minh quyền và dùng dữ liệu thử riêng.

Ví dụ mẫu normal chỉ có write_ok, nên covered là 1/4 dù đã tới đích. Lặp lại nó vẫn thiếu lose_ack. Thêm reused gồm lose_ack, read_back và reuse thì đủ 4/4. Thuật toán chỉ đối chiếu nhật ký, không bảo đảm người ghi đã đo đúng, dữ liệu còn mới hay mọi lịch chạy đều an toàn. `runtime_verified` luôn false. Giữ dấu tệp từ cùng lượt chạy, kiểm riêng mã sản phẩm, driver, ánh xạ và dữ liệu ban đầu. Khi mã đổi, rà bước bị tách hoặc gộp và thay đổi điều kiện, chạy lại rồi thử làm sai một bước trên bản sao. Không hạ bất biến để lấy kết quả đạt. Xem [kiểm thử](../tests/test_trace_coverage.py) và [quy trình pstack](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/maintain-formal-verification-skill/SKILL.md).
