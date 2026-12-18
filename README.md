# Phần mềm quản lý quân số và duy trì chế độ ngày, tuần – cấp Đại đội

Ứng dụng máy tính **chạy hoàn toàn offline trên một máy**, dành cho đại đội: quản lý hồ sơ quân nhân, quân số
có mặt / vắng mặt, kết quả thực hiện **11 chế độ trong ngày** và **3 chế độ trong tuần** của ban chỉ huy và các
trung đội (đại đội nhập thay, không cần máy ở trung đội), rồi **xuất báo cáo Excel / Word** gửi cấp trên.

> Phiên bản **2.0.0a1 – khung giao diện mới**. Từ bản này dự án chuyển sang Python, bỏ đồng bộ LAN 3 cấp
> (bản C#/.NET cũ chỉ còn trong lịch sử git).

![Bảng chỉ huy](docs/anh/01-tong-quan.png)

## Chức năng

| Phân hệ | Nội dung |
|---|---|
| 01 Tổng quan | Quân số / có mặt / vắng / tỷ lệ hoàn thành chế độ; thời gian biểu 11 chế độ trong ngày với vạch giờ hiện tại; quân số từng đơn vị; nhắc việc; chế độ tuần |
| 02 Quân nhân | Danh sách theo đơn vị, tìm kiếm, sắp xếp theo cột (mũi tên ▲▼ luôn hiện), thêm / sửa hồ sơ; chức vụ ghi tắt (ct, bt, at, cs…), đơn vị ghi nhỏ trước lớn sau (a1 b2) |
| 03 Quân số | Bảng quân số theo đơn vị và lý do vắng, ghi vắng mặt, đánh dấu đã về; **chốt quân số ngày** và sổ các ngày đã chốt để tra cứu lại |
| 04 Chế độ ngày | Ma trận 11 chế độ (theo Điều lệnh, giờ theo thời gian biểu mùa đang áp dụng) × đơn vị; chế độ đại đội không thực hiện (treo quốc kỳ) để sọc mờ; bấm ô để đổi kết quả; ghi quân số tham gia, nội dung cần khắc phục |
| 05 Chế độ tuần | 3 chế độ trong tuần × đơn vị; lịch sử 8 tuần |
| 06 Báo cáo | 6 mẫu (quân số, chế độ ngày, chế độ tuần, tổng hợp tuần / tháng, trích ngang quân nhân, cơ cấu quân nhân) theo kỳ ngày / tuần / tháng; thể thức văn bản hành chính, Times New Roman 14, bảng tô màu, biểu đồ; xem trước dạng trang giấy → Excel, Word |
| 07 Danh mục | Tên đơn vị, trung đội / tiểu đội trực thuộc, thời gian biểu từng chế độ theo **mùa nóng / mùa lạnh** (nhiều khung giờ), chọn mùa đang áp dụng, đánh dấu chế độ đại đội không thực hiện, sao lưu dữ liệu, đổi mật khẩu |

Ảnh các màn hình: [docs/anh](docs/anh).

## Cấu trúc thư mục

```
CheDoNgayTuan/
├── chedongaytuan/          mã nguồn (gói Python)
│   ├── nghiep_vu/          danh mục, 11 + 3 chế độ, thống kê, nhắc việc (thuần Python)
│   ├── du_lieu/            CSDL SQLite, kho truy vấn, dữ liệu mẫu
│   ├── bao_cao/            mẫu báo cáo, xuất Excel / Word
│   ├── giao_dien/          giao diện PySide6 (chủ đề, thành phần, màn hình)
│   ├── cong_cu/            công cụ phát triển (chụp ảnh giao diện)
│   └── tai_nguyen/         phông chữ nhúng
├── tests/                  kiểm thử pytest
├── docs/                   tài liệu, ảnh giao diện
├── requirements.txt        thư viện cần cài
└── du-lieu/                (tự tạo khi chạy, không đưa lên git) CSDL và báo cáo xuất ra
```

## Cài đặt và chạy (Windows, PowerShell, Python 3.11 trở lên)

```powershell
python -m venv .venv                          # 1. tạo môi trường ảo (một lần)
.\.venv\Scripts\Activate.ps1                  # 2. kích hoạt (mỗi lần mở terminal mới)
python -m pip install -r requirements.txt     # 3. cài thư viện (một lần, hoặc khi requirements.txt đổi)

python -m chedongaytuan --du-lieu-mau         # chạy, nạp dữ liệu mẫu nếu CSDL trống (tài khoản chihuy / 123456)
python -m chedongaytuan                       # chạy bình thường
python -m pytest -q                           # chạy kiểm thử
python -m chedongaytuan.cong_cu.chup_giao_dien  # chụp ảnh mọi màn hình vào thư mục anh-giao-dien
```

Nếu PowerShell chặn `Activate.ps1`: chạy `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` một lần.
Trên Linux / macOS: `source .venv/bin/activate`.

Dữ liệu mẫu (tên giả ghép ngẫu nhiên): C bộ (ct, pct, ctv, ctv/p, y tá), 3 trung đội b1–b3 mỗi trung đội 28 người
(1 bt + 3 tiểu đội × 1 at + 8 cs), a.CO60mm và a.ĐL mỗi tiểu đội 6 người (1 kđt + 5 cs) – tổng 101 quân nhân.

Lần đầu chạy không có dữ liệu mẫu, màn hình đăng nhập chuyển thành **thiết lập lần đầu** (tên đại đội,
cấp trên, tài khoản chỉ huy). Muốn làm lại từ đầu: xoá thư mục `du-lieu`.

Đóng gói thành file .exe để triển khai chính thức sẽ làm khi phần mềm hoàn thiện.

**Bản demo gửi khách hàng** (giải nén là chạy, không cần cài Python, tự có dữ liệu mẫu): chạy workflow
`dong-goi-demo` trong tab Actions của GitHub rồi tải file zip, hoặc trên máy Windows:

```bash
python -m pip install -r requirements-dong-goi.txt
python -m chedongaytuan.cong_cu.dong_goi_demo      # → dong-goi/CheDoNgayTuan-Demo-<ngày>.zip
```

## Công nghệ

Python 3.11+, PySide6-Essentials (Qt 6), SQLite (thư viện chuẩn), openpyxl, python-docx. Phông chữ nhúng
Chakra Petch, Barlow Semi Condensed, Saira Stencil One (giấy phép SIL OFL, trong `chedongaytuan/tai_nguyen/phong_chu`).
Không có thành phần nào kết nối mạng.

Tài liệu: [yêu cầu](docs/01-phan-tich-yeu-cau.md) · [kiến trúc & thiết kế giao diện](docs/02-kien-truc-va-giao-dien.md) ·
[kế hoạch](docs/03-ke-hoach.md).
