# 01. Phân tích yêu cầu

## 0. Phạm vi hiện hành (từ phiên bản 2.0, 12/2026)

Chủ nhiệm dự án chỉ đạo **rút gọn**: làm **một phần mềm cá nhân chạy offline trên một máy, ở cấp Đại đội**.

- Bỏ đồng bộ qua mạng LAN giữa các máy và bỏ mô hình 3 cấp Trung đội – Đại đội – Tiểu đoàn.
- Dữ liệu của ban chỉ huy và các trung đội do đại đội nhập và tổng hợp luôn.
- Báo cáo lên cấp trên bằng cách **xuất file Excel / Word** từ dữ liệu đã nhập. Biểu mẫu chính thức đơn vị sẽ gửi sau.
- Chế độ: **11 chế độ trong ngày, 3 chế độ trong tuần** theo Điều lệnh quản lý bộ đội (danh sách theo bài trên Cổng
  TTĐT Chính phủ 27/02/2024); giờ theo thời gian biểu mùa nóng / mùa lạnh của đơn vị, sửa được. Treo quốc kỳ: đại đội
  không thực hiện nhưng vẫn liệt kê, có chú thích.
- Chuyển sang Python (PySide6) cho dễ phát triển; làm lại toàn bộ giao diện.

**Chốt thêm (26/12/2026): tinh gọn, trọng tâm là quân số.** Chế độ không theo dõi từng mục nữa mà chỉ ghi một nhận xét
chung mỗi ngày, có trong báo cáo. Giao diện đổi sang nền sáng, thân thiện. Điểm này thay cho dòng "11 chế độ trong ngày,
3 chế độ trong tuần" ở trên.

Các mục 1–4 bên dưới là phân tích của bản trước, giữ lại làm cơ sở; phần nói về đồng bộ LAN, giao việc giữa
các cấp, Đề án 33 không còn trong phạm vi hiện tại.

Nguồn: văn bản "Nội dung yêu cầu Chế độ ngày tuần" – nhiệm vụ *Ứng dụng công nghệ số trong quản lý quân số và
duy trì chế độ ngày, tuần tại đơn vị cơ sở trong Sư đoàn*, cùng chỉ đạo bổ sung của chủ nhiệm dự án.

## 1. Ràng buộc chốt với chủ nhiệm dự án

| Ràng buộc | Quyết định |
|---|---|
| Nền tảng | Ứng dụng **Windows** (desktop) |
| Mạng | **Hoàn toàn offline, nghiêm cấm Internet.** Chỉ dùng mạng LAN nội bộ để đồng bộ / xem dữ liệu giữa các máy |
| Phạm vi phiên bản 1 | Từ Tiểu đoàn trở xuống, 3 cấp: **Trung đội – Đại đội – Tiểu đoàn** |
| Môi trường phát triển | Không có LAN để thử → phải có lớp đồng bộ tách rời + bộ giả lập chạy trên một máy |

## 2. Điểm khác biệt với văn bản gốc (cần xác nhận với khách hàng)

1. **Văn bản ghi sản phẩm là "bản web + bản mobile".** Chủ nhiệm dự án chỉ đạo làm bản Windows offline.
   Kiến trúc hiện tại vẫn mở đường cho bản web nội bộ sau này: máy Tiểu đoàn đã chạy máy chủ HTTP (Kestrel),
   có thể thêm giao diện web chỉ đọc phục vụ trong LAN. Bản mobile cần thiết bị di động trong mạng nội bộ,
   chưa nằm trong phạm vi.
2. **Văn bản ghi "phân cấp từ cấp đại đội đến cấp cao hơn"**; phiên bản 1 làm xuống tới **Trung đội** theo chỉ đạo.
   Thiết kế cây đơn vị không giới hạn số tầng, mở rộng lên Trung đoàn / Sư đoàn chỉ cần thêm giá trị `CapDonVi`.
3. **"Thiết kế theo chuẩn kết nối Hệ thống Tự động hoá chỉ huy – Đề án 33"**: chưa có tài liệu chuẩn.
   Cần khách hàng cung cấp đặc tả (định dạng dữ liệu, giao thức, danh mục mã đơn vị) để làm bộ chuyển đổi xuất / nhập.

## 3. Ánh xạ yêu cầu → chức năng

Ký hiệu: ✅ đã có trong nền tảng 0.1 · 🟡 có phần lõi, thiếu giao diện / hoàn thiện · ⬜ chưa làm (theo kế hoạch)

### 3.1.a Quản lý hồ sơ quân nhân

