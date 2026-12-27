---
name: lauren-statecheck
description: "Tìm chuỗi thao tác ngắn nhất vi phạm bất biến trong mô hình trạng thái hữu hạn, ví dụ thử lại gây bản trùng, rồi đối chiếu nhật ký chạy. Bỏ qua nếu chỉ cần dịch, mô tả hoặc vẽ sơ đồ có sẵn."
---

# Kiểm chứng chuỗi thao tác

1. Chọn một thuộc tính có thể bác bỏ. Ghi giả định, điểm vào, trạng thái quan sát được và phép thử làm sai thuộc tính. Tách điều hệ đã làm khỏi điều người gọi biết.
2. Dùng [định dạng mô hình](references/model.md) khi đủ mô tả bằng điều kiện bằng nhau và phép gán hằng. Xem [mẫu an toàn](assets/retry.json) và [mẫu gây trùng](assets/blind-retry.json). Chạy [statecheck.py](scripts/statecheck.py) trên cả hai biến thể, đọc mã thoát, complete và từng đường vi phạm.
3. Phát lại trên phạm vi thử được phép. Dùng [mẫu tệp cục bộ](scripts/replay_retry.py) để học cách quan sát. Khi có nhật ký thật, so bằng `--trace`. Giữ sai lệch đầu tiên và xác định lỗi ở mô hình, cách đo hay hành vi thực. Không thử lại thao tác thật khi chưa rõ tác động.
4. Báo miền đã duyệt, đích chưa tới, chuỗi lỗi, phiên bản và bằng chứng chạy riêng. Nếu đạt giới hạn, nhật ký dở hoặc thiếu driver, ghi rõ phần chưa kiểm. Không suy rộng từ mô hình ra toàn chương trình.

Nếu cần xác nhận những nhánh đã quan sát, dùng [trace_coverage.py](scripts/trace_coverage.py) theo [hướng dẫn](references/model.md#đối-chiếu-nhiều-nhật-ký-với-các-bước-chuyển). Một nhật ký tới đích vẫn có thể thiếu nhánh. Khi mã đổi, kiểm lại ánh xạ, thu dữ liệu mới và thử một sai lệch trên bản sao. Chỉ báo độ bao phủ trong mô hình đã khai báo.
