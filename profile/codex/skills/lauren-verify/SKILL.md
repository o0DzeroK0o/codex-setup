---
name: lauren-verify
description: Dùng khi sửa lỗi, đổi hoặc xác minh hành vi người dùng, kể cả khi chỉ có mô tả triệu chứng. Cũng dùng để lập bản đồ luồng thật và ngăn lỗi tái diễn.
---

Xác định điểm vào người dùng thực sự dùng, điều kiện ban đầu và kết quả họ cần quan sát. Suy ra từ dự án. Chỉ hỏi khi còn thiếu dữ kiện thiết yếu hoặc các cách hiểu dẫn tới hành vi khác nhau.

Với lỗi, tái hiện trước khi sửa. Với tính năng mới, chọn một luồng thành công và một trường hợp biên. Chạy lại qua UI, API hoặc CLI thật. Kiểm tra trạng thái sau khi mở lại hoặc đọc lại nếu yêu cầu liên quan đến lưu trữ. Ghi lệnh hay thao tác, kỳ vọng, kết quả quan sát và phần chưa kiểm chứng.

Ưu tiên driver hiện có. Với CLI chạy rồi thoát, dùng [verify_cli.py](scripts/verify_cli.py) và xem `--help`. Chọn dòng đầu ra mà người dùng thật sự phụ thuộc. Với UI phụ thuộc thời gian, lưu trace hoặc video. Với nhiều tổ hợp đầu vào, giữ trường hợp nhỏ nhất tái hiện lỗi.

Khi lỗi lặp lại, ưu tiên API hoặc kiểu dữ liệu khiến lựa chọn sai không thể biểu diễn. Nếu vẫn cần lựa chọn đó ở nơi khác, đặt lint hoặc test tại ranh giới hẹp nhất. Thử cả ca sai lẫn ca hợp lệ. Khi được giao thiết lập quy trình lâu dài, lưu driver và bản đồ luồng vào bộ kiểm thử của dự án.

Sau sửa, chạy lại ca gốc với cùng kỳ vọng và một ca đối chứng. Thử ca biên và lỗi theo rủi ro trong môi trường an toàn. Nếu lỗi, đọc sai lệch đầu tiên trước khi sửa tiếp. Nếu bị chặn, nêu điều kiện thiếu. Rà diff mã và test so với bản gốc, tìm kiểm tra bị bỏ hoặc yếu đi. Đối chiếu yêu cầu, hợp đồng, comment và hành vi. Với mỗi kết luận, gắn thư mục, lệnh hoặc thao tác, mã thoát nếu có, kỳ vọng, quan sát và giới hạn. Dùng review độc lập khi phù hợp và khả dụng.

Khi tạo hoặc sửa hướng dẫn, kể cả mẫu, kiểm ngay sau lần ghi đầu và sau mỗi bản sửa kiểm được. Khi đổi bộ kiểm, từ ~/.codex chạy `python -B skills/lauren-verify/scripts/check_install.py --tests`. [CLI](scripts/check_install.py) chạy kiểm toàn bộ hướng dẫn trực tiếp, 48 quy tắc và hai bộ unittest trong scripts, tests. Đọc mã thoát, JSON, số ca thực chạy và ID so với [mốc đã duyệt](assets/suite-ids.json). Bỏ `--tests` để chỉ kiểm tĩnh. Mã 1 báo sai lệch, 2 báo lỗi chạy hoặc đầu vào. Chỉ chạy test trên bản tin cậy. Khi lỗi, xem [lệnh riêng và cách giữ mốc](references/check-install.md).

