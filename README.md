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
| Cài đặt | Đơn vị trực thuộc, người ký và nơi nhận báo cáo, sao lưu, đổi mật khẩu, bật tắt âm thanh |
| Thông báo | Lời chào kèm việc cần nhắc khi đăng nhập; cảnh báo khi chưa chốt mà thoát, chốt lại, ghi vắng trùng ngày, xoá; báo lỗi rõ ràng; có âm thanh |

Ảnh các màn hình: [docs/anh](docs/anh).

## Cấu trúc thư mục

```
CheDoNgayTuan/
├── chedongaytuan/          mã nguồn (gói Python)
│   ├── nghiep_vu/          danh mục, thống kê quân số (thuần Python)
│   ├── du_lieu/            CSDL SQLite, kho truy vấn, dữ liệu mẫu
│   ├── bao_cao/            mẫu báo cáo, xuất Excel / Word
│   ├── giao_dien/          giao diện PySide6 (chủ đề, thành phần, màn hình)
│   ├── cong_cu/            công cụ phát triển (chụp ảnh, đóng gói, cấp key, tạo âm thanh)
│   └── tai_nguyen/         phông chữ, biểu tượng, âm thanh nhúng
├── tests/                  kiểm thử pytest
├── cai-dat/                kịch bản bộ cài Inno Setup, bản dịch tiếng Việt
├── dong-goi.bat            bấm đúp để tạo bộ cài gửi khách
├── cap-license.bat         bấm đúp để tạo key cho máy khách
├── chay.bat                bấm đúp để chạy thử từ mã nguồn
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

## Tạo bộ cài gửi khách và cấp key

Làm trên máy Windows của người cung cấp phần mềm (cần Python 3.12–3.14, bản 64-bit).

1. **Bấm đúp `dong-goi.bat`.** Lần đầu máy tự tải thư viện; nếu chưa có Inno Setup thì bấm Enter để cài luôn. Kết quả là
   `dong-goi/CaiDat-QuanLyCheDoNgayTuan-<phiên bản>.exe`, gửi khách đúng một tệp này.
2. Khách cài và mở phần mềm, màn hình kích hoạt hiện **mã máy (UUID)**. Khách gửi mã đó lại.
3. **Bấm đúp `cap-license.bat`**, dán mã máy, bấm Tạo key rồi gửi key cho khách. Mỗi key chỉ dùng cho một máy, không cần
   mạng, không hết hạn.

> **Giữ kỹ khoá bí mật.** Lần đầu chạy, máy sinh khoá bí mật ở `%LOCALAPPDATA%\QuanLyCheDoNgayTuan-CapLicense`, cùng sổ
> `da-cap.csv` ghi các key đã cấp. Hãy chép thư mục này ra USB. Mất khoá thì không cấp thêm được key cho các bản đã gửi;
> đóng gói trên máy khác thì phải chép thư mục này sang trước, nếu không các key cũ sẽ không dùng được với bản mới.

Bộ cài không cần quyền quản trị. Dữ liệu trên máy khách nằm ở `%LOCALAPPDATA%\QuanLyCheDoNgayTuan`, cài bản mới hay gỡ phần
mềm không mất dữ liệu. Bộ cài chưa có chữ ký số nên Windows có thể hiện "Windows protected your PC": bấm "More info" →
"Run anyway".

**Bản demo** (giải nén là chạy, có dữ liệu mẫu, **không hỏi key** nên chỉ để xem thử): workflow `dong-goi-demo` trên GitHub,
hoặc `python -m chedongaytuan.cong_cu.dong_goi_demo` → `dong-goi/CheDoNgayTuan-Demo-<ngày>.zip`.

## Công nghệ

Python 3.11+, PySide6-Essentials (Qt 6), SQLite (thư viện chuẩn), openpyxl, python-docx. Phông chữ nhúng
Be Vietnam Pro, Source Serif 4, Tinos (giấy phép SIL OFL, trong `chedongaytuan/tai_nguyen/phong_chu`).
Không có thành phần nào kết nối mạng.

Tài liệu: [yêu cầu](docs/01-phan-tich-yeu-cau.md) · [kiến trúc & thiết kế giao diện](docs/02-kien-truc-va-giao-dien.md) ·
[kế hoạch](docs/03-ke-hoach.md).