| Yêu cầu | Trạng thái | Ghi chú |
|---|---|---|
| Họ tên, cấp bậc, chức vụ, đơn vị, đối tượng | ✅ | `QuanNhan` + màn hình "Quân nhân & quân số" |
| Số hoá hồ sơ, tra cứu theo phân quyền | 🟡 | Tìm theo tên, lọc theo đơn vị; thiếu sửa hồ sơ, trường mở rộng |
| Quân số hiện có, vắng mặt, biến động | 🟡 | `VangMat`, `XacNhanQuanSo`, `BienDongQuanSo` (chưa có giao diện biến động) |

### 3.1.b Theo dõi duy trì chế độ ngày, tuần

| Yêu cầu | Trạng thái | Ghi chú |
|---|---|---|
| Số hoá nội dung, kế hoạch, lịch chế độ | 🟡 | `CheDoMau` + danh mục mặc định; thiếu màn hình chỉnh danh mục / thời gian biểu mùa |
| Chế độ trong ngày (thể dục sáng, đọc báo nghe tin, học tập, công tác, sinh hoạt, kiểm tra nội vụ…) | ✅ | |
| Chế độ trong tuần (chào cờ, duyệt đội ngũ, thông báo chính trị, sinh hoạt đơn vị, ngày kỹ thuật…) | ✅ | |
| Cập nhật kết quả: hoàn thành / chưa / nội dung cần khắc phục | ✅ | `KetQuaCheDo` |
| Cán bộ cập nhật, kiểm tra, xác nhận theo chức trách | 🟡 | Chỉ huy xác nhận đơn vị mình; cấp trên xác nhận cấp dưới cần bản ghi riêng |

### 3.1.c Thông báo, nhắc việc

| Yêu cầu | Trạng thái |
|---|---|
| Tự động thông báo lịch chế độ | 🟡 lõi `NhacViec` có; thiếu thông báo bật lên (toast) |
| Nhắc nội dung sắp đến hạn / chưa cập nhật | ✅ |
| Cảnh báo thiếu thông tin quân số, chưa báo cáo, biến động cần xác minh | ✅ |
| Theo dõi tiến độ nhiệm vụ của các bộ phận | ✅ Giao việc + tiến độ |

### 3.1.d Báo cáo, thống kê

| Yêu cầu | Trạng thái |
|---|---|
| Bảng tổng hợp quân số theo ngày / tuần / tháng | 🟡 theo ngày; tuần / tháng chưa |
| Thống kê có mặt / vắng / biến động theo cấp | ✅ |
| Biểu đồ trực quan | ⬜ |
| Xuất báo cáo theo biểu mẫu thống nhất | ⬜ cần biểu mẫu mẫu từ khách hàng |
| Lưu trữ lịch sử phục vụ tra cứu | ✅ nhật ký thay đổi + xoá mềm |

### 3.2 Quản lý và phân quyền

| Yêu cầu | Trạng thái |
|---|---|
| Dữ liệu tập trung, thống nhất | ✅ Tiểu đoàn có bản tổng hợp đầy đủ qua đồng bộ |
| Phân quyền theo chức trách các cấp | ✅ 4 vai trò; 🟡 thiếu màn hình quản lý tài khoản |
| Kiểm tra, xác nhận, lịch sử cập nhật | ✅ |
| An toàn thông tin, bảo mật | ✅ offline, chặn IP ngoài, AES-GCM, PBKDF2; ⬜ mã hoá file CSDL, sao lưu |

### 3.3 Thử nghiệm, tài liệu

⬜ Tài liệu hướng dẫn sử dụng, quản trị, quy trình vận hành, đánh giá thử nghiệm – xem kế hoạch giai đoạn 5.

## 4. Câu hỏi cần khách hàng trả lời

1. Biểu mẫu báo cáo quân số / kết quả chế độ đang dùng (file Word / Excel mẫu).
2. Thời gian biểu chế độ ngày của đơn vị (mùa hè / mùa đông) và danh sách chế độ tuần chính xác.
3. Mỗi đơn vị có bao nhiêu máy? (Phiên bản 1 giả định **1 máy / đơn vị**.)
4. Ai được giao quyền quản trị ở từng cấp; có yêu cầu đăng nhập bằng thẻ / USB token không?
5. Đặc tả chuẩn kết nối Đề án 33.
6. Có cần trường thông tin hồ sơ nào thêm (ngày nhập ngũ, quê quán, đảng viên, trình độ…)?
7. Máy trong LAN có đồng bộ giờ chung không? (ảnh hưởng tới nhắc việc và kiểm tra thời gian gói tin)