`--all` kiểm AGENTS.md gốc và skills/*/SKILL.md trực tiếp, trừ thư mục ẩn và symlink thư mục. Chỉ định riêng các mẫu ngoài cây này. Bộ kiểm bỏ qua ví dụ giữa dấu nháy ngược trên cùng dòng. `--wait-change 60 AGENTS.md` chờ một lần sau tín hiệu ready, hết hạn trả 3. Có thể bỏ lỡ sửa nhanh rồi hoàn tác. Xem [cách thử sự kiện](scripts/guide-review.md) và [test](scripts/test_guide_events.py).

Khi sửa AGENTS.md hoặc SKILL.md, từ gốc chứa các tệp, chạy [check_guides.py](scripts/check_guides.py) bằng Python 3.10+ với các đường dẫn tương đối đã sửa. Ví dụ tại ~/.codex

```powershell
python -B skills/lauren-verify/scripts/check_guides.py AGENTS.md skills/lauren-verify/SKILL.md skills/vc-17-chon-co-che/SKILL.md
```

CLI chỉ đọc. JSON liệt kê số lượt tham chiếu và lỗi từng tệp. Mã 1 thì sửa lỗi được báo và chạy lại, mã 2 thì kiểm tra tham số, đường dẫn và UTF-8. Mã 0 chỉ bao phủ cấu trúc đơn giản, name và description một dòng của Skill, liên kết Markdown nội bộ trong thư mục, tên VC/SOP và lauren-verify trong dấu nháy ngược cùng đường dẫn project-workflow theo mẫu AGENTS hiện có. Tự kiểm ý nghĩa, lệnh và khả năng kích hoạt. Xem [bài thử](scripts/test_check_guides.py).

Nếu hai lượt sửa dựa trên cùng giả định vẫn thất bại, dừng vá và kiểm chứng giả định bằng quan sát; xét giả thuyết khác và báo hạn chế. Lint và test không thay thế review thiết kế, ngữ nghĩa hoặc người duyệt khi cần.

Khi thay đổi quy tắc tự chọn VC hoặc SOP, từ ~/.codex chạy `python -B skills/lauren-verify/scripts/check_routes.py --full`. [Bộ kiểm](scripts/check_routes.py) so các dòng có mũi tên với thư mục đã cài và kiểm mẫu policy đơn giản. Tùy chọn này đối chiếu thêm 32 số VC và 16 số SOP, vị trí nhóm và mô tả trùng trong nhóm. Khi chủ ý thay đổi danh mục, rà lại cả danh mục kỳ vọng và test. Mã 1 cần rà lại, mã 2 là lỗi đọc. Mã 0 chỉ xác nhận cấu trúc. Đối chiếu riêng [danh sách Codex](https://developers.openai.com/codex/app-server/) và ca chọn đúng, bỏ qua theo [hướng dẫn Skill](https://developers.openai.com/codex/skills/).

Với CLI có đầu ra cố định, thêm `--exact` trước `--` để so đủ hai luồng theo thứ tự từng luồng. Nếu chỉ yêu cầu một dòng xuất hiện, kiểm riêng trạng thái cuối và các lỗi sau đó trước khi kết luận.

Với bộ `unittest` có số ca và tên bắt buộc đã chốt, dùng [verify_suite.py](scripts/verify_suite.py) trên mã tin cậy. So ID đã chạy thành công với mốc độc lập. Không giảm số ca hoặc thay tên kỳ vọng chỉ để qua kiểm tra. Xem [cách kiểm hồi quy](references/bang-chung.md#kiểm-hồi-quy-unittest).

Với phép kiểm mới, thử một bản cố ý sai và một bản đổi cách viết nhưng giữ kết quả. Ca sai phải trượt vì đúng nguyên nhân. Kiểm riêng ID thực chạy khi tên test có thể bị gán lại hoặc lớp bị thay thế.

## Tháp ngược và bằng chứng trước mã

- Khi agent lặp lỗi, chọn tầng cao nhất có thể chặn lỗi. Ưu tiên API hoặc kiểu dữ liệu → phân tích tĩnh → kiểm chứng lúc chạy hoặc hình thức → hướng dẫn → người rà soát. Ghi thuộc tính cần giữ, thử ca vi phạm lẫn đối chứng và giữ test hồi quy. Phân biệt kiểm thử bằng ví dụ với chứng minh trên một mô hình.
- Xem kết quả chạy từ đúng phiên bản trước khi rà diff. Đối chiếu điểm vào, đầu vào, trạng thái cuối và ca đối chứng. Nếu có thay đổi liên quan sau lần chạy, kiểm lại. Giữ người duyệt trực tiếp với hạ tầng, cơ sở dữ liệu và triển khai.
- Dùng [deslop_diff.py](scripts/deslop_diff.py) với `--review` trên diff để tìm test bị bỏ, điều kiện đổi và chú thích có thể sai. Kiểm riêng tệp mới chưa theo dõi bằng `--files`. Chỉ kết luận sau khi đối chiếu hành vi, kể cả khi số assertion giữ nguyên.
- Khi cần bộ kiểm riêng, dùng [scaffold_verify_skill.py](scripts/scaffold_verify_skill.py) sau khi làm thử một luồng. Chỉ pha run kiểm hành vi CLI. Đọc [cách chạy, ca sai và giới hạn](references/bang-chung.md) trước khi dùng hai script này.

Phương pháp của Lauren Tan. [Bài nói tại AI Engineer](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine) · [pstack](https://github.com/cursor/plugins/tree/main/pstack)
