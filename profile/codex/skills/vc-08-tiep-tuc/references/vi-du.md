# QT08 · Khôi phục phiên làm việc · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-08-tiep-tuc để tiếp tục công việc bị ngắt bằng cách mở lại đầu ra, đối chiếu phần chưa rõ và xử lý bước còn thiếu.
~~~

## Tình huống và đầu vào

- **Mục tiêu, phạm vi và quyết định phải giữ**  Hoàn thiện tài liệu, giữ cẩm nang đã duyệt
- **Bằng chứng đã có và việc đang dở**  Đã có PDF, chưa biết mẫu thực hành đã được tạo chưa
- **Mã thao tác, quyền tra cứu và giới hạn**  Đọc thư mục đầu ra, không xuất bản ra ngoài

## Đầu ra minh họa

Mở lại PDF, xác nhận đủ trang và đối chiếu danh sách tệp. Nếu mẫu 02 còn thiếu, tạo đúng mẫu rồi kiểm tra liên kết giữa hai tài liệu.

## Ca phân biệt

Nếu dịch vụ tạo đề xuất mất kết nối, tra mã yêu cầu trước. Không coi lỗi kết nối là bằng chứng thao tác đã thất bại.

## Đọc kết quả khi tiếp tục

Ví dụ minh họa cấu trúc. Thay các nhãn trong ngoặc bằng dấu đã chốt trên dữ liệu thực.

```json
{
  "version": 1,
  "anchor": {"path": "project.txt", "sha256": "<dấu tệp mốc>"},
  "files": {
    "driver.py": {"before": "<dấu cũ>", "after": "<dấu mới>"},
    "examples/demo.txt": {"before": null, "after": "<dấu ví dụ>"}
  }
}
```

Nếu driver.py đã khớp bản mới và ví dụ chưa tồn tại, mã 3 ghi driver.py trong matched và ví dụ trong pending. Nếu ví dụ có byte khác, mã 1 ghi nó trong conflicts. Nếu driver.py vốn có nhưng nay biến mất, cũng coi là xung đột. Khi examples là tệp thường thay vì thư mục, mã 2 báo non_directory. Không thay tệp đó để tạo thư mục. Nếu công việc là kiểm lệnh gửi ngoài dịch vụ, quay về bước tra mã tác vụ.

## Khôi phục nhiều đợt

Đợt 1 đổi a từ cũ sang giữa và tạo b. Đợt 2 đổi a từ giữa sang cuối và tạo c.

| Dữ liệu đọc được | Kết luận |
|---|---|
| a ở giữa, chưa có b và c | Đợt 1 chỉ thiếu b. a còn nằm trong pending vì chưa đạt đích cuối. |
| a ở giữa, có b, chưa có c | Đợt 1 đủ, đối chiếu đợt 2 tiếp theo. |
| a cũ, có b và c | Lệch thứ tự. Đã thấy c của đợt 2 khi a chưa qua đợt 1. |
| a khác cả ba phiên bản | Xung đột nội dung. Không có bước tiếp theo tự động. |
| a ở cuối, có b và c đúng dấu | Các đích đã khớp. Kiểm riêng kết quả chạy. |

Nếu a quay về đúng nội dung ban đầu, hai lần đọc cùng byte không phân biệt được hai mốc. Dùng bằng chứng độc lập như mã giao dịch. Không đặt lại dấu đầu để vượt qua kiểm tra.

## Biên bản thiếu dấu nối

Biên bản đầu ghi a ở bản 1 và b ở bản 2. Đợt sau chỉ đổi a từ bản 1 sang bản 3. Nếu a đang ở bản 3 và b đã mất, snapshot.py với --then trả 1 và liệt kê b trong missing. Nếu đợt sau lại ghi a đi từ bản 2 sang bản 3, công cụ trả 2 với lỗi discontinuous dù a đã khớp đích. Giữ tệp và tra lại biên bản.

## Ca thử bổ sung

Trong bản sao một gói, cố ý bỏ một tệp ví dụ và thêm một ghi chú vào mẫu riêng. Đối chiếu SHA-256, bổ sung đúng tệp thiếu từ bản đã xác minh và giữ mẫu đã chỉnh. Lặp lại phải ghi thêm 0 tệp. Báo còn một sai khác chủ đích.
