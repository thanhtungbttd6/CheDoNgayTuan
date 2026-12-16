# CLAUDE.md – Hướng dẫn làm việc với mã nguồn

Tài liệu này dành cho Claude Code (và lập trình viên) khi làm việc trong repository. Đọc hết trước khi sửa mã.

## 1. Dự án là gì

Phần mềm Windows **quản lý quân số và duy trì chế độ ngày, tuần** tại đơn vị cơ sở trong Quân đội:
hồ sơ quân nhân, quân số có mặt / vắng mặt, kết quả thực hiện chế độ ngày / tuần, giao việc từ cấp trên xuống
cấp dưới, nhắc việc, thống kê, báo cáo.

- **Phiên bản 1:** 3 cấp **Trung đội → Đại đội → Tiểu đoàn**. Mỗi đơn vị có một máy (một "nút").
- **Môi trường triển khai:** mạng LAN nội bộ quân sự, **tuyệt đối không có Internet**.
- Yêu cầu gốc của khách hàng: `docs/01-phan-tich-yeu-cau.md`. Kế hoạch: `docs/04-ke-hoach-phien-ban-1.md`.

## 2. RÀNG BUỘC BẮT BUỘC (không được vi phạm)

1. **Không kết nối Internet dưới bất kỳ hình thức nào khi chạy.** Không telemetry, không tự cập nhật,
   không gọi API ngoài, không tải font / ảnh / script từ CDN, không bản đồ trực tuyến, không dịch vụ đám mây.
2. **Mọi kết nối mạng phải đi qua `CheDoNgayTuan.Sync`** và qua chốt `BaoVeMangNoiBo`
   (chỉ IP nội bộ: 10/8, 172.16/12, 192.168/16, 169.254/16, loopback, IPv6 ULA / link-local).
   Không tạo `HttpClient` / socket ở chỗ khác.
3. **Mọi gói tin đồng bộ phải mã hoá** bằng `MaHoaGoiTin` (AES-256-GCM, khoá chung của Tiểu đoàn).
4. **Không thêm gói NuGet** có hành vi gọi ra ngoài (analytics, crash report, license check online...).
   Gói mới phải khai báo phiên bản trong `Directory.Packages.props` và ghi lý do trong PR.
5. **Không đưa dữ liệu thật lên git**: file `*.db`, `appsettings.Local.json`, khoá bí mật, danh sách quân nhân.
   Dữ liệu mẫu chỉ dùng tên giả ("Chiến sĩ B1-01").
6. Giao diện và thông báo cho người dùng viết **tiếng Việt có dấu**.

## 3. Lệnh thường dùng

```powershell
dotnet build CheDoNgayTuan.sln                 # build toàn bộ (WPF chỉ build được trên Windows)
dotnet test CheDoNgayTuan.sln                  # chạy test
dotnet run --project src/CheDoNgayTuan.App     # chạy ứng dụng (Windows)
./scripts/gia-lap-lan.ps1                      # giả lập LAN 3 cấp trên 1 máy (không cần mạng)
./scripts/dong-goi-offline.ps1                 # đóng gói bản self-contained để chép USB

# Migration CSDL (sau khi sửa thực thể / AppDbContext)
dotnet tool restore
dotnet ef migrations add <TenMigration> --project src/CheDoNgayTuan.Data --output-dir Migrations
```

Trên Linux/macOS: chỉ build / test được `Core`, `Data`, `Sync`, test và `LanSimulator`
(`dotnet test tests/CheDoNgayTuan.Sync.Tests`). Project WPF cần Windows (CI GitHub chạy `windows-latest`).

## 4. Cấu trúc giải pháp

| Project | Vai trò | Phụ thuộc |
|---|---|---|
| `src/CheDoNgayTuan.Core` | Thực thể nghiệp vụ, phân quyền, thống kê, nhắc việc, băm mật khẩu. **Thuần C#, không I/O.** | – |
| `src/CheDoNgayTuan.Data` | EF Core + SQLite, nhật ký thay đổi, dịch vụ nạp dữ liệu, khởi tạo. | Core |
| `src/CheDoNgayTuan.Sync` | Lõi đồng bộ, mã hoá, chốt mạng nội bộ, kênh HTTP LAN, máy chủ Kestrel nhúng. | Data |
| `src/CheDoNgayTuan.App` | Ứng dụng WPF (MVVM, CommunityToolkit.Mvvm). | Sync |
| `tools/CheDoNgayTuan.LanSimulator` | Giả lập 7 máy 3 cấp trên loopback để thử đồng bộ không cần LAN. | Sync |
| `tests/*` | xUnit. `Sync.Tests` dựng 4 nút SQLite thật trong thư mục tạm. | |

Chiều phụ thuộc chỉ đi một hướng: `App → Sync → Data → Core`. Không để Core tham chiếu EF / WPF.

## 5. Quy ước đặt tên

- **Miền nghiệp vụ dùng tiếng Việt không dấu, PascalCase**: `DonVi`, `QuanNhan`, `VangMat`, `CheDoMau`,
  `KetQuaCheDo`, `NhiemVu`, `TienDoNhiemVu`, `XacNhanQuanSo`… để khớp thuật ngữ khách hàng.
