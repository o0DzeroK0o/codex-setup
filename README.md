# Khôi phục Codex trên Windows

Sau khi cài lại Windows x64, [tải bản ZIP mới nhất](https://github.com/o0DzeroK0o/codex-setup/archive/refs/heads/main.zip), giải nén vào thư mục ngắn và nhấp đúp **`Setup.cmd`**. GitHub có thể yêu cầu đăng nhập để tải repo riêng tư. Nếu đã có ZIP, bạn có thể chạy ngay sau khi giải nén. Dùng tài khoản Windows sẽ chạy Codex và đóng Codex trong lúc cài.

Ở bước cuối, nếu Git Credential Manager chưa có phiên hợp lệ, bộ cài tự mở trình duyệt. **Đăng nhập bằng `o0DzeroK0o` và cấp quyền cho Git Credential Manager** nếu GitHub yêu cầu. Giữ cửa sổ cài đặt mở. Sau khi xác minh tài khoản và quyền ghi, bộ cài tự thiết lập đồng bộ thêm, sửa và xóa. Bạn không cần chạy thêm lệnh.

Cần Internet, Microsoft Store và [App Installer có WinGet](https://learn.microsoft.com/windows/package-manager/winget/). Hãy để cửa sổ mở đến khi có kết quả. WinGet được gọi với tùy chọn chấp nhận điều khoản gói và nguồn. Windows có thể yêu cầu xác nhận cài ứng dụng. Bộ cài tải cả trình duyệt, PyTorch và mô hình Laya khoảng 678 MB, nên hãy để trống vài GB.

- **`SETUP OK`** cho biết các bước cài đã trả về thành công. Mở lại Codex, đăng nhập, kết nối các dịch vụ cần dùng và xem lại quyền của plugin và hook.
- **`FILES OK`** xác nhận phần tệp đã khôi phục. Nếu cuối màn hình có `INCOMPLETE`, xem tên bước lỗi và chạy lại sau khi khắc phục. Mã 2 của bước cài trực tuyến báo còn thiếu thành phần.
- **`Conflict`** cho biết tệp được quản lý đã khác bản chụp. Bộ cài dừng trước khi chép. Kiểm tra tệp được nêu trước khi chọn ghi đè.

## Sao lưu tự động

Windows Task Scheduler chạy **Codex-ProfileSync-o0DzeroK0o** mỗi 2 phút trong phiên đăng nhập của bạn. Có thể đóng Codex và xóa thư mục giải nén sau khi thiết lập thành công. Thay đổi giữa hai lượt quét được gộp lại. Khi máy tắt, ngủ hoặc mất mạng, chương trình sẽ kiểm tra trạng thái hiện tại khi chạy được trở lại.

1. Chương trình đọc các tệp văn bản mới và đã sửa trong `~/.codex/skills`, `~/.agents/skills`, `~/.codex/agents`, `project-workflow`, `scripts`, `rules`, `prompts`, `hooks` của Codex và `~/.agents/scripts`. Có cả `~/.codex/AGENTS.md`, script phổ biến ngay dưới `~/.codex` và hai tệp khai báo gói Puppeteer. Các phần mở rộng được chọn trong `sync.py`.
2. Từ `config.toml`, chương trình chỉ trích xuất lựa chọn model, mức suy luận, ngữ cảnh, tính năng bật/tắt, một số tùy chọn ứng dụng, Windows và trạng thái plugin tích hợp, ECC, REA. Không sao chép nguyên tệp, biến môi trường MCP, URL máy chủ, danh sách dự án hay quyền đã duyệt. Phiên bản phần mềm trong bộ cài vẫn được ghim riêng.
3. Chương trình kiểm tra hai lần cách nhau 4 giây khi có thay đổi, dùng Git Credential Manager để xác minh tài khoản chủ sở hữu và đúng repo riêng tư. Chỉ ghi các tệp thuộc `profile/` và `snapshot.json` vào cùng một commit trên `main` qua API GitHub, sau đó đọc lại kết quả. Phiên bản đã tải về máy là bản tĩnh. Lấy bản mới nhất trên GitHub khi cần khôi phục.
4. Thư mục ẩn, tệp liên kết, bộ nhớ đệm, thông tin đăng nhập và phần mở rộng ngoài danh sách không được chọn để tải lên. Chương trình dừng lô có dấu hiệu lộ bí mật, xung đột, tệp tải lên vượt 12 MiB hoặc tổng tải lên vượt 24 MiB hay 500 tệp. Bộ lọc không thể nhận diện mọi bí mật. Đừng lưu khóa hay dữ liệu cá nhân vào mã nguồn, ví dụ hoặc ghi chú trong thư mục được theo dõi.

### Khi xóa hoặc đổi tên

Khi bạn xóa một skill, agent hoặc script đã sao lưu, tác vụ chờ **hai lượt quét liên tiếp** có cùng danh sách tệp thiếu. Lần đầu ghi `confirming` và lưu danh sách vào `missing.json` trên máy. Nếu bạn khôi phục tệp trước lượt sau, tác vụ hủy yêu cầu xóa đó. Tác vụ kiểm tra lại nguồn và bản GitHub, sau đó xóa tệp khỏi `profile/` và cập nhật `snapshot.json` trong cùng một commit trên `main`. Khi đổi tên, đường dẫn cũ được gỡ cùng lúc với việc thêm đường dẫn mới. Các thay đổi đi cùng lô sẽ chờ xác nhận.

- Áp dụng cho tệp đã theo dõi trong `~/.codex/skills`, `~/.agents/skills`, `~/.codex/agents`, `~/.codex/scripts`, `~/.agents/scripts` và các script có đuôi được hỗ trợ ở các vị trí khác trong phạm vi quét. Xóa cả thư mục của một skill sẽ gỡ cả tài liệu và tệp phụ đã sao lưu của skill đó.
- Không tự xóa `~/.codex/AGENTS.md`, cấu hình, quy tắc hay tệp khác ngoài phạm vi trên. Nếu mất cả thư mục nguồn như `~/.codex/skills`, gặp liên kết thay thế tệp, mất quyền đọc hoặc bản GitHub có thay đổi xung đột, tác vụ báo lỗi. Giữ thư mục nguồn, kể cả khi xóa mục cuối cùng trong đó.
- Trước khi cài lại máy, đợi khoảng **2–4 phút** khi máy có mạng, xem `published` và số `deleted` trong `events.jsonl`, rồi kiểm tra nhánh `main`. Hãy tải ZIP mới nhất. ZIP cũ và lịch sử Git vẫn giữ bản trước khi xóa. Để lấy lại một mục đã xóa nhầm, chép riêng mục đó từ commit trước vào đúng thư mục trên máy. Lượt quét tiếp theo sẽ sao lưu lại.
- Bộ cài bỏ qua các thành phần phụ thuộc của skill đã gỡ. Nếu thấy `GUIDE REVIEW`, kiểm tra các tham chiếu cũ trong hướng dẫn. Bộ cài vẫn kiểm tra quyền bật đồng bộ và trả mã 2 để báo cần xem lại hướng dẫn.

Một số script dùng từ `token` trong mã phân tích cú pháp. Khi cài, chương trình lưu dấu băm của các dòng dễ bị nhận nhầm trong `known-lines.json` trên máy. Những dòng này chỉ được giữ nguyên trong cùng tệp khi khớp cả với bản đã lưu trên GitHub. Thêm dòng đáng ngờ, sửa nội dung dòng đó hoặc chép sang tệp khác sẽ chặn lô và ghi `error` vào `status.json`.

### Đăng nhập GitHub khi cài đặt

- Nếu phiên đăng nhập trong Git Credential Manager còn hợp lệ, bộ cài bỏ qua trình duyệt. Khi thiếu phiên hoặc GitHub trả mã 401, bộ cài yêu cầu đăng nhập một lần và chờ tối đa 10 phút. Đăng nhập trên trang GitHub để tải ZIP và cấp quyền cho Git Credential Manager là hai bước riêng.
- Nếu bạn hủy, hết thời gian, chọn sai tài khoản hoặc thiếu quyền ghi vào đúng repo riêng tư, bộ cài báo `Auto-sync setup incomplete` và dừng trước khi đăng ký tác vụ. Các tệp đã khôi phục vẫn còn. Kiểm tra thông báo, chọn đúng tài khoản trong trình duyệt rồi mở lại `Setup.cmd` để thử lại.
- Các chế độ `--files-only`, `--target`, `--check` và `--dry-run` đều bỏ qua đăng nhập và đăng ký lịch. Tác vụ nền không mở trình duyệt. Nếu bạn đã chủ động tạm dừng tác vụ, chạy lại bộ cài vẫn giữ trạng thái đó.

### Kiểm tra và điều khiển bằng PowerShell

```powershell
$task = "Codex-ProfileSync-o0DzeroK0o"
$dir = "$env:LOCALAPPDATA\CodexProfileSync"
Get-ScheduledTaskInfo -TaskName $task
Get-Content "$dir\status.json"
Get-Content "$dir\events.jsonl" -Tail 10
python -I -B "$dir\sync.py" --dry-run
```

`published` báo đã đẩy và xác minh, `recovered` báo đã đối chiếu được lần ghi trước, `unchanged` báo không có gì mới. `--dry-run` chỉ đếm tệp thêm hoặc sửa trong `files` và tệp dự kiến xóa trong `deleted`, không tính là một lượt xác nhận. Nếu có `error`, xem `reason`. Lần sau tự thử lại. Khi có xung đột, hãy đối chiếu thay đổi trên GitHub và máy trước khi chỉnh sửa. Không xóa `pending.json` hay `baseline.json` để bỏ qua kiểm tra.

| Thao tác | Lệnh PowerShell |
|---|---|
| Tạm dừng | `Disable-ScheduledTask -TaskName $task` |
| Bật lại | `Enable-ScheduledTask -TaskName $task` |
| Chạy ngay | `Start-ScheduledTask -TaskName $task` |
| Gỡ lịch | `Unregister-ScheduledTask -TaskName $task` |

## Những gì được khôi phục

| Thành phần | Cách thực hiện |
|---|---|
| Skill trong `~/.codex/skills` và `~/.agents/skills` | Chép từ `profile/`, kiểm tra SHA-256 theo `snapshot.json`. Bản đầu có 63 skill gồm 32 VC, 16 SOP, tài liệu, mẫu, mã nguồn và bài kiểm thử. |
| Hướng dẫn và agent | Khôi phục `~/.codex/AGENTS.md`, `agents/evidence_reviewer.toml`, `agents/harness_critic.toml`, `project-workflow/` và mẫu hook với đường dẫn mới. Mẫu hook không tự bật. |
| Cấu hình | Ghép các mục còn thiếu trong `~/.codex/config.toml`. Giữ lựa chọn hiện có, kể cả plugin đã tắt. Các mục `skills`, `desktop` và `windows` đã có được giữ nguyên cả nhóm. |
| Phần mềm | Khi thiếu, cài Python 3.12, Git, Node.js LTS, Codex CLI 0.169.0, [Codex Desktop](https://apps.microsoft.com/detail/9plm9xgg6vks), FFmpeg, uv và thư viện của project-workflow. Dùng bản phần mềm đã có nếu tìm thấy. |
| [Plugin](https://developers.openai.com/plugins/build/plugins) | Dùng CLI đăng ký nguồn Git tại commit đã lưu và cài ECC 2.2.3, REA 6.9.0. Codex tự quản lý plugin tích hợp và phiên bản ứng dụng. |
| Trình duyệt và MCP | Khôi phục Puppeteer và Chrome DevTools MCP theo package-lock, tìm Chrome mới và tải [DeskDive 0.5.1](https://github.com/lymvista/DeskDive/releases/tag/v0.5.1) nếu thiếu. Kiểm tra mã băm của tệp DeskDive mới tải. Chỉ đăng ký MCP khi tìm thấy công cụ. |
| Môi trường Python | Tạo môi trường riêng cho `web-api-check`, `local-decisions` và tải mô hình Laya theo phiên bản, mã băm lưu trong skill. |

## Quyền truy cập và dữ liệu riêng

Repo riêng tư này lưu các tùy chỉnh. Không đưa vào Git tệp đăng nhập, mật khẩu, token, khóa API, phiên trò chuyện, bộ nhớ, nhật ký, cơ sở dữ liệu, thư mục dự án, danh sách dự án tin cậy, quyết định duyệt hook, hồ sơ trình duyệt hay bản sao cache. Đừng thêm cả thư mục `.codex` vào Git.

Địa chỉ máy chủ nội bộ của máy cũ không được sao chép. Nếu tài khoản mới không có model `gpt-6.3-astra` hoặc mức suy luận `ultra`, chọn model và mức phù hợp trong Codex. `node_repl`, thông báo và đường dẫn nội bộ của ứng dụng phụ thuộc bản Codex mới. Các kết nối theo tài khoản như Drive, Notion và dịch vụ bên ngoài cần đăng nhập lại. Thư viện dự án ngoài Codex như Lemo-Opuscar và nội dung tự tạo bên ngoài các thư mục trên cần được lưu riêng.

## Tùy chọn trong PowerShell

Chạy tại thư mục đã giải nén. Các tùy chọn bên dưới cần Python 3.12 có sẵn.

| Lệnh | Tác dụng |
|---|---|
| `.\Setup.cmd` | Khôi phục đầy đủ, có tải phụ thuộc. |
| `.\Setup.cmd --dry-run` | Xem số tệp cần thay đổi. Không ghi hay cài phần mềm. |
| `.\Setup.cmd --files-only` | Chỉ khôi phục tệp và thiết lập nền, dùng được khi ngoại tuyến. |
| `.\Setup.cmd --target "D:\Test Codex"` | Tạo bản thử trong thư mục riêng, luôn ngoại tuyến. |
| `.\Setup.cmd --check` | Kiểm tra tệp trong hồ sơ đang dùng và các mục cấu hình còn thiếu. Có thể kết hợp với `--target`. Không kiểm tra kết nối tài khoản hay chạy từng skill. |
| `.\Setup.cmd --replace` | Sao lưu rồi thay các tệp được quản lý đang khác. Vẫn giữ tùy chọn đã có trong config. Thêm `--files-only` nếu cần. |

Khi một tệp cũ cần thay đổi, bộ cài giữ bản cũ trong `%USERPROFILE%\codex-backups\<thời điểm>\` theo cấu trúc gốc. Mỗi đợt ghi có thể tạo thư mục riêng, kể cả khi thêm MCP. Với `--target`, bản sao nằm trong thư mục đích. Để phục hồi, đóng Codex rồi chép đúng tệp từ mốc trước khi sửa về vị trí tương ứng. Giữ bản sao này riêng vì cấu hình cũ có thể chứa thông tin nhạy cảm. Khi gặp lỗi ghi, chương trình cố hoàn tác đợt ghi đang thực hiện. Các ứng dụng và gói đã cài được giữ nguyên.

## Kiểm tra bộ cài

Từ thư mục repo có Python 3.12 và Node.js, chạy `python -B -X utf8 -m unittest discover -s tests -v`. Các ca thử dùng thư mục tạm và GitHub giả lập. Bộ kiểm tra bao gồm đăng nhập, hủy cấp quyền, sai tài khoản, lỗi mạng và gián đoạn sau khi ghi. Xem tổng kết unittest ở cuối.
