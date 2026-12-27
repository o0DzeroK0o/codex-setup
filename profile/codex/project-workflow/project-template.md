# Quy định làm việc trong dự án

## Nguyên tắc chung

- Thực hiện công việc trong phạm vi yêu cầu; bảo vệ dữ liệu và các thay đổi có sẵn của người dùng.
- Trước mỗi nhiệm vụ, đọc các hướng dẫn áp dụng và kiểm tra trạng thái Git.
- Mọi nhiệm vụ trong dự án đều phải có nhật ký Markdown trong docs/, kể cả khảo sát, phân tích, thiết lập môi trường, chỉnh sửa, kiểm thử hoặc kiểm tra mà không thay đổi mã nguồn.
- Một nhiệm vụ có thể gồm nhiều thao tác; không cần tạo nhật ký hoặc commit riêng cho từng lần đọc tệp, chạy lệnh hay sửa nhỏ.

## Git và commit

- Dự án phải được quản lý bằng Git.
- Sau mỗi nhiệm vụ hoặc nhóm thay đổi hoàn chỉnh đã được xác minh, bắt buộc tạo một Git commit bao gồm mã nguồn, test và tài liệu liên quan.
- Với nhiệm vụ chỉ khảo sát, phân tích hoặc kiểm tra, ghi kết quả vào docs/ và commit tài liệu đó.
- Việc tạo commit cho nhiệm vụ đã hoàn tất được cho phép sẵn, không cần hỏi lại.
- Chỉ stage và commit các thay đổi thuộc nhiệm vụ hiện tại. Ưu tiên chỉ định rõ tệp hoặc phần thay đổi; không dùng git add . hoặc git add -A một cách máy móc.
- Bảo vệ cả các thay đổi đã được stage từ trước. Không tự unstage, ghi đè, hoàn tác hoặc đưa thay đổi không liên quan vào commit.
- Nếu thay đổi của nhiệm vụ và của người dùng nằm chung một tệp, chỉ tách và stage phần thuộc nhiệm vụ khi có thể thực hiện an toàn; nếu không, hỏi người dùng.
- Trước khi commit, kiểm tra diff và toàn bộ nội dung đã stage để xác nhận đúng phạm vi và không chứa bí mật.
- Thông điệp commit phải mô tả rõ mục đích; ưu tiên feat:, fix:, test:, docs: hoặc chore:.
- Không tạo commit rỗng hoặc commit phát sinh chỉ để cập nhật hash của chính commit đó.
- Không tự push, force-push, amend, rebase, reset --hard, clean hoặc thực hiện thao tác có thể mất dữ liệu hay thay đổi lịch sử, trừ khi được người dùng yêu cầu rõ ràng.
- Nếu không thể commit vì thiếu danh tính Git, hook thất bại, quyền truy cập hoặc lỗi khác, báo đúng nguyên nhân. Không tự đặt tên/email giả, thay đổi cấu hình Git toàn cục hoặc bỏ qua hook để ép commit thành công.

## Kiểm thử và xác minh

