# QT08 · Khôi phục phiên làm việc · Hướng dẫn áp dụng

## Bàn giao có cấu trúc khi đổi phiên

Lịch sử gọi công cụ và kết quả cũ chiếm chỗ trong ngữ cảnh. Nén hội thoại thuận tiện khi tiếp tục cùng việc nhưng có thể bỏ mất chi tiết. Với việc mới hoặc nhánh thử nghiệm đã đi sai, một phiên mới cùng bản bàn giao ngắn dễ kiểm soát hơn.

## Quyết định trong trường hợp dễ nhầm

Ghi riêng trạng thái yêu cầu và trạng thái kết quả. Thông báo hết thời gian có thể đi cùng một bản ghi đã tạo. Khi kiểm tra, dùng đúng mã tác vụ, dự án và đích ghi.

## Cách đối chiếu

Lưu mục tiêu, quyết định và lý do, tệp liên quan, kiểm tra đã chạy, hướng đã loại và bước kế tiếp. Nếu quy trình dài, tách trạng thái từng phiên khỏi quy ước lâu dài.

## Bổ sung sau thực hành · 15/12/2026

Ghi một bản bàn giao ngắn có thể rà soát, dẫn đúng tệp và đoạn dòng cần đọc lại. Nếu tệp đã thay đổi, tìm lại theo tên hàm hoặc đoạn văn và đối chiếu nội dung hiện tại trước khi tiếp tục. Ghi mã băm khi có gói gốc để kiểm tra. Cách dùng mã băm là biện pháp thực hành của dự án.

