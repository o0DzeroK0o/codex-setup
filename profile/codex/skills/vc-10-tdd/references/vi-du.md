# QT10 · TDD theo hành vi · Ví dụ

## Lệnh gọi minh họa

Từ .codex, chạy `python -I -B -m unittest discover -s skills/vc-10-tdd/tests -v` với bộ mẫu tin cậy. [Bài kiểm](../tests/test_pair.py) tạo tệp tạm cho hai phiên bản và một driver chung. Giá 50 giảm 8 phải sửa từ 41 thành 42. Giá 50 không giảm vẫn giữ 50. Nếu bản sau vô tình cộng 1 ở ca không giảm, bộ kiểm chỉ ra ca no_discount ở giai đoạn after. Nếu bản trước đã trả 42, kết quả dừng ở giai đoạn before. Đây là ví dụ số học, chưa phải kiểm chứng ứng dụng bán hàng.

### Dùng Skill

~~~text
Dùng $vc-10-tdd để viết test trước cho quy tắc giảm 15% trên tổng giỏ và làm tròn lên một lần.
~~~

## Tình huống và đầu vào

- **Quy tắc đã duyệt**  Giảm 15% trên tổng giỏ, làm tròn lên một lần
- **Đầu vào và đáp án độc lập**  Hai dòng 1005 theo đơn vị nhỏ nhất, cần trả 1709
- **Phạm vi sửa và cách thử**  Hàm tính tiền và test giỏ hàng trong môi trường thử

## Đầu ra minh họa

Bản cũ trả 1710. Với tổng nguyên không âm T, tính (85 × T + 99) // 100 bằng phép chia nguyên. T = 2010 cho 1709. Giỏ trống cho 0.

## Ca phân biệt

Test lỗi vì không tải được thư viện chưa chứng minh sai công thức. Cần sửa môi trường và chạy lại bước đầu.
