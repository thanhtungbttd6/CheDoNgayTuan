"""Đóng gói bản demo gửi khách hàng: một thư mục chạy được ngay trên Windows (không cần cài Python), nén thành .zip.

    python -m pip install -r requirements-dong-goi.txt
    python -m chedongaytuan.cong_cu.dong_goi_demo            # kết quả: dong-goi/CheDoNgayTuan-Demo-<ngày>.zip

Chỉ dùng để làm bản demo; việc phát triển hằng ngày vẫn chạy bằng ``python -m chedongaytuan``.
Phải chạy trên Windows (PyInstaller không đóng gói chéo hệ điều hành). Dữ liệu mẫu không đóng sẵn trong gói mà được
tạo ở lần chạy đầu tiên, nên ngày tháng trong dữ liệu mẫu luôn là ngày gần với lúc khách mở phần mềm.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from datetime import date
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
RA = GOC / "dong-goi"
TEN_THU_MUC = "CheDoNgayTuan-Demo"
TEN_FILE_CHAY = "QuanLyCheDoNgayTuan"

HUONG_DAN = """PHẦN MỀM QUẢN LÝ QUÂN SỐ VÀ CHẾ ĐỘ NGÀY, TUẦN – CẤP ĐẠI ĐỘI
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
   kèm vắng mặt, kết quả chế độ và sổ chốt quân số của các ngày gần đây. Có thể thêm, sửa, xoá thoải mái.

4. CÁC MÀN HÌNH CHÍNH (thanh bên trái, lia chuột vào để mở rộng)
   01 Tổng quan      – tình hình trong ngày, việc cần nhắc
   02 Quân nhân      – danh sách quân nhân, bấm tiêu đề cột để sắp xếp
   03 Quân số        – vắng mặt, chốt quân số hằng ngày, sổ các ngày đã chốt
   04 Chế độ ngày    – kết quả 11 chế độ trong ngày theo từng đơn vị
   05 Chế độ tuần    – chào cờ, thông báo chính trị, tổng vệ sinh
   06 Báo cáo        – chọn mẫu, xem trước, xuất Word / Excel (file mở ngay sau khi xuất)
   07 Danh mục       – đơn vị, giờ chế độ theo mùa nóng / mùa lạnh
   Chuyển mùa nóng / mùa lạnh: bấm ô mùa ở góc trên bên phải.

5. DỮ LIỆU LƯU Ở ĐÂU
   Thư mục "du-lieu" cạnh file {exe}.exe (tạo ra sau lần chạy đầu):
   - che-do-ngay-tuan.db : toàn bộ dữ liệu
   - bao-cao\\           : các file báo cáo đã xuất
   Muốn làm lại từ đầu với dữ liệu mẫu mới: đóng phần mềm, xoá thư mục "du-lieu", mở lại.
"""


def _bieu_tuong(duong: Path) -> Path | None:
    """Vẽ huy hiệu ra file .ico cho file chạy (bỏ qua nếu Qt không ghi được .ico)."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from chedongaytuan.ung_dung import bieu_tuong, tao_app

    tao_app([sys.argv[0]])
    ok = bieu_tuong(256).pixmap(256, 256).toImage().save(str(duong), "ICO")
    return duong if ok and duong.exists() else None


def _chay_thu(thu_muc: Path) -> None:
    """Mở bản đóng gói ẩn, đợi tự đóng; phải tạo được CSDL có dữ liệu mẫu."""
    tam = Path(tempfile.mkdtemp(prefix="cdnt-thu-"))
    moi_truong = {**os.environ, "CDNT_THU_MUC_DU_LIEU": str(tam), "QT_QPA_PLATFORM": "offscreen",
                  "CDNT_TU_THOAT_SAU_MS": "4000"}
    kq = subprocess.run([str(thu_muc / f"{TEN_FILE_CHAY}.exe")], env=moi_truong, timeout=180)
    csdl = tam / "che-do-ngay-tuan.db"
    if kq.returncode != 0 or not csdl.exists() or csdl.stat().st_size < 50_000:
        raise SystemExit(f"Chạy thử bản đóng gói thất bại (mã {kq.returncode}).")
    print(f"Chạy thử bản đóng gói: được (CSDL mẫu {csdl.stat().st_size // 1024} KB).")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.platform != "win32":
        print("Cần chạy trên Windows: PyInstaller chỉ đóng gói cho hệ điều hành đang chạy.")
        return 1
    import PyInstaller.__main__

    tam = RA / "tam"
    shutil.rmtree(RA, ignore_errors=True)
    tam.mkdir(parents=True)
    tham_so = [
        str(GOC / "chedongaytuan" / "ban_demo.py"),
        "--name", TEN_FILE_CHAY,
        "--windowed", "--noconfirm", "--clean",
        "--paths", str(GOC),
        "--add-data", f"{GOC / 'chedongaytuan' / 'tai_nguyen'}{os.pathsep}chedongaytuan/tai_nguyen",
        "--collect-submodules", "chedongaytuan",
        "--exclude-module", "pytest",
        "--exclude-module", "tkinter",
        "--distpath", str(tam / "dist"),
        "--workpath", str(tam / "build"),
        "--specpath", str(tam),
    ]
    ico = _bieu_tuong(tam / "bieu-tuong.ico")
    if ico:
        tham_so += ["--icon", str(ico)]
    PyInstaller.__main__.run(tham_so)

    goi = RA / TEN_THU_MUC
    shutil.move(str(tam / "dist" / TEN_FILE_CHAY), str(goi))
    _chay_thu(goi)
    (goi / "HUONG-DAN-SU-DUNG.txt").write_text(
        HUONG_DAN.format(ngay=f"{date.today():%d/%m/%Y}", exe=TEN_FILE_CHAY), encoding="utf-8-sig")

    zip_ra = RA / f"{TEN_THU_MUC}-{date.today():%Y%m%d}.zip"
    with zipfile.ZipFile(zip_ra, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(goi.rglob("*")):
            z.write(f, Path(TEN_THU_MUC) / f.relative_to(goi))
    shutil.rmtree(tam, ignore_errors=True)
    print(f"Đã tạo {zip_ra} ({zip_ra.stat().st_size / 1_048_576:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
