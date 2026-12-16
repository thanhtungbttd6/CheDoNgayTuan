# 04. Kế hoạch thực hiện phiên bản 1 (Tiểu đoàn – Đại đội – Trung đội)

Thời lượng ước tính tính theo tuần làm việc của 1 lập trình viên có hỗ trợ Claude Code. Điều chỉnh sau khi khách hàng
trả lời các câu hỏi ở `01-phan-tich-yeu-cau.md` mục 4.

## Giai đoạn 0 – Nền tảng ✅ (bản 0.1.0, đã xong)

- Giải pháp .NET 10 LTS: Core / Data / Sync / App (WPF) / LanSimulator / tests, CI build trên Windows.
- Mô hình dữ liệu, migration đầu tiên, nhật ký thay đổi, xoá mềm.
- Lõi đồng bộ 3 cấp, kênh HTTP LAN, mã hoá AES-GCM, chốt IP nội bộ, giả lập 7 máy trên loopback.
- Giao diện khung: đăng nhập (bắt đổi mật khẩu lần đầu), Tổng quan, Quân nhân & quân số, Chế độ ngày tuần, Giao việc, Đồng bộ & lịch sử.
- 27 test tự động.

## Giai đoạn 1 – Hoàn thiện quản lý quân số (2–3 tuần)

- Sửa / xem chi tiết hồ sơ quân nhân; trường hồ sơ mở rộng theo yêu cầu khách hàng.
- Nhập danh sách quân nhân từ Excel (ClosedXML, chạy offline).
- Màn hình biến động quân số (chuyển đến, chuyển đi, ra quân) + xác minh.
- Quy trình điều chuyển quân nhân giữa hai đơn vị (bản ghi chuyển đi ở đơn vị cũ, bản ghi mới ở đơn vị mới).
- Chốt quân số theo buổi; cảnh báo đơn vị cấp dưới chưa chốt (tại Đại đội / Tiểu đoàn).

## Giai đoạn 2 – Chế độ ngày, tuần (2 tuần)

- Màn hình quản lý danh mục chế độ (thêm / sửa / ngưng áp dụng), thời gian biểu mùa hè / mùa đông.
- Kế hoạch tuần: lịch công tác tuần do cấp trên ban hành, đồng bộ xuống.
- Xác nhận kết quả của cấp trên cho cấp dưới (bản ghi `XacNhanKetQua` do cấp trên sở hữu).
- Thông báo bật lên (toast trên Windows) cho nhắc việc, chạy nền khi thu nhỏ xuống khay hệ thống.

## Giai đoạn 3 – Báo cáo, thống kê (2–3 tuần)

- Bảng tổng hợp quân số theo ngày / tuần / tháng, kết quả chế độ theo tuần / tháng.
- Biểu đồ (LiveCharts2 hoặc OxyPlot – vẽ cục bộ, không cần mạng).
- Xuất báo cáo theo biểu mẫu thống nhất: Excel (ClosedXML) và Word/PDF (QuestPDF – kiểm tra giấy phép).
- Tra cứu lịch sử: lọc nhật ký thay đổi theo đơn vị, người, thời gian; xem nội dung trước / sau.

## Giai đoạn 4 – Quản trị, an toàn thông tin, đồng bộ nâng cao (2–3 tuần)

- Quản lý tài khoản, vai trò trên giao diện; khoá tài khoản khi đăng nhập sai nhiều lần; nhật ký đăng nhập.
- Trình hướng dẫn cài đặt máy mới: chọn đơn vị, nhập khoá, địa chỉ cấp trên (thay sửa file JSON).
- Sao lưu / khôi phục CSDL tự động; mã hoá file CSDL theo quy định.
- Kênh đồng bộ dự phòng qua **USB / thư mục chia sẻ** (`IKenhDongBo` dạng file) cho nơi không có LAN.
- Tự dò máy cấp trên trong LAN (UDP broadcast, chỉ trên dải nội bộ).
- Màn hình theo dõi tình trạng đồng bộ các đơn vị cấp dưới tại Đại đội / Tiểu đoàn (lần cuối đồng bộ, lỗi).

## Giai đoạn 5 – Thử nghiệm và hoàn thiện (2–3 tuần)

- Thử nghiệm trên LAN thật 1 Tiểu đoàn: đo thời gian đồng bộ, kiểm tra tình huống mất mạng, mất điện, đổi giờ máy.
- Tiếp thu ý kiến cán bộ sử dụng, chỉnh giao diện.
- Tài liệu: hướng dẫn sử dụng, hướng dẫn quản trị, quy trình vận hành, tài liệu an toàn thông tin (đúng 3 sản phẩm ở mục 4 của yêu cầu).
- Bộ cài đặt offline (self-contained), quy trình cập nhật phiên bản bằng USB, chuyển đổi CSDL khi nâng cấp (migration).

## Sau phiên bản 1

- Mở rộng lên Trung đoàn / Sư đoàn.
- Chuẩn kết nối Đề án 33 (khi có đặc tả).
- Bản web nội bộ chỉ đọc cho chỉ huy (chạy trên máy Tiểu đoàn).

## Chưa làm trong nền tảng 0.1 (để không nhầm là đã có)

- Quản lý tài khoản trên giao diện (hiện chỉ có tài khoản `quantri` tạo tự động).
- Sửa hồ sơ quân nhân, màn hình biến động.
- Màn hình danh mục chế độ.
- Biểu đồ, xuất Excel / Word / PDF.
- Đồng bộ qua USB / thư mục chia sẻ, tự dò máy cấp trên.
- Nhiều máy cho cùng một đơn vị.
- Mã hoá file CSDL, sao lưu.
- Ứng dụng WPF chưa được chạy thử trên Windows trong môi trường phát triển hiện tại (chỉ biên dịch);
  CI GitHub Actions `windows-latest` build + test mỗi lần đẩy mã.
