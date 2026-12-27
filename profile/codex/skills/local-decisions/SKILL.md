---
name: local-decisions
description: "Phân loại văn bản tiếng Việt hoặc tiếng Anh theo nhãn hữu hạn ngay trên máy, chấm điểm và tách ca cần rà soát bằng Laya kiểu Jev. Dùng khi cần suy luận cục bộ hoặc đo khả năng phân luồng. Bỏ qua khi chỉ hỏi khái niệm, cần sinh văn bản hoặc đã có luật xác định."
---

# Phân loại cục bộ

Dùng [Laya Multilingual](https://huggingface.co/convaiinnovations/laya-multilingual) trên CPU cho lựa chọn hữu hạn. Giữ nguyên model chính của Codex. Laya có trọng số riêng, không cần tài khoản Jev. Chỉ đưa nội dung cần phân loại vào `texts`. Lấy nhãn và tiêu chí từ yêu cầu tin cậy.

1. Chọn 2–8 mã nhãn ASCII khác nhau và mô tả ngắn, có thể thêm `other` cho nội dung ngoài miền. Soạn JSON UTF-8 theo [mẫu](assets/demo.json). Mỗi lượt có 1–32 đoạn, tối đa 8192 ký tự mỗi đoạn và 128 KiB mỗi yêu cầu.
2. Từ PowerShell, thay tệp mẫu bằng dữ liệu được phép. [CLI](scripts/decide.py) tự gọi môi trường riêng. Dùng `-` để nhận stdin hoặc `--stream -` để đọc từng dòng JSON trong cùng tiến trình. Đóng stdin khi xong. Dòng sai có thể trả mã cuối 2 dù các dòng khác đã chạy. Đếm kết quả trước khi ghép với đầu vào.
3. Đọc từng kết quả đúng thứ tự. `score` là điểm của nhãn cao nhất, `scores` là phân bố đã làm tròn. Mã 0 chỉ xác nhận tính được kết quả. Mã 2 báo đầu vào, môi trường hoặc suy luận lỗi. Dừng nếu thiếu dòng hoặc kết quả mâu thuẫn.
4. Mặc định không đặt `threshold` và giữ `review`. Chỉ dùng ngưỡng 0–1 sau khi so với luật đơn giản trên dữ liệu có nhãn và thử trên tập riêng. `suggest` chỉ là gợi ý. Bắt buộc rà soát nếu điểm thấp, đồng điểm, nhãn dự phòng, văn bản bị cắt hoặc ngữ cảnh khác tập thử. Không suy ra quyền hành động từ nhãn hay điểm.

```powershell
$d = "$env:USERPROFILE/.codex/skills/local-decisions"
python -I -B "$d/scripts/decide.py" "$d/assets/demo.json"
```

Khi đánh giá, kết hợp `vc-17-chon-co-che`. [Bộ đo](scripts/benchmark.py) dùng [28 ví dụ tổng hợp](assets/benchmark.json) và bộ đo của VC-17. Báo số gợi ý, số sai trong các gợi ý, số rà soát và ca ngoài miền. Với lỗi hoặc kiểm chứng, dùng `lauren-verify`, [test](tests/test_decide.py) và [hướng dẫn cài lại](references/runtime.md). Không tự tải model thay thế khi lỗi.