[V21 · AI Engineer · 03:53](https://www.youtube.com/watch?v=rmvDxxNubIg&t=233s) · [V21 · AI Engineer · 04:32](https://www.youtube.com/watch?v=rmvDxxNubIg&t=272s)

## Đối chiếu các tệp sau gián đoạn

Dùng [resume_check.py](../scripts/resume_check.py) khi đã có kế hoạch tệp đáng tin, một dấu SHA-256 của kế hoạch lưu riêng và quyền đọc thư mục đích. Chọn đúng thư mục theo tác vụ. Kiểm tra tệp mốc chỉ giúp nhận ra một số trường hợp nhầm thư mục. Nếu thiếu kế hoạch, đối chiếu từng tệp với bản gốc, báo phần chưa rõ. Không dùng trạng thái quan sát sau sự cố để tự đặt lại kỳ vọng.

Kế hoạch là JSON UTF-8 phiên bản 1. `anchor` chỉ tới một tệp ổn định có sẵn ngoài danh sách thay đổi. `files` ánh xạ từng đường dẫn tương đối sang hai dấu trước và sau. Dùng SHA-256 chữ thường của byte thực. `before` bằng null nếu dự kiến tạo mới. `after` phải có giá trị và khác before. Công cụ không lập kế hoạch xóa. Xem [ví dụ](vi-du.md#đọc-kết-quả-khi-tiếp-tục).

Từ thư mục .codex, trong đó $keHoach, $duAn và $dauTinCay được đặt riêng theo lần kiểm.

```powershell
python -I -B skills/vc-08-tiep-tuc/scripts/resume_check.py $keHoach --root $duAn --pin $dauTinCay
```

| Mã | Ý nghĩa và việc cần làm |
|---|---|
| 0 | Mọi tệp khớp đích. Bỏ qua việc ghi lại và kiểm hành vi còn thiếu. |
| 3 | Có tệp vẫn khớp bản cũ hoặc tệp dự định tạo chưa có. Kiểm quyền và tình trạng ngay trước thao tác. |
| 1 | Dấu kế hoạch hoặc tệp mốc lệch, hay có tệp khác cả hai phiên bản. Giữ nguyên nội dung và điều tra. |
| 2 | Dữ liệu không hợp lệ, tệp không đọc được hoặc vượt giới hạn. Kiểm đầu vào. |

Đường dẫn dùng dấu /, không dùng liên kết, tên thiết bị, thành phần . hoặc .. hay tên trùng không phân biệt hoa thường. Tối đa 128 đường dẫn, 220 ký tự mỗi đường dẫn, 256 KiB kế hoạch, 8 MiB mỗi tệp và 64 MiB tổng gồm tệp mốc. Chỉ đọc dữ liệu tin cậy trên đĩa cục bộ ổn định. Không khóa toàn bộ cây thư mục, không chống thay tệp đồng thời, không xác minh phiên bản máy chủ, quyền hay tình trạng một giao dịch. `executed=false` vì đây chỉ là đối chiếu. Không suy ra lệnh được phép chạy lại.

Nguồn phương pháp là [pstack về thao tác có thể lặp](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/principle-make-operations-idempotent/SKILL.md). Định dạng, kiểm đường dẫn và [kiểm thử trên bản sao](../tests/test_resume.py) là triển khai cục bộ.

## Nhiều đợt sửa cùng tệp

Nếu một tệp qua nhiều phiên bản, giữ nguyên kế hoạch và dấu SHA-256 độc lập của từng đợt. Không ghép từ điển bằng cách cho bản sau ghi đè bản trước. Lúc đó dấu đầu của tệp có thể biến thành dấu giữa. Từ .codex dùng [chain_check.py](../scripts/chain_check.py) theo thứ tự đã chốt.

```powershell
python -I -B skills/vc-08-tiep-tuc/scripts/chain_check.py --root $duAn --step $keHoach1 $dau1 --step $keHoach2 $dau2
```

Áp dụng cho 2–16 kế hoạch phiên bản 1 cùng tệp mốc, tối đa 128 tệp thay đổi khác nhau trên toàn chuỗi. Giữ giới hạn đọc và giả định đĩa ổn định của phép kiểm một đợt. Các đợt tuần tự. Tệp trong một đợt có thể ghi theo thứ tự bất kỳ. Không cho phép đổi tên, xóa, hoặc một tệp trở về đúng byte cũ vì sẽ không biết đã đi qua mốc nào. Đầu ra chỉ phản ánh nội dung phù hợp với một lần dừng có thể xảy ra.

- Mã 0 khi mọi tệp khớp đích cuối. Mã 3 cho biết đợt đầu còn dở theo next_step, đánh số từ 1. Xem remaining_here để nhận diện tệp còn thiếu ở riêng đợt này. pending tính cả tệp chưa đến đích cuối. Kiểm quyền, tác động và bằng chứng chạy riêng trước khi tiếp tục.
- Mã 1 khi dấu kế hoạch hoặc tệp mốc sai, nội dung lạ hay thứ tự mâu thuẫn. Khi latest_seen lớn hơn earliest_pending, đã thấy dấu của đợt sau dù còn thiếu một phần đợt trước. Giữ nguyên mọi tệp và điều tra. Mã 2 khi không thể đọc, gói thiếu thành phần, vượt giới hạn hoặc các kế hoạch không nối được.
- Việc hai kế hoạch không có tệp chung không chứng minh thứ tự. Công cụ tin thứ tự và phạm vi đã cung cấp. Không chứng minh lịch sử ghi, tác dụng bên ngoài hay quyền thử lại. Không khóa hoặc tự sửa tệp.

[Ví dụ phân biệt](vi-du.md#khôi-phục-nhiều-đợt) và [test](../tests/test_chain.py) áp dụng [chia đợt kiểm được](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/principle-sequence-verifiable-units/SKILL.md) và [tiếp tục phiên](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/poteto-mode/playbooks/session-pickup.md) của pstack. Quy tắc đối chiếu dấu là thiết kế cục bộ.

## Đối chiếu đích cuối từ biên bản cũ

Dùng [snapshot.py](../scripts/snapshot.py) khi chỉ cần biết tệp nào còn khác đích cuối. Với kế hoạch phiên bản 1 có tệp mốc và cần biết đợt nào đang dở, dùng chain_check.py ở trên.

```powershell
python -I -B skills/vc-08-tiep-tuc/scripts/snapshot.py . $bienBan1 $dau1 --then $bienBan2 $dau2
```

Biên bản đầu chứa một bảng sha256 hoặc targets có after. Mỗi đợt tiếp theo phải có targets với before và after. Nếu tên tệp đã xuất hiện, before phải khớp after gần nhất, kể cả khi cách một đợt. Với tệp mới xuất hiện trong chuỗi, không thể xác minh trạng thái trước lần đầu đó. Giữ thứ tự và từng dấu SHA-256 từ nguồn độc lập.

Tối đa 16 biên bản khác nhau, mỗi bản 256 KiB, tổng cộng 1.024 đường dẫn riêng. Giới hạn đọc tệp và giả định đĩa ổn định như phép kiểm một đợt. Khi dùng --then, manifest_sha256s liệt kê các dấu theo thứ tự. Đọc changed và missing. tests_run luôn bằng 0. Kết quả khớp không chứng minh lịch sử ghi, thứ tự các đợt rời nhau, phiên bản máy chủ hay quyền thử lại.

[Ca đối chứng](../tests/test_series.py) áp dụng cách [khôi phục phiên của pstack](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/session-pickup.md) và [nhận xét của Lauren Tan về kiểm tra bằng mã](https://www.youtube.com/watch?v=oUxt3qG3QvE&t=1565s). Định dạng biên bản và tham số là thiết kế cục bộ.

## Nguồn phương pháp

[V03 · Thanh Trần - 5 Phút AI · 1:15:22](https://www.youtube.com/watch?v=g-ZtK5u-iiw&t=4522s) · [V06 · Missing Semester · 47:14](https://www.youtube.com/watch?v=sTdz6PZoAnw&t=2834s) · [V10 · Google for Developers · 30:44](https://www.youtube.com/watch?v=zEMXCoqJodE&t=1844s) · [V21 · AI Engineer · 04:25](https://www.youtube.com/watch?v=rmvDxxNubIg&t=265s) · [V13 · AI Engineer · 10:29](https://www.youtube.com/watch?v=-QFHIoCo-Ko&t=629s) · [V28 · AI Engineer · 44:01](https://www.youtube.com/watch?v=hUCn9ZnXujQ&t=2641s)

Các mốc dẫn tới phần trao đổi liên quan trong video gốc. Hướng dẫn là bản tổng hợp. Kiểm tra cú pháp, quyền và tính năng theo môi trường thực tế trước khi dùng.
