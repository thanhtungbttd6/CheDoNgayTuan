# 03. Giao thức đồng bộ LAN (phiên bản giao thức 1)

## 1. Nguyên tắc

1. **Một nơi ghi cho mỗi bản ghi** (đơn vị sở hữu) → không cần giải quyết xung đột; phiên bản lớn hơn thắng.
2. **Cấp dưới chủ động**: chỉ máy cấp dưới mở kết nối tới cấp trên. Một lượt trao đổi = gửi lên + nhận xuống.
3. **Lũy đẳng**: nhận lại một thay đổi đã có (cùng hoặc thấp hơn phiên bản) thì bỏ qua → mất mạng giữa chừng, gửi lại là an toàn.
4. **Nhật ký thay đổi là hàng đợi**: mỗi máy có bảng `NhatKyThayDoi` với `SoThuTu` tăng dần; con trỏ đồng bộ là số thứ tự.

## 2. Nhật ký thay đổi

Mỗi lần `SaveChanges` thêm / sửa / xoá một `ThucTheDongBo`, `AppDbContext` ghi một dòng `BanGhiThayDoi`:
`SoThuTu, LoaiThucThe, ThucTheId, DonViSoHuuId, PhamViNhanId, PhienBan, DaXoa, DuLieuJson (toàn bộ bản ghi), MayNguon, CapNhatBoi, CapNhatLucUtc`.

Thay đổi nhận từ máy khác cũng được ghi vào nhật ký của máy nhận (giữ nguyên phiên bản, máy nguồn)
để **chuyển tiếp** tiếp lên / xuống tầng kế tiếp.

## 3. Chọn dữ liệu gửi

Gọi máy hiện tại là `M`, đơn vị của nó là `D`.

- **Gửi lên** (M → cấp trên): dòng nhật ký có `DonViSoHuuId ∈ {D và mọi cấp dưới của D}`.
- **Gửi xuống** (cấp trên `P` → cấp dưới trực tiếp `C`): dòng có `DonViSoHuuId ∈ {P và mọi cấp trên của P}`
  **và** (`PhamViNhanId` rỗng **hoặc** `PhamViNhanId ∈ {C và cấp dưới của C}`).

Vì dữ liệu cấp dưới không bao giờ đi xuống và dữ liệu cấp trên không bao giờ đi lên, không có vòng lặp.

## 4. Gói tin

Giao thức HTTP trong LAN, nội dung nhị phân đã mã hoá.

| Phương thức | Đường dẫn | Nội dung |
|---|---|---|
| `POST` | `/cdnt/v1/dong-bo` | thân = `MaHoa(YeuCauDongBo)` → trả về `MaHoa(PhanHoiDongBo)` |
| `GET` | `/cdnt/v1/kiem-tra` | trả về `CDNT/1` (kiểm tra kết nối, không lộ dữ liệu) |

```text
YeuCauDongBo  { PhienBanGiaoThuc, MaYeuCau, MaMay, DonViId, ThoiDiemUtc, GuiLen[ThayDoi], ConTroNhanXuong }
PhanHoiDongBo { PhienBanGiaoThuc, MaYeuCau, MaMayChu, DonViId, SoDaApDung, TuChoi[],
                GuiXuong[ThayDoi], ConTroNhanXuongMoi, ConDuLieu }
ThayDoi       { LoaiThucThe, ThucTheId, DonViSoHuuId, PhamViNhanId, PhienBan, DaXoa,
                DuLieuJson, MayNguon, CapNhatBoi, CapNhatLucUtc }
```

Mã hoá (`MaHoaGoiTin`):
`[1 byte phiên bản=1][12 byte nonce][16 byte tag][ciphertext]`, AES-256-GCM, AAD = `"CDNT/1"`,
khoá = HKDF-SHA256(khoá chung Tiểu đoàn, info = `"CheDoNgayTuan/dong-bo/v1"`).

## 5. Một phiên đồng bộ (máy khách)

```mermaid
sequenceDiagram
    participant C as Máy cấp dưới
    participant P as Máy cấp trên
    loop đến khi cả hai chiều hết dữ liệu
        C->>C: Lấy lô thay đổi gửi lên sau ConTroGuiLen (tối đa KichThuocLo dòng)
        C->>P: YeuCauDongBo (GuiLen, ConTroNhanXuong)
        P->>P: Kiểm tra: phiên bản giao thức, lệch giờ, C là cấp dưới trực tiếp
        P->>P: Áp dụng GuiLen (chỉ chủ sở hữu thuộc nhánh C)
        P->>P: Lấy lô gửi xuống sau ConTroNhanXuong
        P-->>C: PhanHoiDongBo (GuiXuong, ConTroNhanXuongMoi, ConDuLieu)
        C->>C: Kiểm tra MaYeuCau, DonViId cấp trên; áp dụng GuiXuong (chỉ chủ sở hữu là cấp trên)
        C->>C: Lưu ConTroGuiLen, ConTroNhanXuong
    end
```

Con trỏ được lưu ở **máy cấp dưới** (bảng `TrangThaiDongBos`) → máy cấp trên không phải nhớ trạng thái từng cấp dưới.
Nếu phản hồi bị mất, máy cấp dưới gửi lại cùng lô ở lần sau; cấp trên bỏ qua bản đã có.

## 6. Áp dụng một thay đổi

1. Loại dữ liệu phải có trong `DanhSachThucTheDongBo`.
2. Chủ sở hữu phải được phép theo chiều (mục 3). Sai → đưa vào `TuChoi`.
3. JSON phải khớp phần đầu (Id, chủ sở hữu, phiên bản).
4. Đã có bản ghi với `PhienBan ≥` phiên bản nhận → bỏ qua.
5. Không cho đổi chủ sở hữu sang đơn vị bên gửi không có quyền.
6. Ghi (thêm / cập nhật) trong một giao dịch, sinh dòng nhật ký để chuyển tiếp.

## 7. Giới hạn hiện tại

- 1 máy / đơn vị. Hai máy cùng đơn vị cùng sửa một bản ghi sẽ ra hai bản cùng phiên bản (cần thêm mã máy vào so sánh, hoặc khoá ghi).
- Điều chuyển quân nhân sang đơn vị khác nhánh: cần quy trình "chuyển đi / chuyển đến" tạo bản ghi mới ở đơn vị nhận (kế hoạch giai đoạn 2).
- Gửi toàn bộ các phiên bản trung gian trong nhật ký (chưa nén chỉ giữ bản mới nhất).
- Kiểm tra lệch giờ mặc định ±48 giờ (`DoLechGioToiDa`), dùng để giảm rủi ro phát lại gói cũ; giao thức vẫn an toàn khi phát lại nhờ tính lũy đẳng.
- Chưa tự dò máy cấp trên (UDP broadcast) – địa chỉ cấu hình tay.
