# CLAUDE.md – Hướng dẫn làm việc với mã nguồn

Đọc hết trước khi sửa mã.

## 1. Dự án là gì

Phần mềm **quản lý quân số và chế độ cấp Đại đội**, chạy **offline trên một máy**.
Đại đội nhập và tổng hợp luôn dữ liệu của ban chỉ huy và các trung đội; báo cáo lên cấp trên bằng cách
**xuất file Excel / Word**. Không đồng bộ giữa các máy.
Trọng tâm là **quân số**; chế độ chỉ có **một nhận xét chung mỗi ngày** (Tốt / Có tồn tại + nội dung). Người dùng là cán bộ
không chuyên máy tính: ưu tiên ít thao tác, ít thứ trên màn hình.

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

**Bản gửi khách:** bấm đúp `dong-goi.bat` (→ `cong_cu/chuan_bi.py` → `cong_cu/dong_goi.py`, PyInstaller + Inno Setup
`cai-dat/bo-cai.iss`); `cap-license.bat` mở công cụ cấp key; `chay.bat` chạy thử. Ba tệp .bat này do người dùng yêu cầu, chỉ gọi
Python; không thêm script khác. Bản demo (`cong_cu/dong_goi_demo.py`) không hỏi key, tự nạp dữ liệu mẫu, dữ liệu cạnh file chạy.

**Key bản quyền** (`kich_hoat.py`, `may_tinh.py`, `nghiep_vu/ban_quyen.py`): chữ ký Ed25519 trên UUID máy, chỉ bản cài hỏi key.
Phần mềm chỉ chứa khoá công khai (`khoa_cong_khai.py`, tự sinh khi đóng gói, không commit). Khoá bí mật nằm ngoài mã nguồn, không
đưa vào git, bộ cài hay nhật ký. Không đổi chuỗi `_THONG_DIEP`: đổi là mọi key đã cấp hết hiệu lực. `cong_cu/` không được có trong bản gửi khách.

Dữ liệu mặc định ở `du-lieu/` tại gốc dự án; đặt `CDNT_THU_MUC_DU_LIEU` để dùng thư mục khác.
Bản cài lưu ở `%LOCALAPPDATA%\QuanLyCheDoNgayTuan` (dữ liệu, `license.key`, `nhat-ky-loi.txt`).

## 4. Cấu trúc

| Thư mục | Vai trò | Được phụ thuộc vào |
|---|---|---|
| `chedongaytuan/nghiep_vu` | Danh mục, chế độ mặc định (dữ liệu cũ), thống kê quân số, băm mật khẩu. **Thuần Python, không I/O, không Qt.** | – |
| `chedongaytuan/du_lieu` | SQLite (`csdl.py` lược đồ), `kho.py` mọi truy vấn, `du_lieu_mau.py` | nghiep_vu |
| `chedongaytuan/bao_cao` | Mẫu báo cáo (`mau.py`) → `VanBanBaoCao` (`mo_hinh.py`) → `excel.py` / `word.py` / `html.py` (xem trước). Thể thức hành chính, Times New Roman 14 | du_lieu, nghiep_vu |
| `chedongaytuan/cong_cu` | Công cụ phát triển chạy bằng `python -m` (chụp giao diện, đóng gói, cấp key, âm thanh) | tất cả |
| `chedongaytuan/giao_dien` | PySide6: `chu_de.py` (màu, phông, QSS), `thanh_phan.py` (thành phần dùng chung), `man_hinh/*` (`hop_thoai.py`: hộp thoại, `xuat.py`: xuất báo cáo) | tất cả |

Chiều phụ thuộc một hướng: `giao_dien → bao_cao → du_lieu → nghiep_vu`. Giao diện **không viết SQL**, chỉ gọi `Kho`.

## 5. Quy ước

- Tên miền nghiệp vụ **tiếng Việt không dấu, snake_case** cho hàm / biến / cột (`quan_nhan`, `nhan_xet_che_do`,
  `tinh_quan_so`), **PascalCase** cho lớp (`ManHinhQuanSo`, `ChiSo`). Mã lưu CSDL là chuỗi không dấu ổn định
  (`co_ton_tai`, `phep`...), nhãn hiển thị lấy từ `nghiep_vu/danh_muc.py`.
