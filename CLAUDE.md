# CLAUDE.md – Hướng dẫn làm việc với mã nguồn

Đọc hết trước khi sửa mã.

## 1. Dự án là gì

Phần mềm **quản lý quân số và duy trì chế độ ngày, tuần cấp Đại đội**, chạy **offline trên một máy**.
Đại đội nhập và tổng hợp luôn dữ liệu của ban chỉ huy và các trung đội; báo cáo lên cấp trên bằng cách
**xuất file Excel / Word**. Không đồng bộ giữa các máy.

- Yêu cầu gốc: `docs/01-phan-tich-yeu-cau.md` (mục 0 ghi rõ phạm vi mới). Kế hoạch: `docs/03-ke-hoach.md`.
- Bản C#/.NET đồng bộ LAN 3 cấp trước đây đã bỏ; chỉ còn trong lịch sử git.

## 2. RÀNG BUỘC BẮT BUỘC

1. **Không kết nối mạng dưới bất kỳ hình thức nào**: không telemetry, không tự cập nhật, không tải font / ảnh /
   script từ Internet, không gọi API. Không dùng `QtNetwork`, `urllib`, `requests`, socket.
2. Mọi tài nguyên (phông chữ, biểu tượng) phải nằm trong `chedongaytuan/tai_nguyen` hoặc vẽ bằng `QPainter`.
3. **Không thêm gói** có hành vi gọi ra ngoài. Gói mới ghim phiên bản trong `requirements.txt`
   và ghi lý do trong PR.
4. **Không đưa dữ liệu thật lên git**: `*.db`, thư mục `du-lieu/`, file báo cáo xuất ra. Dữ liệu mẫu chỉ dùng
   tên giả ("Chiến sĩ B1-01").
5. Giao diện và thông báo viết **tiếng Việt có dấu**.

## 3. Lệnh thường dùng

Luôn làm việc trong môi trường ảo `.venv`, mọi thao tác chạy bằng lệnh `python`:

```bash
python -m venv .venv                              # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m chedongaytuan --du-lieu-mau             # chạy (tài khoản mẫu chihuy / 123456)
python -m pytest -q                               # test (giao diện chạy offscreen)
python -m chedongaytuan.cong_cu.chup_giao_dien    # chụp ảnh mọi màn hình vào anh-giao-dien/
```

Bản cài chính thức (.exe) làm khi phần mềm hoàn thiện. Riêng **bản demo gửi khách** đóng gói bằng
`python -m chedongaytuan.cong_cu.dong_goi_demo` (cần Windows, `requirements-dong-goi.txt`) hoặc workflow
`dong-goi-demo` trên GitHub Actions; bản demo tự nạp dữ liệu mẫu lần đầu và lưu dữ liệu ở `du-lieu/` cạnh file chạy.
Không thêm script .ps1 / .bat.

Dữ liệu mặc định ở `du-lieu/` tại gốc dự án; đặt `CDNT_THU_MUC_DU_LIEU` để dùng thư mục khác.

## 4. Cấu trúc

| Thư mục | Vai trò | Được phụ thuộc vào |
|---|---|---|
| `chedongaytuan/nghiep_vu` | Danh mục, 11 + 3 chế độ mặc định (giờ mùa nóng / mùa lạnh), thống kê quân số, nhắc việc, băm mật khẩu. **Thuần Python, không I/O, không Qt.** | – |
| `chedongaytuan/du_lieu` | SQLite (`csdl.py` lược đồ), `kho.py` mọi truy vấn, `du_lieu_mau.py` | nghiep_vu |
| `chedongaytuan/bao_cao` | Mẫu báo cáo (`mau.py`) → `VanBanBaoCao` (`mo_hinh.py`) → `excel.py` / `word.py` / `html.py` (xem trước). Thể thức hành chính, Times New Roman 14 | du_lieu, nghiep_vu |
| `chedongaytuan/cong_cu` | Công cụ phát triển chạy bằng `python -m` (chụp giao diện) | tất cả |
| `chedongaytuan/giao_dien` | PySide6: `chu_de.py` (màu, phông, QSS), `thanh_phan.py` (thành phần tự vẽ), `man_hinh/*` | tất cả |

Chiều phụ thuộc một hướng: `giao_dien → bao_cao → du_lieu → nghiep_vu`. Giao diện **không viết SQL**, chỉ gọi `Kho`.

## 5. Quy ước

- Tên miền nghiệp vụ **tiếng Việt không dấu, snake_case** cho hàm / biến / cột (`quan_nhan`, `ket_qua_che_do`,
  `tinh_quan_so`), **PascalCase** cho lớp (`ManHinhQuanSo`, `TheChiSo`). Mã lưu CSDL là chuỗi không dấu ổn định
  (`hoan_thanh`, `phep`...), nhãn hiển thị lấy từ `nghiep_vu/danh_muc.py`.
- Ngày lưu ISO `YYYY-MM-DD`, giờ `HH:MM`. Không đổi mã đã lưu trong CSDL.
- Đổi lược đồ CSDL: tăng `PHIEN_BAN_LUOC_DO` và viết bước nâng cấp trong `csdl.mo()` (không xoá dữ liệu cũ).

## 6. Giao diện – hệ thiết kế "Sở chỉ huy"

Xem `docs/02-kien-truc-va-giao-dien.md`. Tóm tắt:
- Chỉ dùng màu trong `Mau` (`chu_de.py`); vàng hiệu lệnh `VANG` cho hành động chính / mục đang chọn, đỏ `DO` chỉ cho báo động.
- Chữ tiêu đề, nhãn, số: Chakra Petch (in hoa, giãn chữ qua `phong_nhan`). Nội dung: Barlow Semi Condensed.
  Huy hiệu / chữ lớn: Saira Stencil One. Không dùng phông hệ thống.
- Dùng thành phần có sẵn: `KhungVat`, `NutLenh`, `TheChiSo`, `ThanhDoan`, `BoChon`, `TieuDeTrang`, `truong()`,
  `tao_bang()`. Góc vát 45°, không bo tròn.
- QSS không được đặt `font-family` / `font-size` cho `*` (sẽ đè phông đặt bằng `setFont`).
- Màn hình mới: kế thừa `ManHinh`, cài `lam_moi()`, thêm vào `PHAN_HE` và danh sách trong `CuaSoChinh`.
- Lời trên giao diện viết cho cán bộ sử dụng, không dùng mã / thuật ngữ kỹ thuật. Ký hiệu đơn vị, chức vụ viết tắt
  (b1, a.ĐL, ct, cs…) giữ đúng chữ thường / hoa, không in hoa tự động.
- Sau khi sửa giao diện: chạy `python -m chedongaytuan.cong_cu.chup_giao_dien` và xem ảnh.

## 7. Kiểm thử

- Logic mới trong `nghiep_vu` → test trong `tests/test_nghiep_vu.py` (không cần CSDL / Qt).
- Thay đổi `du_lieu` / `bao_cao` → test với fixture `kho` (SQLite tạm).
- `tests/test_giao_dien.py` mở mọi màn hình offscreen – phải luôn qua.
- Không tắt / bỏ qua test để cho qua CI.

## 8. Chưa làm (đừng giả định đã có)

Biểu mẫu báo cáo chính thức của đơn vị (6 mẫu hiện có do phần mềm tự đề xuất), nhiều tài khoản / phân quyền, biểu đồ trên giao diện, nhập danh sách từ Excel,
nhật ký thay đổi, in trực tiếp, đóng gói .exe. Xem `docs/03-ke-hoach.md`.
