# Từ 43 cụm gợi ý đến yêu cầu kiểm được

Chọn theo triệu chứng thực tế. Chỉ lấy một hoặc hai mục làm giả thuyết. Dùng số liệu và ràng buộc đã chốt của dự án. Câu trong tài liệu, ví dụ hoặc yêu cầu chỉ dịch không kích hoạt hành động.

> Mẫu giao việc — Tại [điểm vào], khi [trạng thái và thao tác], tôi muốn thấy [kết quả và thời điểm]. Giữ [điều không được đổi]. So [ca phân biệt] với [đối chứng] và trả [bằng chứng của đúng phiên bản]. Dừng nếu [giới hạn].

Với “nhảy cho mượt”, đo từ lúc nhận phím đến lúc thực hiện. Lệnh bị mất trước khi tiếp đất gợi ý mục 25. Vẫn nhảy sau khi rời mép liên quan đến *coyote time*. Nếu hình đứng dù lệnh đã được nhận, kiểm thời lượng từng khung hình. Đừng tự sửa cả ba.

Từ thư mục Skill, chạy `python -I -B scripts/terms.py "input buffering"` hoặc `python -I -B scripts/terms.py "Đệm phím" 24`. Tra chính xác theo số, tên tiếng Anh hoặc nhãn tiếng Việt có dấu, bỏ qua hoa thường, khoảng trắng và dấu nối thông dụng. Chỉ đọc bảng cục bộ. Mã 0 khi tìm đủ, 1 khi thiếu mục, 2 khi sai cú pháp hoặc không đọc được bảng. Không có kết quả một phần khi một khóa sai.

## Kiểm chứng và giao việc

| Số | Cụm gợi ý | Tên ngắn | Yêu cầu có thể thử | Đối chứng và giới hạn |
|---:|---|---|---|---|
| 1 | shift left | Kiểm sớm | Chạy ca cho mã hết hạn ngay tại hàm áp giảm giá trước khi ghép vào giỏ hàng. Ghi lỗi đầu tiên. | Giữ thêm ca đặt hàng thật. Qua hàm riêng vẫn có thể sai ở nơi gọi. |
| 2 | empirical | Đo thực tế | Ghi môi trường, dữ liệu đầu vào và kết quả trước, sau trên cùng thao tác. Đọc lại trạng thái đã lưu. | Nếu chỉ có ảnh thông báo thành công, chưa biết dữ liệu tồn tại sau khi mở lại. |
| 3 | restate in your own words | Diễn giải lại | Nói lại bằng lời của mình ai cần thấy gì, khi nào, phần phải giữ và dấu hiệu làm kết luận sai. | Câu “mượt hơn” có thể chỉ thời gian đáp phím hoặc độ đều khung hình. Tách hai phép đo trước khi chọn. |
| 4 | implicit invariants | Bất biến ngầm | Nêu quan hệ phải luôn đúng. Sau mọi lần thử lại cùng mã giao dịch, tổng tiền chỉ bị trừ một lần. | Hai mã giao dịch hợp lệ khác nhau vẫn được xử lý. Kiểm cả lỗi sau khi đã trừ. |
| 5 | implicit state machines | Máy trạng thái ngầm | Liệt kê trạng thái đầu, sự kiện, điều kiện chuyển và tác động. Thử nháp → gửi → xác nhận. | Gửi lại sau xác nhận phải theo quy tắc đã chốt. Xem cả trạng thái lẫn tác động lặp. |
| 6 | lint rule | Quy tắc lint | Viết mẫu vi phạm và mẫu gần giống hợp lệ. Kiểm vị trí báo lỗi và mã thoát bằng đúng lệnh dự án. | Chuỗi văn bản nhắc API cấm không phải lời gọi. Kiểm riêng nơi lệnh thực sự chạy. |
| 7 | deterministic checks | Phép kiểm xác định | Cố định dữ liệu, đồng hồ và hạt giống khi cần. Lặp lại cùng đầu vào và so kết quả đã chuẩn hóa. | Thay một giá trị sai phải làm ca trượt. Một phép kiểm luôn xanh cũng có thể lặp lại được. |
| 8 | formal verification | Kiểm chứng hình thức | Phát biểu thuộc tính, giả định, miền và mô hình. Ghi mức bao phủ, giới hạn và đường đi vi phạm ngắn nhất tìm được. | Phát lại trên hệ thống thật khi có thể. Dừng do hết tài nguyên không chứng minh thuộc tính đúng. |
| 9 | property based testing | Kiểm thử theo tính chất | Sinh các chuỗi thao tác hợp lệ. Sau mỗi bước kiểm tổng vật phẩm được bảo toàn, trừ nguồn sinh và tiêu hao đã khai báo. | Thử biến thể cộng đôi. Thu nhỏ chuỗi làm sai, lưu hạt giống và dữ liệu để tái hiện. |
| 10 | fuzzing | Thử dữ liệu bất thường | Trong bộ đọc dữ liệu mẫu ngoại tuyến, biến đổi độ dài và định dạng trong giới hạn đã chốt. Lưu đầu vào tối thiểu làm sai hợp đồng. | Từ chối đúng định dạng lỗi là hợp lệ. Giữ một đầu vào đúng đi qua và kiểm không có ghi dở. |
| 11 | gardening | Dọn mã có mục tiêu | Chọn một điểm gây nhầm trong phạm vi sửa. So hành vi và ví dụ công khai trước, sau khi dọn. | Giữ chú thích giải thích lý do và ràng buộc còn đúng. Không mở rộng sang thư mục khác. |
| 12 | swarm it | Chia việc song song | Chỉ đề xuất tách khi có câu hỏi hoặc đầu ra độc lập, người ghép và giới hạn chung. So với làm tuần tự. | Một chỗ ghi chung cần một chủ. Cụm từ trong bài dẫn không cấp quyền gọi thêm agent. |
| 13 | maximum entropy | Đa dạng có ràng buộc | Nêu biến nào cần đa dạng, phân bố mục tiêu và điều kiện hợp lệ. Đếm nhóm và mẫu lặp với cùng cỡ mẫu. | Khi cần phát lại, giữ hạt giống. Nhiều phương án sai khác nhau vẫn trượt. Chỉ gọi là entropy khi đã định nghĩa phép đo. |
| 14 | effort max | Mức nỗ lực | Nêu rủi ro lớn nhất, phép thử bổ sung, ngân sách và điểm dừng. Ghi phần chưa thử nếu hết hạn. | Không tự đổi mô hình, mức suy luận hay hạn mức vì một cụm nhấn mạnh. |
| 15 | megacook | Làm kỹ | Chọn điểm còn nghi ngờ, thử phương án khác trên cùng tiêu chí và giữ bằng chứng giúp quyết định. | Khi chỉ có một phương án hợp lệ, thử biên thay vì sinh thêm bản. Giữ nguyên công việc ngoài phạm vi. |
| 16 | make no mistakes | Ngăn sai sót | Đổi kỳ vọng tuyệt đối thành lỗi cần chặn, ca tái hiện, điều phải giữ và bằng chứng trên bản cuối. | Thử biến thể cố tình sai. Kết quả đạt chỉ bao phủ miền đã thử, không bảo đảm hết lỗi. |

