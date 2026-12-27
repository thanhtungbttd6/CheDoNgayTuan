# 03. Kế hoạch

## Đã có (2.0.0)

- Cấu trúc Python, CSDL SQLite một file, dữ liệu mẫu tên giả.
- Giao diện tinh gọn, nền sáng: đăng nhập / thiết lập lần đầu và 4 mục Quân số, Quân nhân, Báo cáo, Cài đặt.
- Quân số: ghi người vắng, chốt ngày, xem lại các ngày đã chốt. Chế độ: một nhận xét chung mỗi ngày.
- 4 mẫu báo cáo theo thể thức văn bản hành chính, xem trước dạng trang giấy, xuất Excel và Word.
- Bộ cài .exe tạo bằng một lần bấm đúp, key bản quyền theo UUID máy, công cụ cấp key.
- Lời chào kèm việc cần nhắc, hộp cảnh báo / báo lỗi, âm thanh.
- Test nghiệp vụ, dữ liệu, báo cáo, thao tác giao diện; CI Windows chạy test trong venv và chụp ảnh giao diện.

## Việc tiếp theo

1. **Biểu mẫu báo cáo chính thức** (chờ đơn vị gửi file mẫu) → bộ điền dữ liệu vào file mẫu .xlsx / .docx.
2. Hoàn thiện hồ sơ quân nhân theo trường đơn vị yêu cầu; nhập danh sách từ Excel.
3. Lịch sử biến động quân số (chuyển đơn vị, ra quân...).
4. Nhiều tài khoản (chỉ huy, văn thư), nhật ký thay đổi.
5. Thử bộ cài trên máy thật của đơn vị, viết hướng dẫn sử dụng; phục hồi từ bản sao lưu ngay trong phần mềm.

## Câu hỏi cần đơn vị trả lời

1. File mẫu các báo cáo gửi tiểu đoàn (quân số ngày, tuần, tháng).
2. Các trường thông tin hồ sơ quân nhân cần có.
3. Phiên bản Windows trên máy sẽ cài (Qt 6 cần Windows 10 64-bit trở lên).
