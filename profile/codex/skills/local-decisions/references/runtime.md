# Môi trường Windows

Đã ghim [các gói](../assets/requirements.txt) và [phiên bản model](../assets/model.json). Chạy từ thư mục Codex cá nhân. Chỉ tạo lại môi trường khi thiếu. Lệnh cài gói và `--fetch` cần mạng, các lệnh kiểm tra và suy luận dùng tệp cục bộ.

```powershell
Set-Location "$env:USERPROFILE/.codex"
$d = "skills/local-decisions"
$v = "runtimes/local-decisions/venv"
if (!(Test-Path "$v/Scripts/python.exe")) { uv venv --python 3.12 "$v" }
uv pip install --python "$v/Scripts/python.exe" --only-binary :all: -r "$d/assets/requirements.txt"
python -I -B "$d/scripts/model_files.py" --fetch
python -I -B "$d/scripts/model_files.py"
& "$v/Scripts/python.exe" -I -B "$d/tests/test_decide.py" -v
& "$v/Scripts/python.exe" -I -B "$d/scripts/benchmark.py"
```

Dừng ở lệnh lỗi. Trình tải chỉ bổ sung tệp thiếu. Nếu mã SHA-256 lệch, kiểm tra nguồn và giữ bản lỗi riêng trước khi khôi phục. Laya 0.4 đổi danh sách token đặc biệt thành ánh xạ. Trình tải xác minh cấu hình gốc và cả dạng đã chuẩn hóa trên Windows. Mỗi lần nạp kiểm tra lại sáu tệp trước khi dùng.

Cấu hình bốn luồng CPU, không mở cổng. Gộp nhiều câu ngắn nếu có thể. Model đọc tối đa 1024 token gồm cả phần câu hỏi. Thu ngắn mô tả nếu vượt 48 token mỗi lựa chọn hoặc hết ngân sách phần đầu. Không đưa đoạn bị cắt vào quyết định. So kết quả chạy trên dữ liệu địa phương trước khi dùng ở miền khác.