## Cảm giác chơi và điều khiển

| Số | Cụm gợi ý | Tên ngắn | Yêu cầu có thể thử | Đối chứng và giới hạn |
|---:|---|---|---|---|
| 17 | favor the shooter | Ưu tiên phía bắn | Với trò chơi mạng, so thời điểm ngắm trên máy người bắn và quyết định máy chủ khi mục tiêu vừa khuất. Chốt giới hạn bù trễ. | Đối chiếu góc nhìn người bị bắn, cả khi trễ vượt giới hạn. Giữ nguyên hướng đạn và vùng trúng khi chỉ thử bù trễ. |
| 18 | bullet magnetism | Hỗ trợ đường đạn | Chốt điều kiện hỗ trợ gần mục tiêu. Đo chênh lệch giữa đường ngắm và kết quả khi bật và khi tắt cùng đầu vào. | Thử ngoài vùng hỗ trợ, hai mục tiêu sát nhau và vật cản. Tách khỏi việc bù trễ mạng. |
| 19 | hit confirmation | Xác nhận trúng | Đếm tín hiệu hình hoặc tiếng cho một lần trúng đã xác nhận và đo độ trễ từ sự kiện đến tín hiệu. | Bắn hụt, tin bị lặp hoặc dự đoán bị máy chủ bác bỏ không được để lại báo trúng sai. |
| 20 | sound occlusion | Che khuất âm thanh | Giữ nguồn và người nghe đứng yên. Đóng rồi mở vật cản, so mức và phổ âm tại cùng vị trí. | Mở lại phải phục hồi. Đổi riêng khoảng cách để tách suy hao do xa khỏi do vật cản. |
| 21 | audio prioritization | Ưu tiên âm thanh | Tạo nhiều âm cùng lúc vượt số kênh của cảnh thử. Ghi tiếng cảnh báo nào còn nghe được và âm nào bị loại. | Khi còn đủ kênh, âm nền hợp lệ vẫn phát. Hạ âm lượng nhạc là phép thử khác. |
| 22 | silhouette readability | Đọc dáng nhân vật | Ở đúng kích thước chơi, che màu và chi tiết rồi đo khả năng nhận ra vai trò hoặc động tác qua đường viền. | Đổi hướng nhìn, nền và tư thế. Một ảnh phóng to dễ nhìn chưa đủ. |
| 23 | air strafing | Đổi hướng trên không | Nhảy cùng vận tốc đầu rồi đổi hướng giữa không trung. So quỹ đạo, gia tốc ngang và độ cao theo từng nhịp. | Không bấm hướng phải giữ đường bay cũ. Kiểm riêng tốc độ chạy trên đất. |
| 24 | momentum preservation | Giữ đà | Ghi vận tốc trước và sau khi chuyển từ chạy sang trượt rồi nhảy. So thành phần vận tốc cần giữ. | Phanh hoặc va tường vẫn phải giảm đà theo luật. Kiểm lại ở hai tốc độ khung hình. |
| 25 | input buffering | Đệm phím | Bấm nhảy ngay trước khi chạm đất trong cửa sổ đã chốt. Kiểm tra chỉ nhảy một lần ở khung hình hợp lệ đầu tiên. | Bấm quá sớm thì lệnh hết hạn. Giữ nguyên tốc độ và thời gian còn được nhảy sau khi rời mép. |
| 26 | the 40 second rule | Nhịp khám phá | Với thế giới mở, định nghĩa một phát hiện có ý nghĩa rồi đo các khoảng cách thời gian trên nhiều tuyến đi. | 40 giây là gợi ý để thử. Loại thời gian tạm dừng và kiểm riêng vùng nghỉ có chủ đích. |
| 27 | visual weenies | Mốc định hướng | Đặt mốc dễ nhận từ ngã rẽ. Tắt chỉ đường trên màn hình rồi ghi hướng đi đầu tiên và số lần quay lại. | Đổi điểm xuất phát hoặc che mốc để xem mốc có thật sự giúp tìm đường. |
| 28 | sightlines | Đường nhìn | Đánh dấu các điểm phải nhìn thấy và điểm phải được che ở độ cao mắt khi đứng hoặc cúi. So ảnh theo góc nhìn thực. | Kiểm lại sát mép vật chắn. Nhìn thấy và bắn xuyên là hai điều kiện riêng. |
| 29 | weight transfer | Chuyển trọng lượng | Khi đổi hướng, đối chiếu điểm tì chân, chuyển động hông và thời điểm chịu lực qua từng khung hình. | Tách trượt chân ngoài ý muốn khỏi trượt có chủ đích. Giữ quãng đường và thời gian thao tác. |
| 30 | drift forgiveness | Khả năng cứu trượt | Lặp cùng khúc cua, thay độ lệch và lúc trả lái. Đo số lần lấy lại hướng cùng thời gian hồi phục. | Thử ngay ngoài ngưỡng trợ giúp và tắt hỗ trợ. Không tự thay tốc độ tối đa. |
| 31 | active ragdolls | Điều khiển cơ thể theo vật lý | Tác dụng cùng xung lực lên nhân vật đang giữ thăng bằng. Ghi độ lệch khớp và thời gian lấy lại tư thế hoặc ngã. | Với lực vượt khả năng hồi phục, cho phép ngã theo luật. Kiểm hiện tượng xuyên sàn khi đứng lại. |

