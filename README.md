# Phần mềm quản lý quân số và duy trì chế độ ngày, tuần

Ứng dụng Windows chạy **hoàn toàn offline**, đồng bộ dữ liệu giữa các máy **qua mạng LAN nội bộ**,
phục vụ quản lý quân số, theo dõi chế độ ngày / tuần, giao việc và thống kê tại đơn vị cơ sở.

> Phiên bản hiện tại: **0.1.0 – nền tảng** (3 cấp Trung đội → Đại đội → Tiểu đoàn).
> Kế hoạch chi tiết: [docs/04-ke-hoach-phien-ban-1.md](docs/04-ke-hoach-phien-ban-1.md).

## Đã có trong bản này

| Nhóm | Nội dung |
|---|---|
| Quân nhân & quân số | Hồ sơ quân nhân (họ tên, cấp bậc, chức vụ, đơn vị, đối tượng), ghi vắng mặt theo lý do, chốt quân số hằng ngày, thống kê có mặt / vắng theo từng cấp |
| Chế độ ngày, tuần | Danh mục 15 chế độ mặc định (thể dục sáng, đọc báo nghe tin, học tập, kiểm tra nội vụ, chào cờ, thông báo chính trị, duyệt đội ngũ, sinh hoạt đơn vị, ngày kỹ thuật…), cập nhật kết quả từng nội dung, chỉ huy xác nhận |
| Giao việc | Cấp trên giao nhiệm vụ cho cấp dưới, cấp dưới báo cáo tiến độ, cảnh báo quá hạn |
| Nhắc việc | Sắp đến giờ chế độ, chưa cập nhật kết quả, chưa chốt quân số, nhiệm vụ sắp đến hạn / quá hạn, biến động chưa xác minh |
| Phân quyền | 4 vai trò: Người xem, Cán bộ quản lý, Chỉ huy, Quản trị. Xem đơn vị mình + cấp dưới; chỉ ghi dữ liệu đơn vị mình |
| Lịch sử | Mọi thay đổi được ghi nhật ký (ai, lúc nào, phiên bản) – xem ở màn hình "Đồng bộ & lịch sử" |
| Đồng bộ LAN | Cấp dưới tự đồng bộ lên cấp trên theo chu kỳ; mã hoá AES-256-GCM; chặn mọi địa chỉ ngoài mạng nội bộ |
| Giả lập | Chạy thử 7 máy 3 cấp trên **một máy** không cần mạng LAN |

## Kiến trúc tóm tắt

```
 [Máy Tiểu đoàn]  ← máy chủ đồng bộ (Kestrel nhúng, cổng 5300)
       ▲  HTTP nội bộ, mã hoá AES-GCM
 [Máy Đại đội 1] [Máy Đại đội 2] …   ← vừa là máy khách (lên Tiểu đoàn), vừa là máy chủ (cho Trung đội)
       ▲
 [Máy Trung đội 1] [Máy Trung đội 2] …
```

- Mỗi máy có CSDL SQLite riêng → mất mạng vẫn làm việc bình thường, có mạng lại thì đồng bộ tiếp.
- Mỗi bản ghi chỉ do **một đơn vị** được sửa (đơn vị sở hữu) → không xung đột dữ liệu.
- Chi tiết: [docs/02-kien-truc.md](docs/02-kien-truc.md), [docs/03-giao-thuc-dong-bo.md](docs/03-giao-thuc-dong-bo.md).

## Chuẩn bị môi trường lập trình (máy có Internet)

