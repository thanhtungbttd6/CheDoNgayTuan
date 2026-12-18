# Phần mềm quản lý quân số và duy trì chế độ ngày, tuần – cấp Đại đội

Ứng dụng máy tính **chạy hoàn toàn offline trên một máy**, dành cho đại đội: quản lý hồ sơ quân nhân, quân số
có mặt / vắng mặt, kết quả thực hiện **11 chế độ trong ngày** và **3 chế độ trong tuần** của ban chỉ huy và các
trung đội (đại đội nhập thay, không cần máy ở trung đội), rồi **xuất báo cáo Excel / Word** gửi cấp trên.

> Phiên bản **2.0.0a1 – khung giao diện mới**. Từ bản này dự án chuyển sang Python, bỏ đồng bộ LAN 3 cấp
> (bản C#/.NET cũ vẫn còn trong lịch sử git, trước commit chuyển hướng).

![Bảng chỉ huy](docs/anh/01-tong-quan.png)

## Chức năng

| Phân hệ | Nội dung |
|---|---|
| 01 Tổng quan | Quân số / có mặt / vắng / tỷ lệ hoàn thành chế độ; thời gian biểu 11 chế độ trong ngày với vạch giờ hiện tại; quân số từng đơn vị; nhắc việc; chế độ tuần |
| 02 Quân nhân | Danh sách theo BCH / trung đội, tìm kiếm, thêm / sửa hồ sơ |
| 03 Quân số | Bảng quân số theo đơn vị và lý do vắng, ghi vắng mặt, đánh dấu đã về |
| 04 Chế độ ngày | Ma trận 11 chế độ × đơn vị; bấm ô để đổi kết quả; ghi quân số tham gia, nội dung cần khắc phục |
| 05 Chế độ tuần | 3 chế độ trong tuần × đơn vị; lịch sử 8 tuần |
| 06 Báo cáo | 4 mẫu tạm thời (quân số, chế độ ngày, chế độ tuần, danh sách quân nhân) theo kỳ ngày / tuần / tháng → Excel, Word |
| 07 Danh mục | Tên đơn vị, trung đội, thời gian biểu từng chế độ (nhiều khung giờ), sao lưu dữ liệu, đổi mật khẩu |

Ảnh các màn hình: [docs/anh](docs/anh).

## Chạy thử

```powershell
./scripts/chay.ps1 -DuLieuMau     # Windows: tạo .venv, cài gói, nạp dữ liệu mẫu (tài khoản chihuy / 123456)
```

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python -m chedongaytuan --du-lieu-mau
python -m pytest -q
QT_QPA_PLATFORM=offscreen python scripts/chup_giao_dien.py anh-giao-dien   # chụp ảnh mọi màn hình
```

Lần đầu chạy không có dữ liệu mẫu, màn hình đăng nhập chuyển thành **thiết lập lần đầu** (tên đại đội,
cấp trên, tài khoản chỉ huy).

## Đóng gói cho máy không có mạng

`./scripts/dong_goi.ps1` (chạy trên một máy Windows có mạng) tạo thư mục `dist\CheDoNgayTuan` chứa file
`CheDoNgayTuan.exe` và mọi thư viện. Chép cả thư mục sang USB là chạy được; dữ liệu nằm ở `du-lieu\` ngay
cạnh file chạy. Yêu cầu Windows 10 trở lên (64-bit).

## Công nghệ

Python 3.11+, PySide6 (Qt 6), SQLite (thư viện chuẩn), openpyxl, python-docx. Phông chữ nhúng
Chakra Petch, Barlow Semi Condensed, Saira Stencil One (giấy phép SIL OFL, trong `chedongaytuan/tai_nguyen/phong_chu`).
Không có thành phần nào kết nối mạng.

Tài liệu: [yêu cầu](docs/01-phan-tich-yeu-cau.md) · [kiến trúc & thiết kế giao diện](docs/02-kien-truc-va-giao-dien.md) ·
[kế hoạch](docs/03-ke-hoach.md).