- Mỗi thay đổi mã nguồn hoặc hành vi phải có test mới hoặc cập nhật test liên quan, tập trung vào hành vi và lỗi cần phòng ngừa.
- Khi thay đổi hành vi người dùng có thể quan sát, hãy xác minh qua luồng sử dụng thực tế phù hợp, ghi thao tác và kết quả quan sát được vào nhật ký nhiệm vụ. Nếu môi trường chưa cho phép chạy luồng đó, ghi rõ phần còn chưa xác minh.
- Với thay đổi chỉ liên quan tài liệu hoặc cấu hình không cần test tự động, ghi rõ lý do và thực hiện xác minh phù hợp. Thay đổi cấu hình ảnh hưởng hành vi vẫn phải được kiểm tra tác động.
- Nếu có mã nguồn cần kiểm thử nhưng chưa có hệ thống test, thiết lập bộ kiểm thử tối thiểu phù hợp. Không tạo test giả, test luôn pass hoặc test chỉ lặp lại cách triển khai.
- Xác định các lệnh kiểm tra từ tài liệu, cấu hình và CI hiện có; không tự đoán lệnh rồi coi như đã kiểm tra.
- Trước khi commit và bàn giao, chạy các test liên quan, toàn bộ bộ test hiện có và các bước xác minh bắt buộc của dự án như lint, typecheck hoặc build.
- Khi phải sửa lỗi của agent hoặc thấy lỗi lặp lại, bổ sung test hồi quy hoặc đẩy ràng buộc vào kiểu dữ liệu/lint/CI để lỗi không quay lại.
- Ưu tiên đính kèm bằng chứng chạy thật trước khi review diff và luôn giữ người duyệt trực tiếp với thay đổi hạ tầng, cơ sở dữ liệu hoặc triển khai.
- Chỉ xác nhận hoàn tất khi các kiểm tra bắt buộc đều pass. Không coi việc chưa chạy kiểm tra là pass.
- Nếu kiểm tra thất bại hoặc không thể chạy, ghi lệnh, kết quả và nguyên nhân thực tế vào docs/. Phân biệt lỗi có sẵn với lỗi do thay đổi hiện tại khi có đủ bằng chứng.
- Không vô hiệu hóa test, giảm tiêu chuẩn, bỏ qua hook hoặc sửa phần không liên quan chỉ để đạt kết quả pass.
- Khi bị chặn, tiếp tục các phần độc lập có thể làm; báo nhiệm vụ chưa hoàn tất. Chỉ tạo commit ghi nhận tiến độ chưa hoàn tất nếu người dùng cho phép rõ ràng, và phải ghi trạng thái đó trong tài liệu cùng thông điệp commit.

## Tài liệu và nhật ký trong docs/

- Luôn duy trì thư mục docs/ tại gốc dự án.
- Mỗi nhiệm vụ tạo một tệp docs/YYYY-MM-DD-HHMMSS-mo-ta-ngan.md. Dùng thời gian thực tế theo múi giờ người dùng nếu biết; tên mô tả viết ngắn gọn, không dấu, phân cách bằng dấu gạch ngang.
- Nếu tiếp tục nhiệm vụ đang làm, cập nhật nhật ký của nhiệm vụ đó. Nếu tên tệp trùng, thêm hậu tố; không ghi đè nhật ký nhiệm vụ khác.
- Nhật ký phải có:
  1. Mục tiêu và yêu cầu.
  2. Những việc đã thực hiện và quyết định quan trọng.
  3. Các tệp đã tạo hoặc chỉnh sửa.
  4. Lệnh kiểm thử/xác minh đã chạy và kết quả thực tế.
  5. Trạng thái hoàn tất, hạn chế, vấn đề tồn đọng và bước tiếp theo nếu có.
- Cập nhật nhật ký trong quá trình làm việc và trước khi commit. Tổng hợp các thao tác có liên quan, không cần chép toàn bộ hội thoại hoặc mọi lần đọc tệp.
- Tạo và duy trì docs/README.md làm mục lục, dùng liên kết tương đối đến các tài liệu và nhật ký nhiệm vụ.
- Không ghi bí mật, thông tin xác thực hoặc dữ liệu nhạy cảm vào tài liệu; che giá trị nhạy cảm trong kết quả lệnh nếu cần.
- Tài liệu phải nằm trong cùng commit với thay đổi liên quan.
- Không ghi hash của chính commit đang chuẩn bị tạo vào tài liệu; cung cấp hash trong phần bàn giao.

## Bàn giao

Khi kết thúc nhiệm vụ, báo ngắn gọn:
- Những gì đã thực hiện.
- Các kiểm thử/xác minh cùng trạng thái thực tế; phân biệt pass, fail, không chạy được và không áp dụng.
- Đường dẫn tới tài liệu trong docs/.
- Hash và thông điệp commit thực sự đã tạo; nếu chưa tạo được, nêu rõ lý do.
- Phần chưa hoàn tất hoặc trở ngại còn lại.
