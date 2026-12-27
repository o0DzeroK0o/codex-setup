# QT17 · Chọn cơ chế tái sử dụng · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-17-chon-co-che để chọn cách tái sử dụng quy trình rà soát tài liệu sau khi API thay đổi.
~~~

## Tình huống và đầu vào

- **Thao tác lặp lại**  Kiểm tra tài liệu mỗi khi API thay đổi
- **Ai kích hoạt và lúc nào**  Người phụ trách gọi khi cần, sau này có thể tự động
- **Quyền và mức phán đoán**  Đọc mã và dựng trang thử, phải suy luận về tác động

## Đầu ra minh họa

Chọn skill khi cần đọc thay đổi, dò ví dụ và dựng tài liệu. Dùng script có sẵn để dựng trang. Người duyệt gọi skill trong giai đoạn thử.

## Ca phân biệt

Nếu chỉ cần định dạng tệp sau khi lưu, lệnh định dạng theo sự kiện đủ đáp ứng. Tạo thêm agent sẽ tăng phần cần vận hành.

## Thử bộ đo từ thư mục Skill

```powershell
python -B scripts/route_eval.py assets/phan-luong.json
python -B scripts/route_eval.py assets/phan-luong.json --threshold 0.9
python -B -m unittest discover -s tests -p "test_*.py" -v
```

Mẫu sáu dòng có chủ đích. Thiếu ngưỡng thì giữ cả sáu. Dùng 0,9 để thử biên thì chuyển ba, sai một và giữ ba. Dòng có điểm 0,96 vẫn chuyển sai. Ngưỡng này không dùng làm mặc định. Mỗi dòng tính một lần kể cả bản sao. Mã 0 cho biết đã tính được, mã 2 báo lỗi đầu vào. Nhãn thật phải hợp lệ. Nhãn dự đoán lạ hoặc điểm sai đưa vào nhóm chờ. Điểm bằng ngưỡng được tính trong nhóm chuyển.

## Sửa tên phương thức

Thử đổi một lời gọi đã xác định được đối tượng. Giữ nguyên chuỗi mô tả và phương thức trùng tên của lớp khác. Nếu không phân biệt được đối tượng, tách ca đó ra để đọc thủ công.
