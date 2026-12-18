# 03. Kế hoạch

## Đã có (2.0.0a1 – khung giao diện mới)

- Cấu trúc Python mới, CSDL SQLite một file, dữ liệu mẫu tên giả.
- Danh mục 11 chế độ ngày + 3 chế độ tuần theo Điều lệnh (công văn), giờ theo thời gian biểu mùa nóng / mùa lạnh, nhiều khung giờ / chế độ, sửa được trên giao diện; chuyển mùa ở thanh trên cùng hoặc Danh mục.
- 8 màn hình: đăng nhập / thiết lập lần đầu, tổng quan, quân nhân, quân số, chế độ ngày, chế độ tuần, báo cáo, danh mục.
- 6 mẫu báo cáo theo thể thức văn bản hành chính (quốc hiệu, tiêu ngữ, cấp trên, đơn vị, số, ngày tháng, nơi nhận, chữ ký), bảng tô màu và biểu đồ, xem trước dạng trang giấy, xuất Excel và Word.
- Chốt quân số ngày và sổ các ngày đã chốt (màn hình Quân số); nhắc "chưa chốt quân số" ở Tổng quan.
- Cột chức năng tự thu gọn / mở khi lia chuột; bảng quân nhân sắp xếp theo cột.
- Test nghiệp vụ, dữ liệu, báo cáo, mở thử mọi màn hình; CI Windows chạy test trong venv và chụp ảnh giao diện.

## Việc tiếp theo

1. **Biểu mẫu báo cáo chính thức** (chờ đơn vị gửi file mẫu) → bộ điền dữ liệu vào file mẫu .xlsx / .docx.
2. Thời gian biểu riêng cho sáng thứ Hai (hiện ghi trong mô tả chế độ Học tập); tự chuyển mùa theo ngày nếu đơn vị cần.
3. Hoàn thiện hồ sơ quân nhân theo trường đơn vị yêu cầu; nhập danh sách từ Excel.
4. Lịch sử biến động quân số (chuyển đơn vị, ra quân...).
5. Biểu đồ xu hướng tỷ lệ có mặt / hoàn thành chế độ (vẽ bằng QPainter, không thư viện ngoài).
6. Nhiều tài khoản (chỉ huy, văn thư), nhật ký thay đổi.
7. Khi phần mềm hoàn thiện: đóng gói .exe (PyInstaller), thử trên máy thật của đơn vị, viết hướng dẫn sử dụng.

## Câu hỏi cần đơn vị trả lời

1. File mẫu các báo cáo gửi tiểu đoàn (quân số ngày, tuần, tháng; kết quả chế độ).
2. Giờ tổng vệ sinh doanh trại chiều thứ Bảy (đang tạm theo giờ học tập buổi chiều).
3. Các trường thông tin hồ sơ quân nhân cần có.
4. Phiên bản Windows trên máy sẽ cài (Qt 6 cần Windows 10 64-bit trở lên).
