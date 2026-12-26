# Phần mềm quản lý quân số và chế độ – cấp Đại đội

Ứng dụng máy tính **chạy hoàn toàn offline trên một máy**, dành cho đại đội. Trọng tâm là **quân số**: ai có mặt,
ai vắng, vì sao, chốt mỗi ngày. Chế độ chỉ cần **một nhận xét chung mỗi ngày**. Tất cả đưa vào **báo cáo Word / Excel**
gửi cấp trên.

![Quân số](docs/anh/01-quan-so.png)

## Chức năng

| Mục | Nội dung |
|---|---|
| Quân số | Tổng, có mặt, vắng của từng đơn vị kèm lý do; ghi người vắng, đánh dấu đã về; nhận xét chung về chế độ trong ngày (Tốt / Có tồn tại), tự lưu; chốt ngày, xem lại các ngày đã chốt; xuất báo cáo ngày bằng một nút |
| Quân nhân | Danh sách theo đơn vị, tìm kiếm, sắp xếp theo cột; bấm một dòng để xem hoặc sửa hồ sơ |
| Báo cáo | 4 mẫu: quân số (kèm nhận xét chế độ), tổng hợp tuần / tháng, trích ngang quân nhân, cơ cấu quân nhân. Thể thức văn bản hành chính, Times New Roman 14; xem trước rồi xuất Word hoặc Excel |
| Cài đặt | Đơn vị trực thuộc, người ký và nơi nhận báo cáo, sao lưu, đổi mật khẩu |

Ảnh các màn hình: [docs/anh](docs/anh).

## Cấu trúc thư mục

```
CheDoNgayTuan/
├── chedongaytuan/          mã nguồn (gói Python)
│   ├── nghiep_vu/          danh mục, thống kê quân số (thuần Python)
│   ├── du_lieu/            CSDL SQLite, kho truy vấn, dữ liệu mẫu
│   ├── bao_cao/            mẫu báo cáo, xuất Excel / Word
│   ├── giao_dien/          giao diện PySide6 (chủ đề, thành phần, màn hình)
│   ├── cong_cu/            công cụ phát triển (chụp ảnh giao diện)
│   └── tai_nguyen/         phông chữ, biểu tượng nhúng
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
Be Vietnam Pro, Source Serif 4, Tinos (giấy phép SIL OFL, trong `chedongaytuan/tai_nguyen/phong_chu`).
Không có thành phần nào kết nối mạng.

Tài liệu: [yêu cầu](docs/01-phan-tich-yeu-cau.md) · [kiến trúc & thiết kế giao diện](docs/02-kien-truc-va-giao-dien.md) ·
[kế hoạch](docs/03-ke-hoach.md).
