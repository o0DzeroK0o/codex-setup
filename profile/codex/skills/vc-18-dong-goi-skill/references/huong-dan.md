# QT18 · Đóng gói quy trình · Hướng dẫn áp dụng

## Đóng gói sau khi quy trình đã chạy được

Trong dự án video của Hỏi Dân IT, tác giả đóng gói quy trình vào SKILL.md rồi gặp tình huống gọi skill chưa được. Việc tệp tồn tại chưa chứng minh công cụ nhận diện và áp dụng đúng.

## Quyết định trong trường hợp dễ nhầm

Đặt tên thư mục trùng name. Ghi name và description ở đầu SKILL.md trong khối YAML. Dùng đường dẫn tương đối. Phân biệt việc phát hiện trong danh sách, gọi đích danh, tự chọn đúng và thực hiện thành công.

## Cách đối chiếu

Ghi đầu vào, bước thực hiện, đầu ra và cách xác minh. Thử trong phiên mới với dữ liệu khác. Nếu công cụ chưa nhận, kiểm tra đường dẫn, thử yêu cầu đọc trực tiếp và xác nhận bước nào thực sự chạy.

## Kiểm tra trước khi mang script Python sang máy khác

Chọn thư mục cha và các tên Skill sẽ đóng gói, kể cả phụ thuộc. Ví dụ từ .codex trên Python 3.12 với bộ cá nhân đã tin cậy.

```powershell
python -I -B skills/vc-18-dong-goi-skill/scripts/check_package.py skills sop-05-agent-loop lauren-statecheck
```

Bộ kiểm đọc tệp Python trong scripts của từng Skill đã nêu, bỏ qua thư mục test, tests, __pycache__ và tên mô-đun test, tests, test_* hoặc *_test. Tối đa 256 script UTF-8, 512 KiB mỗi tệp. Dùng thư mục thật, tên Skill viết thường, không liên kết thư mục. Chỉ dùng cho Skill có script Python.

