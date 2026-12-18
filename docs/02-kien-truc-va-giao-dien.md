# 02. Kiến trúc và thiết kế giao diện

## 1. Kiến trúc

```
chedongaytuan/
├── nghiep_vu/     thuần Python: danh mục, 11 + 3 chế độ mặc định, thống kê, nhắc việc, mật khẩu
├── du_lieu/       SQLite: lược đồ (csdl.py), kho truy vấn (kho.py), dữ liệu mẫu
├── bao_cao/       mẫu báo cáo → BangBaoCao → excel.py / word.py
├── giao_dien/     PySide6: chu_de.py, thanh_phan.py, cua_so_chinh.py, dang_nhap.py, man_hinh/*
├── cong_cu/       công cụ phát triển (chup_giao_dien)
└── tai_nguyen/    phông chữ nhúng (OFL)
```

- Một máy, một file CSDL `du-lieu/che-do-ngay-tuan.db`. Sao lưu bằng API backup của SQLite (màn hình Danh mục).
- Đơn vị: một **đại đội** gốc; đơn vị trực thuộc mặc định: C bộ, b1, b2, b3, a.CO60mm, a.ĐL (thêm / sửa được).
  Quân nhân trong trung đội ghi thêm tiểu đội (a1, a2, a3). Chức vụ lưu bằng chữ viết tắt (ct, pct, ctv, ctv/p, bt,
  at, kđt, y tá, cs – danh mục trong `nghiep_vu/danh_muc.py`). Kết quả chế độ
  ghi theo (ngày, chế độ, đơn vị con) – đại đội tổng hợp.
- Chế độ: bảng `che_do` + `khung_gio` (một chế độ có nhiều khung giờ: ăn 3 bữa, học sáng / chiều, nghỉ trưa /
  ngủ đêm; khung qua nửa đêm như 21:30–05:00 được hỗ trợ). Mỗi khung giờ thuộc `mua` = `nong` / `lanh` / `chung`;
  mùa đang áp dụng lưu ở `thong_tin.mua` (khởi tạo theo tháng: 4–10 là mùa nóng), `Kho.danh_sach_che_do()` trả
  khung giờ của mùa đó. `che_do.dai_doi_thuc_hien = 0` + `chu_thich`: chế độ vẫn liệt kê (treo quốc kỳ) nhưng không
  ghi kết quả, không tính tỷ lệ, không nhắc việc. Danh mục mặc định ở `nghiep_vu/che_do_mac_dinh.py`; lược đồ 4 nâng
  cấp CSDL cũ sang danh mục mới (ẩn "Tăng gia sản xuất", "Ngày kỹ thuật" cũ, giữ kết quả đã ghi).
- Chốt quân số: bảng `chot_quan_so`, mỗi ngày một bản (chốt lại thì ghi đè). Lưu tổng số và chi tiết JSON
  (từng đơn vị, danh sách vắng kèm tên, đơn vị, lý do) đúng như lúc chốt, để quân nhân chuyển đơn vị hay hồ sơ đổi
  về sau thì số đã chốt vẫn giữ nguyên. Ngày đã chốt, bảng quân số hiện số đã chốt và báo khi vắng mặt thay đổi sau đó.

### Báo cáo

Mỗi mẫu là một lớp `MauBaoCao` trả về `BangBaoCao` (tiêu đề, cột, hàng, hàng cộng, ghi chú). `excel.py` và
`word.py` trình bày theo thể thức hành chính: tên cơ quan cấp trên / đơn vị, quốc hiệu – tiêu ngữ, tiêu đề, bảng,
khối ký "NGƯỜI LẬP" – "ĐẠI ĐỘI TRƯỞNG", phông Times New Roman.

Khi có **biểu mẫu thống nhất**, hướng làm dự kiến: dùng chính file .xlsx / .docx mẫu của đơn vị làm khuôn, đặt các
trường giữ chỗ (ví dụ `{{tong_quan_so}}`, bảng lặp theo đơn vị) rồi điền dữ liệu – giữ nguyên định dạng gốc.

## 2. Hệ thiết kế "Sở chỉ huy"

Mục tiêu: không giống phần mềm văn phòng phổ thông; cứng, góc cạnh, rõ ràng như bảng tác chiến, vẫn dễ đọc khi
nhập liệu nhiều giờ.

| Thành phần | Quy định |
|---|---|
| Nền | Than chì xanh quân phục `#0D100D`, lưới tọa độ 32 px kiểu bản đồ, dấu chữ thập mỗi 5 ô |
| Tấm (`KhungVat`) | Vát góc trên trái / dưới phải 14 px, viền 1 px, tiêu đề in hoa có dấu vuông vàng, vạch vàng dưới tiêu đề, ngoặc góc kính ngắm |
| Lời chú thích | Viết cho cán bộ sử dụng: câu ngắn, dễ hiểu, không dùng mã kỹ thuật (QS-01, AUTH…) |
| Màu | Vàng hiệu lệnh `#E8AE2E` (hành động, mục chọn, "đang diễn ra"), rêu `#9CB04F` (hoàn thành, có mặt), cam `#D9822B` (chưa đạt, vắng), đỏ `#E0482F` (báo động), xanh thép `#6E9BB8` (thông tin, sắp tới) |
| Chữ | Chakra Petch – tiêu đề in hoa, nhãn giãn chữ, số liệu; Barlow Semi Condensed – nội dung; Saira Stencil One – huy hiệu, chữ lớn màn đăng nhập. Đều nhúng sẵn, hỗ trợ đủ dấu tiếng Việt |
| Nút (`NutLenh`) | Vát góc; `chinh` vàng đặc có sọc nhỏ, `phu` viền, `nguy` đỏ, `ma` trong suốt. Hiệu ứng chuyển màu 160 ms khi rê chuột |
| Trạng thái | Chip vát góc: HT (đặc rêu), CHT (cam), KTH (đỏ), — (chưa cập nhật) |
| Số liệu | Thẻ chỉ số có mã (QS-01…), số lớn đếm dần, thanh đoạn kiểu băng đạn nạp dần |
| Điều hướng | Mã số 01–07 + tên in hoa; khối vàng trượt tới mục chọn. Cột trái tự thu gọn còn dải 84 px (huy hiệu + số thứ tự); lia chuột vào thì trượt mở 268 px đè lên nội dung (300 ms), nội dung tối nhẹ và có bóng đổ; rời chuột hoặc chọn xong thì thu lại |
| Bảng sắp xếp | `tao_bang(..., sap_xep=True)`: tiêu đề `TieuDeSapXep` luôn hiện cặp mũi tên ▲▼ ở mọi cột, cột đang sắp xếp sáng vàng đúng chiều |
| Hiệu ứng | Chuyển trang: hiện dần + vạch quét vàng từ trên xuống; chấm lan tỏa "đang diễn ra"; màn đăng nhập có minh hoạ sổ theo dõi chế độ được đánh dấu dần, chỉ số quân số đếm lên, biểu đồ có mặt 7 ngày; thông báo nổi góc phải |
| Thanh trên | Chế độ đang diễn ra và chế độ tiếp theo (tính từ thời gian biểu), đồng hồ có giây |

Tất cả thành phần vẽ bằng `QPainter`, không ảnh / icon ngoài, nên chạy được trên máy không mạng.
