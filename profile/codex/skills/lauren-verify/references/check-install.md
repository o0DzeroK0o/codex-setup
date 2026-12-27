# Kiểm bản cài cá nhân

Từ ~/.codex chạy `python -B skills/lauren-verify/scripts/check_install.py --tests`. Các phép kiểm tĩnh chạy trước. Hai nhóm test chạy trong tiến trình riêng với giới hạn 120 giây mỗi nhóm. Test có thể tạo dữ liệu tạm. Khi kiểm tra lỗi, dùng từng lệnh sau và đối chiếu với JSON của lần chạy tổng.

```powershell
python -B skills/lauren-verify/scripts/check_guides.py --all
python -B skills/lauren-verify/scripts/check_routes.py --full
python -B -m unittest discover -s skills/lauren-verify/scripts -p "test_*.py" -v
python -B -m unittest discover -s skills/lauren-verify/tests -p "test_*.py" -v
```

Mốc lưu riêng các ID thành công đã kiểm trước khi sửa. Chỉ cập nhật sau khi duyệt việc thêm, đổi tên hoặc bỏ test. So cả ID mất, ID mới và số ca với bản đã duyệt. Không tự sinh lại mốc khi có lỗi. Không suy ra việc Codex đã nạp Skill từ kết quả tĩnh. Kiểm riêng mẫu, thư mục ẩn, plugin và Skill ngoài ~/.codex/skills. Lệnh tổng không thay thế việc kiểm từng tệp ngay sau khi ghi.