1. Windows 10/11 x64.
2. [.NET 10 SDK](https://dotnet.microsoft.com/download/dotnet/10.0) (10.0.100 trở lên) **hoặc** Visual Studio 2026
   với workload ".NET desktop development".
3. Git.
4. (Tuỳ chọn) VS Code + C# Dev Kit, hoặc JetBrains Rider.

```powershell
git clone https://github.com/thanhtungbttd6/CheDoNgayTuan.git
cd CheDoNgayTuan
git checkout claude/project-thread-vi57iw   # nhánh nền tảng (trước khi gộp vào nhánh chính)
dotnet tool restore        # công cụ dotnet-ef cho migration
dotnet build               # tải gói NuGet lần đầu (cần Internet ở máy lập trình)
dotnet test                # 27 test: phân quyền, thống kê, nhắc việc, đồng bộ 3 cấp, mã hoá, chặn IP ngoài
```

Mở `CheDoNgayTuan.sln` bằng Visual Studio, đặt `CheDoNgayTuan.App` làm Startup Project, nhấn F5.

## Chạy thử lần đầu (một máy, không cần mạng)

1. `dotnet run --project src/CheDoNgayTuan.App`
2. Lần đầu, ứng dụng tự tạo CSDL ở `src/CheDoNgayTuan.App/bin/Debug/net10.0-windows/data/`,
   nạp cấu trúc mẫu (1 Tiểu đoàn, 3 Đại đội, 9 Trung đội) và danh mục chế độ.
3. Đăng nhập: **`quantri` / `Doimatkhau@1`** → hệ thống bắt đổi mật khẩu ngay.
4. Mặc định máy đóng vai **Tiểu đoàn 1**. Đổi vai trò máy bằng cách tạo `appsettings.Local.json`
   cạnh file `.exe` (mẫu trong [samples/cau-hinh-may/](samples/cau-hinh-may/)).

## Giả lập mạng LAN 3 cấp trên một máy

Do môi trường lập trình không có LAN, bộ giả lập dựng 7 "máy" (1 Tiểu đoàn, 2 Đại đội, 4 Trung đội),
mỗi máy một CSDL + máy chủ HTTP riêng trên `127.0.0.1:5301-5303`, chạy **đúng mã đồng bộ thật**:

```powershell
./scripts/gia-lap-lan.ps1              # hoặc: dotnet run --project tools/CheDoNgayTuan.LanSimulator
./scripts/gia-lap-lan.ps1 -GiuMayChu   # giữ máy chủ chạy để nối thử ứng dụng WPF vào
```

Kết quả mẫu:

```
== Bảng quân số tại máy Tiểu đoàn ==
  Tiểu đoàn 1    tổng  111 | có mặt   96 | vắng  15
  Đại đội 1      tổng   52 | có mặt   43 | vắng   9
  ...
Tiến độ nhiệm vụ Tiểu đoàn nhận được: 60% – Đã xong nội vụ, đang vệ sinh doanh trại
```

Khi có LAN thật: chỉ cần đổi `DiaChiCapTren` / `DiaChiLangNghe` từ `127.0.0.1` sang IP máy trong mạng nội bộ.

## Cấu hình từng máy khi triển khai

`appsettings.json` (đi kèm) + `appsettings.Local.json` (riêng mỗi máy, **không** đưa lên git):

| Khoá | Ý nghĩa |
|---|---|
| `Nut:MaMay` | Mã máy duy nhất, ví dụ `DD1-MAY01` |
| `Nut:DonViId` | Id đơn vị trong file cấu trúc `cau-truc-don-vi.json` |
| `Nut:KhoaBiMat` | Khoá chung toàn Tiểu đoàn, sinh bằng `scripts/sinh-khoa.ps1` |
| `Nut:DiaChiCapTren` | `http://<IP máy cấp trên>:5300`; bỏ trống ở máy Tiểu đoàn |
| `Nut:BatMayChu` | `true` ở máy Tiểu đoàn và Đại đội |
| `Nut:DiaChiLangNghe` / `CongLangNghe` | IP card mạng LAN và cổng (mặc định 5300). Mở cổng này trên Windows Firewall cho dải nội bộ |
| `Nut:ChuKyDongBoGiay` | Chu kỳ tự đồng bộ (giây), 0 = chỉ bấm tay |

Thứ tự triển khai: lập `cau-truc-don-vi.json` (Id cố định cho mọi đơn vị) → sinh khoá → đóng gói →
chép USB → cấu hình từng máy → khởi động máy Tiểu đoàn trước, rồi Đại đội, rồi Trung đội.

## Đóng gói cài đặt offline

```powershell
./scripts/dong-goi-offline.ps1
```

Tạo `publish/CheDoNgayTuan-win-x64/` chứa một file `CheDoNgayTuan.exe` **self-contained**
(máy đích không cần cài .NET, không cần Internet). Chép cả thư mục sang máy đích bằng USB.

## Cấu trúc thư mục

```
CheDoNgayTuan.sln
├─ src/
│  ├─ CheDoNgayTuan.Core/        thực thể, phân quyền, thống kê, nhắc việc (thuần C#)
│  ├─ CheDoNgayTuan.Data/        EF Core + SQLite, nhật ký thay đổi, migration
│  ├─ CheDoNgayTuan.Sync/        đồng bộ LAN, mã hoá, chốt chặn mạng nội bộ
│  └─ CheDoNgayTuan.App/         giao diện WPF
├─ tools/CheDoNgayTuan.LanSimulator/   giả lập LAN 3 cấp
├─ tests/                        xUnit
├─ samples/                      cấu trúc đơn vị mẫu, cấu hình mẫu từng máy
├─ scripts/                      build, giả lập, đóng gói, sinh khoá
└─ docs/                         phân tích yêu cầu, kiến trúc, giao thức, kế hoạch
```

## Tài liệu

1. [Phân tích yêu cầu](docs/01-phan-tich-yeu-cau.md)
2. [Kiến trúc](docs/02-kien-truc.md)
3. [Giao thức đồng bộ LAN](docs/03-giao-thuc-dong-bo.md)
4. [Kế hoạch phiên bản 1](docs/04-ke-hoach-phien-ban-1.md)
5. [Hướng dẫn cho Claude Code / lập trình viên](CLAUDE.md)