- Mã 0 nghĩa là biên dịch được trong bộ nhớ và không có cảnh báo theo mẫu đã biết. Đối chiếu files và edges với gói thật. Mã 1 chỉ ra tệp và dòng cần rà. Mã 2 báo thiếu nguồn, thư mục không phù hợp hoặc lỗi phân tích, kể cả lỗi phạm vi mà [ast.parse](https://docs.python.org/3.12/library/ast.html#ast.parse) chưa bắt.
- Cảnh báo import tên mô-đun test trong script chạy thật, kể cả helper. Kiểm đường dẫn dạng `Path(__file__).resolve().parents[2] / "ten-skill/scripts/helper.py"` với chỉ số tương ứng thư mục cha. Kiểm cả phụ thuộc của Skill cùng gói. Không tự nạp tệp từ Skill ngoài danh sách.
- Kiểm thêm tệp Python cùng thư mục theo `Path(__file__).with_name("helper.py")` hoặc `Path(__file__).parent / "util/helper.py"`, kể cả khi chèn resolve() sau Path. Tên động trong with_name cần rà riêng. Đường dẫn động sau parent, biến trung gian và chuỗi ghép bằng nhiều phép chia có thể lọt. Tệp tùy chọn có thể gây cảnh báo dư. Kiểm bằng [các ca phân biệt](../tests/test_neighbor.py).
- Thư viện bên ngoài có tên giống test có thể gây báo dư. Phép ghép đường dẫn khác, import động hoặc gián tiếp qua biến, tên xuất lại, tệp dữ liệu, môi trường và gói ngoài có thể lọt. Đây là kiểm tĩnh. Cần chạy thử một ví dụ trên bản sao gói tin cậy đã loại test và một đối chứng thiếu phụ thuộc.

Nguồn của ý tưởng dùng đường dẫn để kiểm ranh giới là [phụ đề phỏng vấn 14:25–15:16](https://www.youtube.com/watch?v=oUxt3qG3QvE&t=865s). Cách áp dụng theo [nguyên tắc chuyển quy tắc vào cấu trúc](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/principle-encode-lessons-in-structure/SKILL.md). Các mẫu Python là [thiết kế và phép thử cục bộ](../tests/test_package.py).

## Đối chiếu danh sách theo dự án

Chạy [check_registry.py](../scripts/check_registry.py) từ thư mục .codex chứa skills. Chỉ dùng với CLI, cấu hình và dự án đã tin cậy. Chọn đúng thư mục làm việc cần kiểm ở --project. Dùng danh sách tên chốt trước từ yêu cầu, không suy ngược từ những tên còn thấy khi đang điều tra thiếu Skill.

```powershell
python -I -B skills/vc-18-dong-goi-skill/scripts/check_registry.py --project . --cli codex.exe lauren-verify vc-18-dong-goi-skill
python -I -B skills/vc-18-dong-goi-skill/scripts/check_registry.py --project . --cli codex.cmd lauren-verify vc-18-dong-goi-skill
```

Script dùng [kết nối stdio](../scripts/probe_loading.py) tới app-server theo cấu hình hiện hành và gọi [skills/list](https://learn.chatgpt.com/docs/app-server) với forceReload. Không gửi lượt cho mô hình. CLI có thể cập nhật bộ nhớ đệm và tạo Skill hệ thống khi khởi động. Kết quả có đường dẫn dự án, cần che nếu chia sẻ ra ngoài.

- Mã 0 yêu cầu mỗi tên có đúng một bản bật, khớp đường dẫn tuyệt đối tới skills/tên/SKILL.md và tệp tồn tại. So đường dẫn theo nền tảng, không hợp nhất bí danh hay liên kết. Chỉ áp dụng cho danh sách đã nêu, 1 đến 256 tên khác nhau, tối đa 64 ký tự chữ thường ASCII, số, gạch ngang hoặc gạch dưới, mở đầu bằng chữ hoặc số.
- Mã 1 báo thiếu tệp, thiếu tên, trùng tên, sai đường dẫn hoặc bị tắt. [Codex có thể liệt kê nhiều bản cùng tên](https://learn.chatgpt.com/docs/build-skills). Quy ước kiểm cục bộ yêu cầu rà cả trường hợp bản trùng bị tắt. Không tự xóa hay bật lại bản nào.
- Mã 2 báo đầu vào hoặc phiên kiểm không đủ tin cậy, kể cả sai thư mục trả về, lỗi danh sách hay hết hạn RPC 50 giây. Rà dữ liệu đầu vào và CLI trước khi kết luận. Không có kết luận về nội dung, chính sách tự chọn hoặc hành động đã thực hiện từ riêng danh sách.

Theo [pstack về đóng gói Skill](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/poteto-mode/playbooks/authoring-a-skill.md), kiểm cả cấu trúc và tài nguyên liên quan. [Phép thử theo thư mục](../tests/test_registry.py) là phần áp dụng cho Codex, bổ sung cho kiểm tĩnh.

## Kiểm tên trong đầu vào ban đầu

Khi điều tra vì sao CLI không gợi ý Skill, thêm --preview vào lệnh đối chiếu danh sách. Chỉ nêu những tên cần có trong danh sách đầu vào. Chạy từ .codex cho dự án tin cậy.

```powershell
python -I -B skills/vc-18-dong-goi-skill/scripts/check_registry.py --project . --cli codex.exe --preview lauren-verify vc-18-dong-goi-skill
```

Nếu danh sách ban đầu từ skills/list đã lệch, preview bằng null và mã 1. Khi khớp, công cụ gọi thêm `debug prompt-input` trong đúng thư mục với một câu cố định, giới hạn 40 giây. Bản xem trước có thể chứa dữ liệu riêng. Công cụ xử lý trong bộ nhớ, không ghi nội dung prompt hay mô tả ra báo cáo. Chỉ đọc đúng khối danh sách Skill của vai trò developer. Không đếm tên trong ví dụ, công cụ hoặc lời người dùng.

- Xem preview.matched và preview.issues. Mã 1 khi tên thiếu, trùng hoặc dẫn sai tệp. Đối chiếu chính sách cho phép gọi ngầm và giới hạn ngữ cảnh. Tên vắng có thể đúng chủ đích. Giữ thiết lập của người dùng.
- preview.described liệt kê các tên có phần mô tả hiển thị. Phần này có thể bị rút ngắn. Mô tả vắng không làm hỏng kiểm tên. Mã 2 nếu lỗi CLI hoặc không đọc được định dạng hỗ trợ, gồm trường hợp không có khối danh sách, bảng bí danh lạ hoặc kết quả lớn hơn 8 MiB.
- Hai lần đọc diễn ra tuần tự. Nếu cấu hình hoặc tệp thay đổi giữa hai lần, kiểm lại khi ổn định. Kết quả chỉ áp dụng cho CLI, dự án và lần dựng đầu vào đó. Chưa biết mô hình có tự chọn, đọc nội dung hay thực hiện đúng.

[Tài liệu Codex về mô tả và giới hạn ngữ cảnh](https://learn.chatgpt.com/docs/build-skills) nêu thay đổi mặc định từ CLI 0.176.0. [pstack về quản lý ngữ cảnh](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/principle-guard-the-context-window/SKILL.md) gợi ý giới hạn dữ liệu mỗi bước. [Bộ đọc bản xem trước](../tests/test_preview.py) và [ca CLI](../tests/test_preview_cli.py) là thiết kế riêng cho định dạng đã thử.

## Thử cách Codex nạp Skill trên Windows

Đo ở bốn điểm. Danh sách cho biết tên và đường dẫn. Khối Skill trong yêu cầu cho biết nội dung được gắn vào lượt. Hành động có dấu vết và kết quả cuối cho biết quy trình được thực hiện. Chỉ đánh giá khả năng tự chọn khi yêu cầu không gắn sẵn Skill và đã quan sát mô hình thật.

Từ thư mục cá nhân .codex với Python 3.12 và Codex CLI tin cậy trên PATH, chọn lệnh theo bản muốn thử.

```powershell
python -I -B skills/vc-18-dong-goi-skill/scripts/probe_loading.py --cli codex.exe
python -I -B skills/vc-18-dong-goi-skill/scripts/probe_loading.py --cli codex.cmd
```

Mỗi lần tạo một thư mục tạm, CODEX_HOME riêng và Skill giả demo-school có dấu mới. Script khởi chạy app-server qua stdio. Sáu lượt tạm thời dùng nhà cung cấp thử chỉ lắng nghe trên 127.0.0.1. Máy chủ đối chiếu đúng yêu cầu đầu vào và chủ động trả 400 có dấu riêng trước suy luận. Giới hạn 50 giây cho trao đổi RPC. Không chuyển khóa API từ môi trường cha. Dọn dữ liệu tạm sau chạy. Chỉ dùng trên máy tin cậy, đây không phải biện pháp cách ly ở mức hệ điều hành.

Mã 0 cần đủ sáu quan sát và bốn điều kiện bắt buộc. Gọi kèm trường skill phải nạp đúng nội dung một lần. Câu thường, dịch tên trần và tên thiếu phải có 0 lần. Hai ca có ký hiệu đô la trong văn bản được ghi riêng để theo dõi khác biệt phiên bản. Mã 1 báo sai số lần nạp, mã 2 báo thiếu điều kiện, lỗi giao thức hay kết quả không đủ tin cậy. Xem trường description_in_catalog để biết mô tả có xuất hiện hay chỉ có tên trong danh sách đầu. Mô tả vắng mặt không chứng tỏ Skill bị tắt.

Đây là phép thử cơ chế bằng mẫu tổng hợp. Để nghiệm thu một Skill thực, đối chiếu thêm tên, đường dẫn, phiên bản, chính sách, bằng chứng thực hiện và kết quả qua đúng điểm vào sử dụng. Không đưa dữ liệu riêng vào phép thử.

Áp dụng cách [kiểm trực tiếp](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/principle-prove-it-works/SKILL.md) từ pstack. Đối chiếu [cách gọi trong Codex](https://learn.chatgpt.com/docs/build-skills) và [đầu vào App Server](https://learn.chatgpt.com/docs/app-server). Phép thử HTTP là cách đo cục bộ do dự án xây dựng.

## Bổ sung sau thực hành · 15/12/2026

Khi nhận kiến thức mới, đọc [quy trình thẩm định](cap-nhat-kien-thuc.md). Kiểm tra theo từng ý, chọn nơi lưu chính, thử lại và ghi giới hạn. Khi chỉ nhận yêu cầu tóm tắt, giữ nguyên các tệp.

## Từ lần chỉnh tay đến lượt thử không cần nhắc

Lưu lại một sai lệch quan sát được, câu sửa đã được xác nhận, điều kiện áp dụng và kết quả phải giữ. Tách tên riêng, đường dẫn tạm, nội dung nhạy cảm và quyền chỉ cấp cho lượt đó. Ưu tiên sửa ở kiểu dữ liệu, mã hay phép kiểm nếu có thể diễn tả chính xác.

Thử theo cùng tiêu chí với ca ban đầu, ca mới tương tự chưa dùng để soạn và một ca phải bỏ qua. Chỉ cung cấp thông tin mà một phiên mới thực sự có. Kiểm đầu ra, tác động và lần nào còn cần người nhắc. Ghi rõ đã thử bằng tay, bằng script hay với mô hình. Khi lỗi lặp, đề xuất sửa nhỏ có ca hồi quy. Tách bước duyệt và cài khỏi bước đề xuất. Không tự đọc lịch sử toàn tài khoản, mở quyền hoặc bật lịch.

[Trao đổi với Peter Yang ở 39:55–41:39](https://www.youtube.com/watch?v=xZ5TEaleUdg&t=2395s) mô tả quan sát, sửa, viết Skill và chỉ cân nhắc lịch khi đã có thể gọi ngắn gọn. [Đoạn 20:27–21:23](https://www.youtube.com/watch?v=xZ5TEaleUdg&t=1227s) nêu việc đề xuất cải tiến từ lỗi lặp. Phụ đề tự động tiếng Anh. Bộ ba ca đối chiếu là cách kiểm cục bộ.

## Nguồn phương pháp

[V04 · Hỏi Dân IT · 4:27:19](https://www.youtube.com/watch?v=WiSSUVjvG8o&t=16039s) · [V04 · Hỏi Dân IT · 4:28:29](https://www.youtube.com/watch?v=WiSSUVjvG8o&t=16109s) · [V04 · Hỏi Dân IT · 4:28:54](https://www.youtube.com/watch?v=WiSSUVjvG8o&t=16134s) · [V02 · Quang Coder · 33:31](https://www.youtube.com/watch?v=K-uyMNSoFhk&t=2011s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.