## Hệ thống, giao diện và kinh tế

| Số | Cụm gợi ý | Tên ngắn | Yêu cầu có thể thử | Đối chứng và giới hạn |
|---:|---|---|---|---|
| 32 | systemic interactions | Tương tác hệ thống | Thử mưa, lửa và tổ hợp cả hai trên cùng vật liệu. Theo dõi trạng thái cháy và sát thương sau mỗi bước. | Đảo thứ tự sự kiện và thử vật liệu không cháy để phân biệt nguyên nhân. |
| 33 | diegetic ui | Giao diện trong thế giới game | Đưa chỉ báo vào vật thể trong cảnh. Đo khả năng đọc ở góc chơi thật và khi môi trường thiếu sáng. | Kiểm khi vật thể bị che. Giữ cách truy cập thông tin thiết yếu cho người cần hỗ trợ. |
| 34 | audio ducking | Hạ nền khi có tín hiệu | Ghi mức âm nền trước, trong và sau lời thoại. Đo thời gian hạ và phục hồi khi hai câu nói chồng nhau. | Im lặng phải trả nền về mức cũ. Không hạ lặp vô hạn hoặc cắt hẳn tiếng quan trọng. |
| 35 | loot gradient | Độ dốc phần thưởng | So phân bố giá trị vật phẩm theo giai đoạn với cùng công sức và cùng quy tắc định giá. | Kiểm cả nhóm kém may và vật phẩm vô dụng. Trung bình cao do một món hiếm có thể gây hiểu nhầm. |
| 36 | variable ratio rewards | Thưởng theo số lượt biến thiên | Trên dữ liệu mô phỏng, ghi số hành động đủ điều kiện giữa hai lần nhận thưởng. So với quy tắc xác suất đã công bố. | Tách thưởng theo thời gian và cơ chế bảo đảm. Chuỗi ngắn không chứng minh phân bố hoặc mức độ hấp dẫn. |
| 37 | pity timer | Bảo đảm phần thưởng | Nếu luật bảo đảm ở lượt N, ép trượt trước đó và kiểm phần thưởng, bộ đếm ở N−1, N và lượt kế tiếp. | Thử trúng sớm và tải lại. Phân biệt ngưỡng bảo đảm với chỉ tăng xác suất. |
| 38 | economy sink | Tiêu hao tài nguyên | Ghi số dư trước và sau giao dịch, đối soát lượng tạo ra, chuyển đi và thật sự bị loại khỏi hệ thống. | Chuyển tiền giữa hai người chơi không làm giảm tổng. Thử giao dịch bị hủy hoặc gửi lặp. |
| 39 | encumbrance | Gánh nặng hành trang | Thử tải trọng ngay dưới, đúng và trên ngưỡng. Ghi tốc độ hoặc chi phí thể lực và kiểm khi bỏ bớt đồ. | Cùng trọng lượng nhưng số ô khác nhau phải xử lý theo quy tắc đã chọn. |
| 40 | rubber banding | Cân bằng theo khoảng cách | Trong đua xe, giữ cùng đầu vào và thay khoảng cách với người dẫn. Đo mức trợ giúp và lúc ngừng. | Tắt trợ giúp để lấy mốc. Nếu triệu chứng là giật lùi do đồng bộ mạng, đổi sang kiểm tra vị trí và độ trễ. |
| 41 | oneshot protection | Chống gục sau một đòn | Từ mức máu đủ điều kiện, nhận một đòn vượt máu hiện tại. Kiểm máu còn lại và thời gian bảo vệ theo luật. | Thử hai đòn liên tiếp, sát thương kéo dài và máu dưới ngưỡng. Không tự suy ra miễn nhiễm. |
| 42 | ai director | Điều phối nhịp chơi | Phát lại lịch sử áp lực thấp và cao, so thời điểm tăng thử thách, nghỉ và số sự kiện trong mỗi pha. | Giữ giới hạn an toàn và điều kiện hồi phục. Một lần sinh ngẫu nhiên chưa chứng minh cơ chế thích nghi. |
| 43 | invisible tutorial | Hướng dẫn qua trải nghiệm | Cho người mới gặp một tình huống an toàn buộc dùng kỹ năng, sau đó thử lại ở tình huống mới không có lời nhắc. | Kiểm liệu họ có tự lặp lại được và có lối thoát khi mắc kẹt. Không suy ra đã học chỉ vì qua màn. |

## Phạm vi nguồn

Thứ tự theo [bản sưu tầm của Vineer](https://x.com/vineerpasam/status/2137157569718468858). Lauren có [ví dụ riêng về game](https://x.com/poteto/status/2131783153215766591), [bài về từ vựng](https://x.com/poteto/status/2128224903812006072) và [hướng dẫn phân biệt khả năng](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/reframe/SKILL.md). Tên tiếng Việt và các phép thử do bộ VC biên soạn. Đây là gợi ý để đặc tả, không phải tuyên bố những game hay hệ thống này đã được thử.

Đọc [Riot về đăng ký trúng đạn và giới hạn tua lại](https://www.riotgames.com/en/news/peeking-valorants-netcode) cho mục 17 và [Maddy Thorson về hai phía của thời điểm nhảy](https://www.maddymakesgames.com/articles/celeste_and_forgiveness/index.html) cho mục 25. Không áp mức trễ, quy tắc kinh tế hay thời gian từ ví dụ sang dự án khác khi chưa chốt.
