# 02. Kiến trúc

## 1. Lựa chọn công nghệ

| Thành phần | Chọn | Lý do |
|---|---|---|
| Ngôn ngữ / nền tảng | C# / .NET 10 LTS | Được hỗ trợ đến 11/2028 (.NET 8 đã hết hỗ trợ 11/2026), chạy tốt trên Windows, đóng gói self-contained (không cần cài runtime) |
| Giao diện | WPF + MVVM (CommunityToolkit.Mvvm) | Ứng dụng desktop Windows ổn định, không phụ thuộc trình duyệt / Internet |
| CSDL | SQLite qua EF Core 10 | Một file / máy, không cần cài máy chủ CSDL, có migration |
| Đồng bộ | HTTP trong LAN (Kestrel nhúng) + AES-256-GCM | Có sẵn trong .NET, dễ đi qua firewall nội bộ, dễ thay kênh |
| Kiểm thử | xUnit | |

Không dùng gói nào cần Internet lúc chạy. Gói NuGet chỉ tải ở máy lập trình khi build.

## 2. Phân lớp

```mermaid
flowchart TB
    App["CheDoNgayTuan.App (WPF)<br/>Views · ViewModels · DichVuDongBoNen"]
    Sync["CheDoNgayTuan.Sync<br/>BoMayDongBo · MayChuDongBo · MayKhachDongBo<br/>KenhHttpLan · MayChuHttpLan · MaHoaGoiTin · BaoVeMangNoiBo"]
    Data["CheDoNgayTuan.Data<br/>AppDbContext · BanGhiThayDoi · Migrations · DichVu*"]
    Core["CheDoNgayTuan.Core<br/>DomainModel · PhanQuyen · ThongKeQuanSo · NhacViec · CayDonVi"]
    App --> Sync --> Data --> Core
```

- **Core**: thuần logic, không I/O → test nhanh, dùng lại được cho bản web sau này.
- **Data**: lưu trữ; `AppDbContext.SaveChanges` tự tăng phiên bản, đổi xoá thành xoá mềm và ghi nhật ký thay đổi.
- **Sync**: không biết gì về giao diện; kênh truyền là interface `IKenhDongBo`.
- **App**: chỉ giao diện + điều phối.

## 3. Mô hình triển khai

```mermaid
flowchart BT
    B1["Trung đội 1<br/>SQLite"] -->|"đồng bộ (chủ động)"| DD1
    B2["Trung đội 2<br/>SQLite"] --> DD1
    B3["Trung đội 3<br/>SQLite"] --> DD2
    DD1["Đại đội 1<br/>SQLite + máy chủ :5300"] --> TD
    DD2["Đại đội 2<br/>SQLite + máy chủ :5300"] --> TD
    TD["Tiểu đoàn 1<br/>SQLite + máy chủ :5300<br/>(có toàn bộ dữ liệu)"]
```

- Mỗi máy làm việc độc lập trên CSDL của mình → mất kết nối không ảnh hưởng nhập liệu.
- Máy cấp dưới gọi lên máy cấp trên theo chu kỳ (mặc định 60 giây) hoặc khi bấm "Đồng bộ ngay".
- Tiểu đoàn có bản sao toàn bộ dữ liệu của các cấp dưới → xem, tổng hợp, báo cáo tại chỗ.
- Đại đội có dữ liệu của mình + các Trung đội trực thuộc.

## 4. Mô hình dữ liệu

```mermaid
erDiagram
    DonVi ||--o{ DonVi : "cấp dưới"
    DonVi ||--o{ QuanNhan : "quản lý"
    QuanNhan ||--o{ VangMat : ""
    QuanNhan ||--o{ BienDongQuanSo : ""
    DonVi ||--o{ XacNhanQuanSo : "chốt ngày"
    CheDoMau ||--o{ KetQuaCheDo : ""
    DonVi ||--o{ KetQuaCheDo : ""
    DonVi ||--o{ NhiemVu : "giao / nhận"
    NhiemVu ||--o{ TienDoNhiemVu : ""
```

Trường chung của mọi bản ghi đồng bộ (`ThucTheDongBo`):

| Trường | Ý nghĩa |
|---|---|
| `Id` (Guid) | Sinh tại máy tạo, duy nhất toàn hệ thống – không cần máy chủ cấp số |
| `DonViSoHuuId` | Đơn vị duy nhất được sửa bản ghi |
| `PhienBan` | Tăng 1 mỗi lần sửa |
| `CapNhatLucUtc`, `CapNhatBoi` | Ai sửa, lúc nào |
| `DaXoa` | Xoá mềm |

Ai sở hữu gì:

| Bản ghi | Đơn vị sở hữu | Đi xuống tới |
|---|---|---|
| `DonVi` (cây đơn vị) | Tiểu đoàn (gốc) | Mọi máy |
| `CheDoMau` (danh mục chế độ) | Đơn vị lập (thường Tiểu đoàn) | Mọi cấp dưới |
| `QuanNhan`, `VangMat`, `BienDongQuanSo` | Đơn vị quản lý quân nhân | – (chỉ đi lên) |
| `KetQuaCheDo`, `XacNhanQuanSo` | Đơn vị thực hiện | – |
| `NhiemVu` | Đơn vị giao | Chỉ nhánh của đơn vị nhận |
| `TienDoNhiemVu` | Đơn vị nhận | – |
| `NguoiDung` | (không đồng bộ, chỉ cục bộ) | – |

## 5. Bảo mật

1. **Không Internet**: không có mã nào gọi ra ngoài; `BaoVeMangNoiBo` chặn cả chiều gửi lẫn chiều nhận với IP ngoài dải nội bộ;
   `HttpClient` tắt proxy hệ thống và chuyển hướng.
2. **Mã hoá gói tin**: AES-256-GCM, khoá dẫn xuất HKDF từ khoá chung Tiểu đoàn. Sai khoá / bị sửa → từ chối.
3. **Kiểm tra quyền khi đồng bộ**: máy chủ chỉ nhận dữ liệu có chủ sở hữu thuộc nhánh của bên gửi, bên gửi phải là
   cấp dưới trực tiếp; máy khách chỉ nhận dữ liệu do cấp trên sở hữu. Một máy Trung đội bị chiếm không thể ghi đè dữ liệu đơn vị khác.
4. **Mật khẩu**: PBKDF2-SHA256 210.000 vòng; bắt đổi mật khẩu lần đầu.
5. **Chưa có (kế hoạch)**: mã hoá file CSDL (SQLCipher hoặc BitLocker theo quy định đơn vị), khoá tài khoản khi nhập sai nhiều lần,
   sao lưu / khôi phục, đổi khoá đồng bộ định kỳ.

## 6. Điểm mở rộng

| Nhu cầu | Cách làm |
|---|---|
| Kênh USB / thư mục chia sẻ | Cài đặt `IKenhDongBo` ghi / đọc file gói tin đã mã hoá |
| Thêm cấp Trung đoàn, Sư đoàn | Thêm giá trị `CapDonVi`; máy Tiểu đoàn bật `DiaChiCapTren` trỏ lên Trung đoàn |
| Bản web nội bộ | Thêm endpoint chỉ đọc vào `MayChuHttpLan` ở máy Tiểu đoàn, dùng lại Core / Data |
| Chuẩn Đề án 33 | Bộ chuyển đổi xuất / nhập đọc từ CSDL Tiểu đoàn |
