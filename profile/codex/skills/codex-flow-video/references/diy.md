# Đạo diễn một tập DIY dọc 9:16

Dùng cho một ý tưởng hoặc vật liệu cần giới thiệu. Mặc định ghép 10 clip gốc 6 giây. Bản chỉ nhạc khoảng 30 giây, có hai lượt thoại khoảng 36 giây trước cắt. Khi người dùng chốt thời lượng khác, tính ngược nhịp, giữ trọn lời. Câu lệnh chạy từ thư mục skill, mọi đầu ra ở thư mục phim riêng. Dùng đường dẫn tuyệt đối khi làm việc ở nơi khác. Người thực hiện tự điền tệp, không giao người dùng soạn JSON.

## 1. Trước khi tạo ảnh

Xem [mẫu trình duyệt mô hình](../examples/mo-hinh-hoa-giay.html). Vẽ theo món thật của tập. Giấu thành phẩm đến cảnh cuối. Chọn vật liệu thấy rõ, gọi được tên, để người xem hiểu từng lần tay tác động. Vẽ SVG hoặc HTML có hình thành phẩm và hình tách lớp với mũi tên chỉ từng vị trí buộc, dán, xen lớp, treo và phần cần che. Lập bảng vật liệu có số lượng, kích thước thật theo cm, màu, tỉ lệ với bàn tay và với nhau. Kiểm vật lọt qua miệng bình, khoảng hở sau khi thêm đế, tải trọng và điểm tựa nếu có. Đánh dấu số đo ước tính, không tự biến dữ kiện ước tính thành thông số bán hàng.

Đưa ba nhân vật khác nhau, mỗi người có tuổi, tóc, nét riêng, màu áo, ảnh hay phác thảo tương ứng. Hỏi một lượt lựa chọn nhân vật và âm thanh. Nhạc riêng cần bản được phép dùng. Nếu nói, chốt ngôn ngữ, giọng nền, vùng, cao độ, sắc thái, tốc độ, có nhạc nhỏ hay không. Soạn hai câu ngắn nói hết trong khoảng 4 giây mỗi câu để duyệt. Tận dụng lựa chọn người dùng đã cung cấp.

**Dừng để duyệt mô hình, bảng kích thước, nhân vật và âm thanh trước khi tạo ảnh.** Không suy diễn đồng ý từ việc đã cho dùng credit.

## 2. Hồ sơ và bốn ảnh chuẩn

- Sao chép [diy.json](../assets/diy.json) thành kế hoạch riêng. Điền mô tả thực bằng tiếng Anh và giữ nguyên lời thoại đúng ngôn ngữ. Với nhạc thuần, đổi `audio` thành `music` và `dialogue` thành `{}`. Nếu nói, chọn `voice`, nhập hai câu vào khóa `1` và `10`. Mỗi vật liệu có `count`, `cm` từ một tới ba số và `scale` so với bàn tay hoặc món khác. `finished_size` ghi tỉ lệ thành phẩm. Ghi đúng giá, để null khi chưa rõ. Lệnh mẫu dưới đây dùng cho phiên đã được phép dùng credit sẵn có. Bỏ cờ nếu chưa có quyền.
- Chạy `python scripts/diy.py plan phim.json diy-ten-mon --existing-credits`. Trong dự án thật mỗi tập dùng một thư mục mới. Kế hoạch xuất 14 dòng ảnh ở anh.txt theo thứ tự dưới đây, 10 dòng video ở prompts.txt cùng bảng gắn ảnh trong kich-ban.md. Script hoạt động ngoại tuyến. Trạng thái UNKNOWN là chưa biết giá, mã 2 có thể là dự toán chưa đủ hoặc lỗi dữ liệu, kiểm thông báo và queue.json. Xem [cách tính chi phí](flow.md). Nếu sửa kế hoạch, tạo thư mục phiên bản mới rồi giữ lại liên kết dự án và bản đã đạt.
- Khi bắt đầu sản xuất, tạo dự án Flow riêng đúng một lần, ghi đường dẫn, thời điểm và quyết định của người dùng trong kich-ban.md. Không ghi khóa truy cập. [Thao tác trên Flow](thao-tac-flow.md) và [mẫu chi tiết](mau-cau-lenh.md) áp dụng cho cả hai nền tảng. Dán nguyên khối FIXED REAL-WORLD SIZES cuối **mọi** prompt, kể cả prompt sửa và cảnh có lời. Giữ đặc điểm người, phòng và vật liệu khi đổi góc máy.

