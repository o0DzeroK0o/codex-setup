# Từ lỗi lặp lại đến bằng chứng kiểm tra

## Chọn phép kiểm

1. Ghi điểm vào, dữ liệu ban đầu, thao tác, trạng thái mong đợi, ca đối chứng và cách trả lại dữ liệu thử. Gắn kết quả với phiên bản thực tế, gồm cả thay đổi chưa commit và cấu hình liên quan.
2. Nếu một giá trị sai không bao giờ hợp lệ, loại nó khỏi API. Nếu sai theo vị trí, thử lint tại đúng ranh giới. Nếu chỉ sai khi chạy, kiểm bất biến qua luồng thật. Với nhiều thứ tự sự kiện, sinh chuỗi thao tác và giữ ví dụ lỗi ngắn nhất cùng seed nếu có.
3. Với trạng thái đồng thời khó phân tích, cân nhắc mô hình hữu hạn. Ghi giả định, thuộc tính, giới hạn và cách nối lại với ứng dụng. Chạy vài ví dụ chưa chứng minh mọi trạng thái. Việc kiểm một mô hình chỉ bao phủ mô hình đó.
4. Ví dụ đơn hàng thử đi từ nháp sang xác nhận. Gửi lại cùng mã sau khi mất phản hồi phải giữ một đơn. Hai mã khác nhau phải cho hai đơn. Đọc lại danh sách sau khi mở mới. Ảnh thông báo thành công không đủ để đếm đơn.

## Tạo một driver cho CLI chạy rồi thoát

Ví dụ PowerShell từ gốc dự án thử được phép ghi, dùng thư mục đích mới.

```powershell
$tools = "$env:USERPROFILE/.codex/skills/lauren-verify/scripts"
python -B "$tools/scaffold_verify_skill.py" --name verify-demo --output-dir . --app-cmd python --dry-run
python -B "$tools/scaffold_verify_skill.py" --name verify-demo --output-dir . --app-cmd python
python -B "$tools/check_guides.py" verify-demo/SKILL.md
python -B ./verify-demo/scripts/verify.py doctor
python -B ./verify-demo/scripts/verify.py run --stdout-line ready -- python -c "print('ready')"
python -B ./verify-demo/scripts/verify.py run --stdout-line ready -- python -c "print('not ready')"
python -B ./verify-demo/scripts/verify.py cleanup
```

Hai lệnh run lần lượt trả 0 và 1. Đây là tự kiểm driver. Đổi thành lệnh, dữ liệu và tín hiệu của ứng dụng thật trước khi kết luận về sản phẩm. `--app-cmd` chỉ lưu gợi ý không chứa bí mật. Doctor chỉ tìm chương trình. Với đường dẫn phức tạp, dùng `doctor --executable` kèm đường dẫn tệp chạy. Cleanup mặc định không quản lý dữ liệu ứng dụng. Khi cần dọn, theo dõi từng tài nguyên tự tạo và hoàn tác cả khi lỗi.

Mặc định, run và verify_cli.py so mã thoát mặc định 0 hoặc `--exit-code` được chỉ định và từng dòng đầy đủ trong đúng luồng `--stdout-line` hoặc `--stderr-line`. Phân biệt hoa thường, bỏ qua thứ tự và cho phép dòng phụ. Yêu cầu hai lần thì cần hai dòng. Mã 1 là sai kỳ vọng, 2 là lỗi đầu vào hoặc thực thi. Ghi lệnh đã che bí mật, thư mục, thời điểm và kết quả. Chỉ dùng lệnh tin cậy, lượng đầu ra hữu hạn. Timeout chỉ áp dụng cho tiến trình trực tiếp. Dùng driver khác cho máy chủ, UI, trạng thái lưu, thứ tự giữa hai luồng hoặc tác vụ cần theo dõi tiến trình con.

Dùng `--exact` trước `--` khi biết toàn bộ đầu ra. Khai báo từng dòng bằng `--stdout-line` hoặc `--stderr-line` theo thứ tự trong mỗi luồng. Luồng bỏ trống phải rỗng. Chấp nhận LF, CRLF hoặc thiếu dấu xuống dòng cuối. Ví dụ `--exact --stdout-line ready` sẽ loại `ready` kèm một dòng `failed`. Không suy ra thứ tự giữa hai luồng. Mẫu tạo trước khi có tùy chọn cần kiểm tra `run --help`.

## Kiểm hồi quy unittest

Chạy từ gốc Codex với Python 3.10+ trên mã đã tin cậy. Ví dụ bên dưới kiểm một tệp của chính bộ kiểm.

