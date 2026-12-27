# 02. Kiến trúc và thiết kế giao diện

## 1. Kiến trúc

```
chedongaytuan/
├── nghiep_vu/     thuần Python: danh mục, chế độ mặc định, thống kê quân số, mật khẩu
├── du_lieu/       SQLite: lược đồ (csdl.py), kho truy vấn (kho.py), dữ liệu mẫu
├── bao_cao/       mẫu báo cáo → VanBanBaoCao → excel.py / word.py / html.py (xem trước)
├── giao_dien/     PySide6: chu_de.py, thanh_phan.py, cua_so_chinh.py, dang_nhap.py, man_hinh/*
├── cong_cu/       công cụ phát triển (chụp ảnh, đóng gói, cấp key, tạo âm thanh)
└── tai_nguyen/    phông chữ nhúng (OFL), biểu tượng SVG, âm thanh
```

- Một máy, một file CSDL `du-lieu/che-do-ngay-tuan.db`. Sao lưu bằng API backup của SQLite (màn hình Cài đặt).
- Đơn vị: một **đại đội** gốc; đơn vị trực thuộc mặc định: C bộ, b1, b2, b3, a.CO60mm, a.ĐL (thêm / sửa được).
  Quân nhân trong trung đội ghi thêm tiểu đội (a1, a2, a3). Chức vụ lưu bằng chữ viết tắt (ct, pct, ctv, ctv/p, bt,
  at, kđt, y tá, cs – danh mục trong `nghiep_vu/danh_muc.py`).
- Chế độ: bảng `nhan_xet_che_do`, mỗi ngày một nhận xét chung cho cả đại đội: `danh_gia` = `tot` / `co_ton_tai`
  (rỗng nếu mới ghi nội dung, chưa chọn) và `noi_dung`. Các bảng `che_do`, `khung_gio`, `ket_qua_che_do` của bản trước
  giữ nguyên dữ liệu nhưng không còn màn hình nào dùng.
- Chốt quân số: bảng `chot_quan_so`, mỗi ngày một bản (chốt lại thì ghi đè). Lưu tổng số và chi tiết JSON
  (từng đơn vị, danh sách vắng kèm tên, đơn vị, lý do) đúng như lúc chốt, để quân nhân chuyển đơn vị hay hồ sơ đổi
  về sau thì số đã chốt vẫn giữ nguyên. Ngày đã chốt, bảng quân số hiện số đã chốt và báo khi vắng mặt thay đổi sau đó.

### Báo cáo

Mỗi mẫu là một lớp `MauBaoCao` (`mau.py`) trả về `VanBanBaoCao` (`mo_hinh.py`): phần đầu theo thể thức văn bản
hành chính (cơ quan cấp trên, đơn vị, số, quốc hiệu – tiêu ngữ, địa danh – ngày tháng, "BÁO CÁO" + trích yếu) và một
dãy khối nội dung `Muc` (đề mục), `Doan` (đoạn văn, `**đậm**`), `Bang` (tiêu đề 1–2 tầng, dòng nhóm, dòng cộng,
kiểu cột `stt/chu/so/ti_le/phan_tram/ngay`), `BieuDo` (cột). Cuối là nơi nhận và chữ ký.

| Mẫu | Kỳ | Nội dung |
|---|---|---|
| BC-01 Quân số | ngày / tuần / tháng | Bảng quân số theo đơn vị × lý do vắng (ưu tiên số đã chốt), danh sách vắng, nhận xét chế độ trong ngày; kỳ tuần / tháng: diễn biến từng ngày + biểu đồ |
| BC-02 Tổng hợp | tuần / tháng | Quân số bình quân, số ngày chế độ tốt / có tồn tại, bảng từng ngày kèm nhận xét, biểu đồ |
| BC-03 Trích ngang | ngày | Danh sách quân nhân nhóm theo đơn vị |
| BC-04 Cơ cấu | ngày | Đối tượng, đảng viên, cấp bậc theo đơn vị + biểu đồ |

Bộ kết xuất: `word.py` (A4, Times New Roman 14; quốc hiệu, tên đơn vị 13; bảng 12–13; thanh biểu đồ bằng ô bảng),
`excel.py` (một trang tính trên lưới cột đều, biểu đồ cột thật của Excel, số liệu ở trang "Số liệu biểu đồ"),
`html.py` (bản xem trước trong `QTextBrowser`, phông Tinos – cùng số đo Times New Roman – kèm trong `tai_nguyen`).

Khi có **biểu mẫu thống nhất**, hướng làm dự kiến: dùng chính file .xlsx / .docx mẫu của đơn vị làm khuôn, đặt các
trường giữ chỗ (ví dụ `{{tong_quan_so}}`, bảng lặp theo đơn vị) rồi điền dữ liệu – giữ nguyên định dạng gốc.

## 2. Phong cách giao diện

Mục tiêu: cán bộ không rành máy tính mở ra là làm được. Nền xám sáng, thẻ trắng bo góc, chữ lớn, ít thứ trên màn hình.

| Thành phần | Quy định |
|---|---|
| Màu | Nền `#F6F5F1`, cột trái `#EEECE6`, thẻ trắng, chữ `#2B2A27`. Vàng `#F2C230` cho nút chính và lựa chọn đang bật (chữ trên nền vàng là màu chữ đậm). Xanh lá: có mặt, đã chốt. Cam đất: vắng, có tồn tại, chưa chốt. Đỏ: chỉ khi báo lỗi |
| Chữ | Be Vietnam Pro cho nội dung (nhỏ nhất 14 px, trừ dòng phiên bản), Source Serif 4 cho tiêu đề trang và số lớn. Viết hoa đầu câu, không in hoa toàn bộ |
| Hình | Logo ô vàng bo tròn với ngôi sao trắng cánh mềm (`Logo`, vẽ bằng `QPainter`). Biểu tượng nét tròn 1.7 px trong `tai_nguyen/bieu_tuong/*.svg` |
| Nút (`Nut`) | `chinh` nền vàng, mỗi màn hình chỉ một nút; `phu` trắng viền xám; `mo` không viền |
| Điều hướng | Cột trái 220 px luôn hiện tên: Quân số, Quân nhân, Báo cáo, Cài đặt |
| Bố cục | Tiêu đề và nút ở trên, nội dung một cột ở giữa; màn hình Quân số có khung nhận xét và nút Chốt ngày cố định dưới cùng |
| Nhập liệu | Mở hộp thoại riêng cho từng việc (ghi người vắng, hồ sơ quân nhân) |
| Thông báo | `thong_bao.py`: thẻ giữa cửa sổ, nền sau tối nhẹ, biểu tượng nảy nhẹ, có âm thanh. Nút vàng luôn là phương án an toàn khi cảnh báo |
| Hiệu ứng | Nền vàng trượt nhẹ tới mục được chọn (dưới 0,2 giây), viền khung nhận xét chuyển vàng khi đang gõ, thông báo nổi tự ẩn |

Giao diện phải dùng được trên màn hình 1366 × 768, kể cả khi Windows đặt phóng to 125% (cửa sổ còn khoảng 1060 × 560).