| Tên ảnh dọc trong anh/ | Điều phải xem trước khi đi tiếp |
|---|---|
| nhan-vat.png | Chính diện, 3/4, nghiêng, sau lưng và ba biểu cảm trên cùng tờ, một người và một bộ áo |
| phong.png | Phòng trống, ánh sáng, bàn và tường đúng hướng, có chỗ đặt hoặc treo thành phẩm |
| thanh-pham.png | Đủ số món, đúng dáng, đúng cách ghép, giấu keo và dây thừa |
| co-chuan.png | Mọi vật xếp cạnh bàn tay mở, góc từ trên xuống, không chồng lấp |

Tạo tờ nhân vật và phòng trước. Gắn phòng khi tạo thành phẩm. Gắn **tờ nhân vật và phòng** khi tạo ảnh cỡ chuẩn. Làm theo [kiểm tra nhân vật](lien-tuc.md) để kiểm và ghi từng ảnh trước khi dùng tiếp. Sai chi tiết nào chỉ sửa chi tiết ấy bằng “Change only …, keep everything else exactly the same” kèm khối kích thước. Đối chiếu lại sau sửa. Ảnh tạo bằng AI vẫn có thể sai tỉ lệ.

### Khi có thoại

Dùng tờ được duyệt để tạo Character và đặt tên. Chọn giọng, nhập Sample dialogue, Customize performance, bấm Preview để người dùng nghe. **Chờ duyệt giọng trước khi lưu và gắn.** Ghi phiên bản vào kịch bản. Nếu người dùng chọn chỉ nhạc, bỏ toàn bộ phần Character và không tạo giọng.

## 3. Bảng mười khung đầu

Gắn đúng ảnh theo bảng trong kich-ban.md mỗi lần. Mọi khung có người kể cả cận tay dùng tờ nhân vật, ảnh cỡ chuẩn và phòng. Cận tay thêm ảnh thành phẩm và khung tay đã đạt gần nhất nếu có. Nếu giới hạn ô thì tạo tham chiếu tổng hợp và kiểm thủ công. Không lấy thành phẩm làm trạng thái đầu cho cảnh đang lắp. Vẽ khoảnh khắc làm dở, mắt hướng vào tay, miệng thư giãn, không cười. Đổi góc vẫn giữ trục sáng và thứ tự lắp.

| Cảnh | Góc | Ví dụ thao tác làm vòng trang trí |
|---|---|---|
| 1 | Trung | Kéo vật liệu vào khung, gỡ dây, đặt lên bàn |
| 2 | Từ trên | Trải vật liệu, tách từng món, đẩy vào đúng vị trí |
| 3 | Cận | Áp dây vào khung, cuốn mối đầu, giữ chặt |
| 4 | Từ trên | Xoay vòng, quấn tiếp, giấu đoạn thừa |
| 5 | Cận | Cắt đầu thừa, giấu mối, vuốt lá |
| 6 | Từ trên | Luồn đèn, kéo dây, cài từng đoạn |
| 7 | Cận | Chấm keo, ấn quả thông, giữ mối tiếp theo |
| 8 | Cận | Đặt chùm quả, xoắn cuống, chỉnh hướng |
| 9 | Cận | Thắt nơ, kéo hai tai, vuốt đuôi |
| 10 | Rộng | Treo, chỉnh thẳng, lùi một bước ngắm thành phẩm |

Lưu ảnh đã kiểm thành anh/khung1.png đến anh/khung10.png. Nếu nguồn là JPEG, chuyển định dạng thật và giữ bản gốc. Chạy `python scripts/diy.py board diy-ten-mon diy-ten-mon/bang.jpg`. Hàng trên là 1–5, dưới là 6–10. Kiểm đủ năm ngón mỗi tay khi thấy trọn, mặt, áo, phòng, số món, cỡ so với tay, màu, điểm chạm, biểu cảm. Thay khung sai rồi xuất bảng với tên mới.

**Gửi bảng 10 khung, số clip và dự toán đang thấy. Chờ duyệt bảng trước khi tạo clip.** Duyệt hình độc lập với trần chi phí. Ghi lại xác nhận, không tự đánh dấu hộ người dùng.

## 4. Quay và theo dõi