- Ngày lưu ISO `YYYY-MM-DD`, giờ `HH:MM`. Không đổi mã đã lưu trong CSDL.
- Đổi lược đồ CSDL: tăng `PHIEN_BAN_LUOC_DO` và viết bước nâng cấp trong `csdl.mo()` (không xoá dữ liệu cũ).

## 6. Giao diện – nền sáng, mềm mại, điểm vàng

Xem `docs/02-kien-truc-va-giao-dien.md`. Tóm tắt:
- Chỉ dùng màu trong `Mau` (`chu_de.py`). Vàng `VANG` cho nút chính (mỗi màn hình một nút) và lựa chọn đang bật;
  chữ trên nền vàng là `CHU`. Đỏ `DO` chỉ cho lỗi.
- Phông: Be Vietnam Pro (`phong`) cho nội dung, Source Serif 4 (`phong_tieu_de`) cho tiêu đề trang và số lớn. Chữ nội dung
  từ 14 px trở lên, viết hoa đầu câu, không in hoa toàn bộ. Không dùng phông hệ thống.
- Dùng thành phần có sẵn: `The`, `Nut`, `BoChon`, `ChiSo`, `NhanTrangThai`, `nhan()`, `truong()`, `hang()`, `tao_bang()`,
  `HopThoai`. Góc bo tròn, viền mảnh, không sọc / lưới / vát góc.
- Biểu tượng: SVG nét tròn trong `tai_nguyen/bieu_tuong` (nét `#4A4842`, đổi màu khi vẽ bằng `ve_bieu_tuong`).
- QSS không được đặt `font-family` / `font-size` cho `*` (sẽ đè phông đặt bằng `setFont`).
- Báo tin, hỏi có / không: `thong_bao.bao()` / `thong_bao.hoi()`, không dùng `QMessageBox`. Việc xong bình thường chỉ cần thông báo
  nhanh `self.bao()`; hộp thoại dành cho việc quan trọng, cảnh báo và lỗi. Trong test, hộp thông báo được `conftest.py` tự trả lời.
- Âm thanh: `am_thanh.phat(tên)`, nút và hộp thoại đã tự phát. Tệp .wav tạo bằng `cong_cu/tao_am_thanh.py`, chỉ kêu trên Windows.
- Màn hình mới: kế thừa `ManHinh`, cài `lam_moi()`, thêm vào `PHAN_HE` trong `cua_so_chinh.py`. Nhập liệu nhiều ô thì mở `HopThoai`.
- Lời trên giao diện viết cho cán bộ sử dụng, không dùng mã / thuật ngữ kỹ thuật. Ký hiệu đơn vị, chức vụ viết tắt
  (b1, a.ĐL, ct, cs…) giữ đúng chữ thường / hoa.
- Phải dùng được ở 1366 × 768. Sau khi sửa: chạy `python -m chedongaytuan.cong_cu.chup_giao_dien` và xem ảnh.

## 7. Kiểm thử

- Logic mới trong `nghiep_vu` → test trong `tests/test_nghiep_vu.py` (không cần CSDL / Qt).
- Thay đổi `du_lieu` / `bao_cao` → test với fixture `kho` (SQLite tạm).
- `tests/test_giao_dien.py` mở mọi màn hình offscreen – phải luôn qua.
- Không tắt / bỏ qua test để cho qua CI.

## 8. Chưa làm (đừng giả định đã có)

Biểu mẫu báo cáo chính thức của đơn vị (4 mẫu hiện có do phần mềm tự đề xuất), nhiều tài khoản / phân quyền, biểu đồ trên giao diện, nhập danh sách từ Excel,
nhật ký thay đổi, in trực tiếp, phục hồi từ bản sao lưu ngay trong phần mềm. Xem `docs/03-ke-hoach.md`.
