# QT23 · Tích hợp MCP · Ví dụ

## Lệnh gọi minh họa

~~~text
Dùng $vc-23-mcp để ánh xạ dữ liệu hướng dẫn, tìm kiếm và mẫu ghi chú phát hành vào các thành phần MCP phù hợp.
~~~

## Tình huống và đầu vào

- **Trường hợp sử dụng**  Soạn ghi chú phát hành từ tài liệu dự án
- **Dữ liệu và thao tác**  Hướng dẫn, tìm kiếm và mẫu ghi chú
- **Bên kích hoạt, phiên bản và quyền**  Người dùng chọn mẫu, ứng dụng lấy dữ liệu, mô hình chỉ đề xuất tìm kiếm

## Đầu ra minh họa

Hướng dẫn phát hành là resource, tìm thay đổi theo từ khóa là tool, “soạn ghi chú” là prompt. Ứng dụng tự kiểm tra số phiên bản trước khi xuất bản nháp.

## Ca phân biệt

Máy chủ mất kết nối thì đánh dấu chưa lấy được thay đổi. Không tự tạo danh sách tính năng mới.

## Tìm thay đổi và tạo bản nháp

Một tool chỉ đọc có thể tìm và tóm lược thay đổi trong dự án đã cấp quyền. Máy chủ cố định phạm vi. Từ chối trường lạ `publish=true` và mã dự án khác. Khi thiếu một trang dữ liệu, trả kết quả chưa đầy đủ. Kiểm trong fixture rằng số lần ghi và gửi đều bằng 0. Việc phát hành cần công cụ cùng quyền riêng và yêu cầu phù hợp.
