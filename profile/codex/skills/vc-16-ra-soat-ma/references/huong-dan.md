# QT16 · Rà soát và nghiệm thu mã · Hướng dẫn áp dụng

## Review theo hậu quả quan sát được

Đọc phần mã thay đổi cùng nơi gọi hàm và các quy tắc của dự án. OpenAI minh họa review cục bộ và trên pull request. Greptile đề xuất lập danh mục loại lỗi đáng bắt và lọc góp ý nhỏ không ảnh hưởng hành vi.

## Quyết định trong trường hợp dễ nhầm

So với bản gốc để phân biệt lỗi mới và lỗi có sẵn. Khi không phát hiện lỗi, nêu phần đã kiểm tra và phần chưa thử thay vì xác nhận mọi hành vi đều đúng.

## Cách đối chiếu

Một nhận xét hữu ích nêu vị trí, điều kiện gây lỗi, hậu quả và bước tái hiện. Kiểm tra độc lập nhánh của agent trước khi hợp nhất. Để bộ định dạng xử lý vấn đề trình bày.

## Đối chiếu hai tệp Python

Chạy từ thư mục dự án bằng Python 3.10+ với đường dẫn tới hai bản mã đầy đủ. Giữ bản gốc đúng phiên bản. Với test bị xóa toàn bộ, dùng bản sau là tệp trống đã biết. Tệp thiếu do lỗi truy cập không tương đương tệp rỗng.

```powershell
$review = "$env:USERPROFILE/.codex/skills/vc-16-ra-soat-ma/scripts/python_review.py"
python -I -B $review compare old_test.py new_test.py
python -I -B $review depth new_test.py --line 13 --line 19
```

Mỗi tệp dùng UTF-8, tối đa 512 KiB và 10.000 dòng. Không import mã được rà. Mã 1 liệt kê vị trí cần xem, mã 2 báo chưa đọc hoặc phân tích được. Mã 0 chỉ hoàn tất truy vấn độ sâu hoặc chưa thấy thay đổi theo mẫu so sánh. Khi tệp đã thay đổi, bỏ kết quả tọa độ cũ. Đối chiếu SHA-256 với bản thực chạy.

- So tên test cấp mô-đun và phương thức trực tiếp trong lớp. Kiểm các assertion nhiều dòng, thay đổi nhánh, đầu vào, dấu bỏ qua và tên trùng. Ví dụ thay `if enabled: check.assertEqual(actual, 42)` bằng điều kiện luôn sai giữ số assertion nhưng làm mất lần kiểm. Thử dữ liệu sai giá để xác nhận test bắt lỗi. Điều kiện thay đổi không mặc nhiên là lỗi.
- Depth đếm cấp INDENT của tokenizer Python. Một dòng đối số căn thẳng hàng có thể chiếm 20 khoảng trắng nhưng chỉ ở trong một khối. Xem cả kind và depth. Đừng bỏ qua phần logic sâu chỉ vì dòng đó là continuation.
- Chú thích cũ nằm gần thay đổi cần đọc lại theo hành vi. Chú thích trùng chữ ở nhiều nơi có thể báo dư. Các thay đổi ngoài hàm, fixture dùng chung, plugin, test tạo động, alias, decorator tùy biến hoặc cấu hình runner có thể lọt. Kết hợp bộ rà diff, danh sách test trước và sau, lượt chạy đối chứng và kiểm trạng thái thật.

Xem [ca kiểm](../tests/test_python_review.py) và [nguyên tắc đối chứng hành vi của pstack](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/principle-test-behavior-not-implementation/SKILL.md). Cách dùng AST và tokenizer là triển khai cục bộ.

### Khi test biến mất dù vẫn còn trong tệp

`before_tests` và `after_tests` đếm tên khai báo khác nhau trong mã. [Bộ nạp unittest](https://docs.python.org/3.12/library/unittest.html#unittest.TestLoader.loadTestsFromModule) tìm lớp TestCase và phương thức thực sự khả dụng. Theo [nguyên tắc thử hành vi](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/principle-test-behavior-not-implementation/SKILL.md#L9-L16), cố ý đưa đầu ra sai vào bản sao an toàn để xác nhận test thật sự bắt được.

- `class_header` báo thay đổi lớp cơ sở, đối số lớp hoặc decorator của lớp có khai báo test. `test_binding` báo ghi hoặc xóa tên lớp, hàm, phương thức sau khai báo. `selection` kiểm cả chỉ dấu bị gỡ. Dùng side và line để mở đúng phiên bản.
- [Ca kiểm chọn test](../tests/test_collection.py) bao phủ một số lệnh trực tiếp ở mô-đun và thân lớp. [Ca đổi phạm vi](../tests/test_scope.py) kiểm chuyển hàm chuẩn bị hoặc cờ bỏ qua sang lớp khác và đảo thứ tự ghi cùng tên. Đối chiếu cả hai phía khi đổi vị trí. Nhánh điều kiện, phép gán động, thừa kế nhiều tầng và tên thay thế vẫn có thể lọt. Một cảnh báo có thể là khôi phục test hợp lệ. Kiểm cả hành vi trên dữ liệu phân biệt khi ID giữ nguyên.

## Nguồn phương pháp

[V19 · OpenAI · 02:37](https://www.youtube.com/watch?v=HwbSWVg5Ln4&t=157s) · [V19 · OpenAI · 06:22](https://www.youtube.com/watch?v=HwbSWVg5Ln4&t=382s) · [V29 · AI Engineer · 06:31](https://www.youtube.com/watch?v=4UtrRVtUN_g&t=391s) · [V11 · GitHub · 04:42](https://www.youtube.com/watch?v=onVn-lnHZ9s&t=282s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.

## Phạm vi bằng chứng

[Video 2, 33–79 giây](https://www.facebook.com/reel/2045314459800877) và [pstack](https://github.com/cursor/plugins/tree/main/pstack) gợi ý rà thay đổi từ góc độc lập. Chốt kỳ vọng từ yêu cầu gốc trước khi đọc kết luận tác giả. Kiểm cả comment không đổi cạnh mã mới. Đừng suy rộng tỷ lệ comment phải xóa từ một dự án sang nơi khác.