- Hậu tố kỹ thuật giữ tiếng Anh: `...ViewModel`, `...View`, `...Window`, `...Tests`, `AppDbContext`.
- Bảng thuật ngữ: Trung đội = platoon, Đại đội = company, Tiểu đoàn = battalion, quân số = headcount,
  chế độ ngày/tuần = daily/weekly routine, giao việc = task assignment, đồng bộ = sync, nút/máy = node.
- Namespace kiểu file-scoped. Bật `Nullable`. Hàm async có hậu tố `Async` và nhận `CancellationToken`.

## 6. Mô hình dữ liệu & đồng bộ – quy tắc PHẢI nhớ

- Mọi bản ghi cần đồng bộ kế thừa `ThucTheDongBo` (Id Guid, `DonViSoHuuId`, `PhienBan`, `DaXoa`...).
- **Một bản ghi chỉ có một nơi ghi** = máy của đơn vị sở hữu (`DonViSoHuuId`). Cấp trên chỉ đọc bản sao.
  Vì vậy không có xung đột ghi; bản có `PhienBan` lớn hơn thắng.
  - Cấp trên giao việc → `NhiemVu` do cấp trên sở hữu. Cấp dưới báo tiến độ → `TienDoNhiemVu` riêng do cấp dưới sở hữu.
  - Cần cho cấp trên "sửa" dữ liệu cấp dưới? → tạo **bản ghi mới do cấp trên sở hữu** (ví dụ bản ghi xác nhận),
    không sửa trực tiếp bản ghi của cấp dưới.
- **Không xoá cứng**: `Remove()` được `AppDbContext` tự chuyển thành `DaXoa = true` để lan truyền việc xoá.
- `PhienBan`, `CapNhatLucUtc`, `CapNhatBoi` và **nhật ký thay đổi** (`BanGhiThayDoi`) do `AppDbContext.SaveChanges`
  tự ghi. Không tự gán tay các trường này trong code nghiệp vụ.
- Chiều lên: thay đổi của đơn vị mình + cấp dưới. Chiều xuống: thay đổi do cấp trên sở hữu, lọc theo `PhamViNhanId`.
- Cấp dưới luôn là bên **chủ động** kết nối lên cấp trên (cấp trên không cần biết IP cấp dưới).
- Chi tiết giao thức: `docs/03-giao-thuc-dong-bo.md`.

### Thêm một loại dữ liệu đồng bộ mới

1. Tạo lớp trong `Core/DomainModel` kế thừa `ThucTheDongBo`; nếu chỉ gửi xuống một đơn vị thì override `PhamViNhanId`.
2. Đăng ký tên ổn định trong `DanhSachThucTheDongBo` (**không bao giờ đổi tên đã đăng ký**).
3. Thêm `DbSet` + index trong `AppDbContext`, tạo migration.
4. Viết test trong `tests/CheDoNgayTuan.Sync.Tests` chứng minh bản ghi đi đúng chiều và bị từ chối khi sai chủ sở hữu.

Dữ liệu chỉ lưu cục bộ (không đồng bộ), ví dụ `NguoiDung`: **không** kế thừa `ThucTheDongBo`.

## 7. Giao diện (WPF)

- MVVM: View (`Views/*.xaml`) chỉ binding; logic ở `ViewModels/*` kế thừa `ViewModelCoBan`.
- Mỗi thao tác ghi phải kiểm tra quyền qua `PhanQuyen` (`YeuCauQuyen(...)`) **trước** khi ghi.
- Mở `AppDbContext` ngắn hạn: `await using var db = Phien.TaoDb();` trong từng thao tác.
- Hiển thị enum bằng converter `EnumSangChu` / `HienThi.Chu(...)` (tiếng Việt có dấu).
- Không dùng tài nguyên trực tuyến (font web, ảnh URL). Biểu đồ: dùng thư viện vẽ cục bộ (xem kế hoạch).

## 8. Kiểm thử

- Logic nghiệp vụ mới trong Core → test trong `CheDoNgayTuan.Core.Tests` (không cần CSDL).
- Bất kỳ thay đổi nào ở Data / Sync → chạy `CheDoNgayTuan.Sync.Tests` (dựng 3 cấp thật bằng SQLite tạm).
- Trước khi kết thúc một thay đổi về đồng bộ: chạy thêm `LanSimulator` và xem bảng quân số tại Tiểu đoàn.
- Không tắt / bỏ qua test để cho qua CI.

## 9. Điều chưa làm (đừng giả định đã có)

Xem mục "Chưa làm" trong `docs/04-ke-hoach-phien-ban-1.md`: quản lý tài khoản trên giao diện, xuất báo cáo
Excel/PDF theo biểu mẫu, biểu đồ, đồng bộ qua USB/thư mục chia sẻ, tự dò máy cấp trên (UDP), chuẩn kết nối Đề án 33,
điều chuyển quân nhân giữa hai đơn vị, nhiều máy cho cùng một đơn vị.
