"""Đóng gói bản demo gửi khách hàng: một thư mục chạy được ngay trên Windows (không cần cài Python), nén thành .zip.

    python -m pip install -r requirements-dong-goi.txt
    python -m chedongaytuan.cong_cu.dong_goi_demo            # kết quả: dong-goi/CheDoNgayTuan-Demo-<ngày>.zip

Bản demo KHÔNG hỏi key bản quyền: chỉ để khách xem thử. Bản bán cho khách tạo bằng ``dong_goi.py``.
Việc phát triển hằng ngày vẫn chạy bằng ``python -m chedongaytuan``.
Phải chạy trên Windows (PyInstaller không đóng gói chéo hệ điều hành). Dữ liệu mẫu không đóng sẵn trong gói mà được
tạo ở lần chạy đầu tiên, nên ngày tháng trong dữ liệu mẫu luôn là ngày gần với lúc khách mở phần mềm.
"""

from __future__ import annotations

import shutil
import sys
import zipfile
from datetime import date
from pathlib import Path

from chedongaytuan.cong_cu.dong_goi import GOC, RA, TEN, chay_thu, dong_goi_exe

TEN_THU_MUC = "CheDoNgayTuan-Demo"

HUONG_DAN = """PHẦN MỀM QUẢN LÝ QUÂN SỐ VÀ CHẾ ĐỘ – CẤP ĐẠI ĐỘI
Bản dùng thử (demo) – {ngay}

1. CÀI ĐẶT
   - Không cần cài đặt. Chuột phải vào file .zip → "Extract All..." (Giải nén tất cả) ra một thư mục,
     ví dụ ổ D:\\. Không chạy trực tiếp bên trong file .zip.
   - Mở thư mục vừa giải nén, nháy đúp {exe}.exe.
   - Lần đầu, Windows có thể hiện "Windows protected your PC" (Windows đã bảo vệ máy tính):
     bấm "More info" (Thông tin bổ sung) → "Run anyway" (Vẫn chạy).
   - Yêu cầu: Windows 10 hoặc 11, 64-bit. Phần mềm chạy hoàn toàn offline, không cần mạng.

2. ĐĂNG NHẬP
   Tài khoản: chihuy
   Mật khẩu:  123456

3. DỮ LIỆU MẪU
   Lần chạy đầu tiên phần mềm tự tạo một đại đội mẫu (C bộ, b1, b2, b3, a.CO60mm, a.ĐL – 101 quân nhân, tên giả),
   kèm vắng mặt, nhận xét chế độ và sổ chốt quân số của các ngày gần đây. Có thể thêm, sửa, xoá thoải mái.

4. VIỆC HẰNG NGÀY (màn hình Quân số, mở sẵn khi đăng nhập)
   - Bấm "Ghi người vắng", gõ tên, chọn lý do và ngày về. Người về sớm: mở "Danh sách vắng", bấm "Đã về đơn vị".
   - Ở khung dưới cùng, ghi nhận xét chung về chế độ trong ngày, chọn "Tốt" hoặc "Có tồn tại" (tự lưu).
   - Bấm "Chốt ngày". Bấm "Xuất báo cáo" để mở báo cáo Word của ngày.

   Các mục khác ở cột bên trái:
   Quân nhân  – danh sách quân nhân, bấm một dòng để xem hoặc sửa hồ sơ
   Báo cáo    – chọn mẫu, xem trước, xuất Word / Excel (file mở ngay sau khi xuất)
   Cài đặt    – đơn vị, người ký báo cáo, sao lưu, mật khẩu

5. DỮ LIỆU LƯU Ở ĐÂU
   Thư mục "du-lieu" cạnh file {exe}.exe (tạo ra sau lần chạy đầu):
   - che-do-ngay-tuan.db : toàn bộ dữ liệu
   - bao-cao\\           : các file báo cáo đã xuất
   Muốn làm lại từ đầu với dữ liệu mẫu mới: đóng phần mềm, xoá thư mục "du-lieu", mở lại.
"""


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.platform != "win32":
        print("Cần chạy trên Windows: PyInstaller chỉ đóng gói cho hệ điều hành đang chạy.")
        return 1
    tam, goi = RA / "tam-demo", RA / TEN_THU_MUC
    phan_mem = dong_goi_exe(GOC / "chedongaytuan" / "ban_demo.py", tam)
    shutil.rmtree(goi, ignore_errors=True)
    shutil.move(str(phan_mem), str(goi))
    csdl = chay_thu(goi) / "che-do-ngay-tuan.db"
    if not csdl.exists() or csdl.stat().st_size < 50_000:
        raise SystemExit("Bản demo không tạo được dữ liệu mẫu.")
    (goi / "HUONG-DAN-SU-DUNG.txt").write_text(
        HUONG_DAN.format(ngay=f"{date.today():%d/%m/%Y}", exe=TEN), encoding="utf-8-sig")

    zip_ra = RA / f"{TEN_THU_MUC}-{date.today():%Y%m%d}.zip"
    with zipfile.ZipFile(zip_ra, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(goi.rglob("*")):
            z.write(f, Path(TEN_THU_MUC) / f.relative_to(goi))
    shutil.rmtree(tam, ignore_errors=True)
    print(f"Đã tạo {zip_ra} ({zip_ra.stat().st_size / 1_048_576:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