Một cảnh một clip, x1. Ba đến bốn động tác nhanh liên tiếp, không cười hoặc khoe đồ sau mỗi bước. Cảnh 10 có thể mỉm cười nhẹ nhìn món đồ một lần. Tối thiểu bảy cảnh nhìn xuống hoặc cận tay. Tăng phần được quấn, phủ, dán đúng tại vị trí chạm. Cấm tự sinh vật liệu, nhạc riêng, chữ và phụ đề trên clip. Thu tiếng giấy, dây hay gỗ chạm thật.

Dùng Frames và ảnh đầu vào Start cho mọi cảnh không lời. Chỉ khi đã chọn thoại, dùng Ingredients với Character và khung đầu cho 1 và 10. Tạo thử 1, cho người dùng nghe, xác nhận đúng câu và giọng trước 2–10. Giữ tốc độ thật cho lời. Mỗi cảnh lỗi tay, đổi mặt, cười sai lúc hay mọc vật chỉ tạo lại một lần với 2–3 thao tác sau khi xác nhận lần cũ đã kết thúc. Ghi rõ lỗi, một thay đổi, prompt và chi phí thực có bằng chứng vào log.csv. Nếu vẫn sai, giữ bản tốt nhất và báo lỗi. Lưu nguồn vào clips/canh1.mp4 đến clips/canh10.mp4. Đối chiếu từng tệp theo tên job và nội dung.

## 5. Cắt và trộn tại máy

Dùng Python 3.10+, FFmpeg và FFprobe. Xem dải hình trước khi cắt. Chọn một trong các lệnh phù hợp.

```text
python scripts/ghep.py diy-ten-mon --noi 1 --noi 10
python scripts/ghep.py diy-ten-mon --nhac nhac.wav --cat 6=0.2-4.0 --speed-canh 5=1.3 --out ban-2.mp4
python scripts/nhac_noel.py diy-ten-mon/jingle-bells.wav
python scripts/ghep.py diy-ten-mon --nhac diy-ten-mon/jingle-bells.wav --out noel.mp4
```

Chỉ dùng nhạc Noel tự tổng hợp nếu hợp tập và người dùng chọn nhạc. Tệp giọng theo diy.json tự giữ cảnh 1, 10 ở 1×. Có thể thêm --nhac để hạ nền trong cảnh thoại. Tốc độ mặc định 2× cho tay, chỉnh theo tệp thật bằng --speed và --speed-canh, từ 0,5 đến 2. --cat tính bằng giây trên nguồn, cắt khoảng im và giữ nguyên lời. Nếu muốn ghép lại, đổi tên --out. Giữ lệnh, nhạc và timeline cạnh bản xuất. Mục tiêu âm lượng −14 LUFS, đo lại sau mã hóa.

## 6. Duyệt phim và bàn giao

```text
ffmpeg -n -i diy-ten-mon/final.mp4 -vf "fps=1/2:start_time=0,scale=216:384,tile=5x4" -frames:v 1 diy-ten-mon/kiem.jpg
ffmpeg -i diy-ten-mon/final.mp4 -af ebur128=peak=true -f null -
ffmpeg -n -i diy-ten-mon/final.mp4 -vf scale=480:-2 -c:v libx264 -crf 24 -c:a aac diy-ten-mon/xem-nhanh.mp4
```

Tăng số hàng cho phim trên 40 giây. Xem thêm hai phía từng điểm cắt, cả khung cuối. So hình học từng món, đặc biệt tâm hoa phẳng hay nổi, mép và số cánh. Nghe toàn bộ lời, nhạc và tiếng nền. Gửi bản nhỏ khi cần. **Trình bản ghép để duyệt** cùng MP4, kịch bản, bảng ảnh, prompt thật, clip gốc, lời và phụ đề nếu có, độ dài đo được, chi phí thực đã biết, cảnh tạo lại, lỗi và phần chưa kiểm.

Khi làm affiliate, liệt kê vật liệu xuất hiện để người dùng gắn liên kết, chỉ nêu giá hay lợi ích có nguồn. Nhắc ghi nhãn nội dung AI và quan hệ tiếp thị khi đăng. Không tự xuất bản.

Nguồn quy trình và [ví dụ cây thông móc áo](../examples/cay-thong-moc-ao.md) do người dùng cung cấp, Non-tech làm AI (@nontechlamai).