```powershell
python -B skills/lauren-verify/scripts/verify_suite.py skills/lauren-verify/tests --pattern test_verify_cli.py --count 6 --require test_verify_cli.VerifyCliTests.test_matching_output_cannot_hide_exit_mismatch
```

Dùng số ca đã duyệt. Lặp `--require` cho từng ID bắt buộc. Chỉ ID được ghim mới ngăn được việc thay ca khác mà vẫn đủ số lượng. Đổi ID ví dụ thành tên không tồn tại phải cho mã 1 và ghi tên trong `missing_success`. Xem `successful_ids`, số chạy, lỗi và số bỏ qua. Mã 0 cần đủ số ca thành công, ID khác nhau và đủ tên yêu cầu. Skip, expected failure, lỗi nhập mô-đun do unittest ghi nhận hoặc ca vắng đều trả 1. Đầu vào sai, mất báo cáo, hết giờ hay tiến trình chạy lỗi trả 2.

Công cụ chạy test thật trong tiến trình Python với `-I -B`. Đây không phải sandbox. Giới hạn mặc định 120 giây chỉ áp dụng cho tiến trình trực tiếp. Nếu dự án phụ thuộc môi trường nhập mô-đun riêng, có ca bỏ qua theo thiết kế hoặc dùng framework khác, chạy lệnh gốc và kiểm danh tính ca trong báo cáo của nó. Luôn đối chiếu hành vi mà test kiểm.

## Kiểm phạm vi diff

Từ gốc kho mã, dùng `python -B "$tools/deslop_diff.py" --review --staged` với phần sắp commit. Mặc định đọc phần chưa stage của tệp đã theo dõi. Dùng `--git-base REF` cho thay đổi so với mốc đã xác định. Kiểm riêng tệp mới chưa được theo dõi bằng `--files`. Với `--diff-file`, dùng unified diff văn bản UTF-8 đường dẫn tương đối. Nếu không có hunk, diff rỗng, nhị phân hoặc cú pháp không được hỗ trợ, kiểm lại đầu vào và phạm vi. Mã 2 không có nghĩa là đã rà xong.

Với `--review`, Git cung cấp ba dòng ngữ cảnh mỗi phía. Mã 1 yêu cầu rà thêm khi phát hiện thay đổi assertion, xóa test hay tệp test, chỉ thị bỏ qua hoặc chú thích sát thay đổi. `test_context` chỉ ra dòng sửa cùng hunk với assertion giữ nguyên, kể cả tham số nhiều dòng. `side=old` trỏ về bản gốc, `side=new` trỏ vào bản mới. Thử đầu vào phân biệt hành vi trước và sau. Nếu diff đầu vào thiếu ngữ cảnh, bộ kiểm có thể bỏ sót. Không kết hợp `--review` với `--files`.

Mã 0 chỉ cho biết không có cảnh báo từ các mẫu đã xét. Mã 1 yêu cầu xem `findings`. Dù mã 0, xem `scope.assertion_review` và `deleted_files`. Dòng cũ thuộc phiên bản gốc. Ví dụ đổi `assert n == 1` thành `assert n >= 0` vẫn có một kiểm tra nhưng cho qua n = 2. Thử lại bằng dữ liệu vi phạm. Phép dò từng dòng có thể bỏ sót biểu thức nhiều dòng, chuỗi, tệp đổi tên, test nằm ngoài quy ước và chú thích cũ cạnh dòng thay đổi. Kích thước tệp dựa trên bản hiện có trên đĩa nếu đọc được. Không tự động xóa chú thích, nhất là lý do, giấy phép và chỉ thị công cụ.

## Căn cứ

- [Lauren Tan, AI Engineer](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine) ở 02:07, 02:43, 08:18 và 10:36–10:56. [Video 3, 12–65 giây](https://www.facebook.com/reel/1180636287830388) và [video 7, 33–93 giây](https://www.facebook.com/reel/1140210715528817) nhấn mạnh bằng chứng quan sát được.
- [Video 2, 33–79 giây](https://www.facebook.com/reel/2045314459800877) và [pstack](https://github.com/cursor/plugins/tree/main/pstack) gợi ý rà sai lệch. Giữ chú thích còn giá trị là quyết định cho bộ này.
- [Video 6, 18–89 giây](https://www.facebook.com/reel/1183066720831212) và [trao đổi với Matt Pocock](https://www.youtube.com/watch?v=MN9dGgmLyso) gợi ý tách CLI và bản đồ luồng. Mã thoát và cấu trúc JSON là quy ước cục bộ.
