# QT10 · TDD theo hành vi · Hướng dẫn áp dụng

## Thực hiện TDD từng hành vi

Viết một test mới, quan sát nó thất bại đúng nguyên nhân, sửa tối thiểu để test đạt rồi cải thiện cấu trúc. Chạy lại nhóm test liên quan sau thay đổi. Matt Pocock khuyến nghị làm từng test để hạn chế sinh hàng loạt giả định chưa kiểm chứng.

## Quyết định trong trường hợp dễ nhầm

Chọn giá trị kỳ vọng từ quy tắc đã duyệt hoặc phép tính độc lập. Nếu hàm tạo dữ liệu kỳ vọng dùng lại logic đang sửa, tách nó trước khi đánh giá kết quả.

## Cách đối chiếu

Dừng nếu test mới đã xanh trước khi có tính năng. Kiểm tra lại điều kiện xác nhận, dữ liệu và đường chạy thực tế.

## Nguồn phương pháp

### Chạy cùng một phép đo trên hai phiên bản

Dùng Python 3.12, từ thư mục công việc tin cậy. Duyệt mã hai phiên bản, driver và mọi tác động trước khi chạy. Không dùng với bản vá lạ, dịch vụ thật, dữ liệu riêng hoặc tác vụ ghi không thể lặp lại. Thư mục tạm và cờ -I không phải sandbox. Tiến trình vẫn có quyền của tài khoản hiện hành.

1. Chốt kế hoạch trước khi đo. Xem [hai ca giá mẫu](../assets/price-plan.json). Giữ dấu SHA-256 của bản đã duyệt riêng. Không lấy dấu từ tệp đang nghi vấn. Mỗi ca có ID, input, kết quả lỗi đã quan sát trên bản trước và kỳ vọng độc lập trên bản sau. Với đối chứng, before và after phải bằng nhau. Cần 2–16 ca có đầu vào phân biệt, gồm cả ca sửa và đối chứng.
2. Chọn cùng một driver Python đã kiểm. Mỗi lần driver nhận đường dẫn phiên bản làm đối số đầu, đọc một đối tượng JSON qua stdin và in một đối tượng JSON quan sát được. Đòi mã 0, stderr trống cho cả hai phiên bản. Nếu kiểm việc bị từ chối, driver phải đọc kết quả thật của ứng dụng rồi đưa lý do, mã thoát và tác động vào JSON. Lỗi khởi động hoặc thiếu dữ liệu phải làm driver dừng có lỗi. Không đưa kỳ vọng vào driver.
3. Chạy lệnh với các tệp đã duyệt và biến môi trường PLAN_SHA256 đã chốt. Nếu cần thử độc lập với dữ liệu giả, dùng lệnh unittest ở phần ví dụ của Skill.

```powershell
python -I -B "$env:USERPROFILE/.codex/skills/vc-10-tdd/scripts/pair.py" plan.json --pin "$env:PLAN_SHA256" --before old.py --after new.py --driver measure.py
```

Mỗi lần đo dùng thư mục tạm và tiến trình riêng. Giới hạn cho tiến trình trực tiếp mặc định 15 giây, cho chỉnh từ 1 đến 60 qua --timeout. Không kiểm soát toàn cây tiến trình, dung lượng đĩa tạm hay tác động bên ngoài. Mỗi tệp mã tối đa 1 MiB. Kế hoạch và kết quả JSON tối đa 256 KiB mỗi tệp. Từ chối khóa trùng, giá trị không hữu hạn và số thập phân bị đổi khi đọc rồi in lại. Dùng chuỗi chuẩn hóa hoặc số nguyên theo đơn vị nhỏ nhất nếu cần số thập phân chính xác.

Mã 0 cần đủ lượt khớp. Mã 1 dừng tại ca lệch đầu tiên. Mã 2 báo thiết lập, đầu vào, phiên bản đổi giữa chừng hoặc driver lỗi. Dấu được kiểm trước và sau từng lần chạy trên bốn tệp đã chọn. Không bao phủ thư viện ngoài, driver báo sai, dữ liệu bị đổi rồi trả lại giữa hai lần kiểm. Một kết quả khớp chỉ xác nhận các ca trong kế hoạch. Đối chiếu riêng tác động cuối và hành vi ứng dụng.

Dựa trên [TDD của pstack](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/tdd/SKILL.md) và [phép thử qua hành vi](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/principle-test-behavior-not-implementation/SKILL.md). Lược đồ và script là phần do dự án thiết kế.

### Tài liệu trước đây

[V17 · Matt Pocock · 00:56](https://www.youtube.com/watch?v=hYZdIwFIy-c&t=56s) · [V17 · Matt Pocock · 03:22](https://www.youtube.com/watch?v=hYZdIwFIy-c&t=202s) · [V17 · Matt Pocock · 04:04](https://www.youtube.com/watch?v=hYZdIwFIy-c&t=244s) · [V06 · Missing Semester · 32:00](https://www.youtube.com/watch?v=sTdz6PZoAnw&t=1920s) · [V13 · AI Engineer · 44:15](https://www.youtube.com/watch?v=-QFHIoCo-Ko&t=2655s) · [V17 · Matt Pocock · 00:31](https://www.youtube.com/watch?v=hYZdIwFIy-c&t=31s) · [V18 · Playwright · 04:51](https://www.youtube.com/watch?v=_AifxZGxwuk&t=291s) · [V14 · Matt Pocock · 35:11](https://www.youtube.com/watch?v=hX7yG1KVYhI&t=2111s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.
