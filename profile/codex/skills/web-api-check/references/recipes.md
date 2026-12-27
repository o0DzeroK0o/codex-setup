# Kịch bản HTTP và Playwright

Tệp là một đối tượng JSON tối đa 128 KiB. Cả hai chế độ nhận `url` HTTP(S) ASCII, mã hóa ký tự đặc biệt, không kèm tài khoản hoặc fragment. `timeout_ms` từ 100 đến 30000, mặc định 8000 cho từng thao tác hoặc thời gian chờ I/O. Đây không phải hạn toàn phiên. CLI không in nội dung trang, giá trị, URL, thân phản hồi hoặc lời console.

## API

Khai báo `status` là số HTTP kỳ vọng 200–599. Mặc định GET. Nếu có `json`, so toàn bộ phản hồi UTF-8 tối đa 1 MiB, phân biệt true với 1 và thứ tự mảng, bỏ qua thứ tự khóa. Thiếu `json` chỉ kiểm mã HTTP. Không theo chuyển hướng. POST, PUT và PATCH cần trường `body` JSON và cờ riêng `--allow-write`. Chỉ dùng trên dữ liệu thử được phép thay đổi. Kiểm trạng thái đã lưu bằng GET độc lập khi cần.

## UI

Chọn `browser` bằng `chrome`, `edge` hoặc `both`. Mỗi kênh mở một phiên headless sạch. Khi dùng cả hai, thao tác sẽ lặp trên cùng máy chủ. Chuẩn bị dữ liệu riêng hoặc bảo đảm chạy lại không tạo tác động trùng. Dùng 1–40 bước trong `steps`, kết thúc bằng `text` hoặc `value`.

| op | Trường cần có | Tác dụng |
|---|---|---|
| fill | label, value | Nhập liệu theo nhãn |
| click | role, name | Bấm theo vai trò và tên truy cập chính xác |
| text | role, value, có thể thêm name | Kiểm phần tử hiện và văn bản hiển thị, chuẩn hóa khoảng trắng |
| value | label, value | Kiểm phần tử hiện và giá trị ô nhập |
| reload | Không thêm trường | Tải lại trong cùng ngữ cảnh |

Trình duyệt gọi CDP qua Playwright để đọc phiên bản, sự kiện Network, Runtime và số nút DOM. Kiểm lỗi tại thời điểm kết thúc bước cuối. Với ứng dụng bất đồng bộ, đợi tín hiệu nghiệp vụ cuối có thể quan sát. Việc chuyển tiếp yêu cầu HTTP qua Playwright làm thay đổi cache và thời gian mạng. Không dùng làm phép đo hiệu năng trang.

Mặc định chỉ nhận localhost, 127.0.0.1 hoặc [::1]. Muốn dùng đích đã được phép khác, truyền riêng `--origin https://host:port` trùng giao thức, tên máy và cổng của URL. Bộ kiểm UI chặn yêu cầu web khác origin, chuyển hướng có Location, service worker, WebSocket và phương thức ngoài GET/HEAD/OPTIONS nếu chưa cho ghi. Kịch bản có thể bấm nút làm đổi dữ liệu ngay cả với GET. Chỉ dùng cho ứng dụng thử tin cậy, không coi đây là sandbox. Không có tùy chọn gắn phiên cá nhân.

## Tự kiểm và khôi phục

Cần Chrome và Edge đã cài. Chạy từ thư mục Codex cá nhân. Hai lệnh uv dành cho phục hồi môi trường riêng khi thiếu. Lệnh kiểm cuối tự mở máy chủ mẫu trên cổng ngẫu nhiên rồi đóng.

```powershell
Set-Location "$env:USERPROFILE/.codex"
$w = "skills/web-api-check"
$v = "runtimes/web-api-check/venv"
if (!(Test-Path "$v/Scripts/python.exe")) { uv venv --python 3.12 "$v" }
uv pip install --python "$v/Scripts/python.exe" --only-binary :all: -r "$w/assets/requirements.txt"
& "$v/Scripts/python.exe" -I -B "$w/tests/test_web.py" -v
```

Các dòng chứa mã 1 hoặc 2 là ca đối chứng có chủ ý trong bộ thử. Đọc kết luận của unittest, số ca và mã thoát toàn bộ. Dừng ở lệnh lỗi. Xem [Playwright CDP](https://playwright.dev/python/docs/api/class-cdpsession) và [Edge DevTools](https://learn.microsoft.com/en-us/microsoft-edge/devtools/protocol/).
