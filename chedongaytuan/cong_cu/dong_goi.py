"""Đóng gói bản gửi khách: ghi khoá công khai, tạo tệp .exe, chạy thử rồi tạo bộ cài. Chạy trên Windows.

Bấm đúp dong-goi.bat, hoặc:  python -m chedongaytuan.cong_cu.dong_goi
Kết quả: dong-goi/CaiDat-QuanLyCheDoNgayTuan-<phiên bản>.exe (máy chưa có Inno Setup thì là .zip).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from chedongaytuan import __version__

GOC = Path(__file__).resolve().parents[2]
RA = GOC / "dong-goi"
TEN = "QuanLyCheDoNgayTuan"
TAI_NGUYEN = GOC / "chedongaytuan" / "tai_nguyen"

_THONG_TIN = """VSVersionInfo(
  ffi=FixedFileInfo(filevers=({so}, 0), prodvers=({so}, 0), mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1),
  kids=[StringFileInfo([StringTable('042A04B0', [
      StringStruct('FileDescription', 'Quản lý quân số và chế độ'),
      StringStruct('ProductName', 'Quản lý quân số và chế độ'),
      StringStruct('OriginalFilename', '{ten}.exe'),
      StringStruct('FileVersion', '{ban}'), StringStruct('ProductVersion', '{ban}')])]),
    VarFileInfo([VarStruct('Translation', [0x42A, 1200])])])
"""


def tao_bieu_tuong(duong: Path) -> Path:
    """Vẽ logo ra file .ico cho file chạy và bộ cài."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from chedongaytuan.ung_dung import bieu_tuong, tao_app

    tao_app([sys.argv[0]])
    if not bieu_tuong(256).pixmap(256, 256).toImage().save(str(duong), "ICO"):
        raise SystemExit("Không ghi được biểu tượng .ico")
    return duong


def dong_goi_exe(diem_vao: Path, tam: Path, *them: str) -> Path:
    """Chạy PyInstaller, trả về thư mục phần mềm đã đóng gói."""
    import PyInstaller.__main__
    from PyInstaller.utils.hooks import collect_submodules

    shutil.rmtree(tam, ignore_errors=True)
    tam.mkdir(parents=True)
    thong_tin = tam / "thong-tin.txt"
    thong_tin.write_text(_THONG_TIN.format(so=", ".join(__version__.split(".")), ban=__version__, ten=TEN),
                         encoding="utf-8")
    # Không đưa công cụ phát triển (nhất là công cụ cấp key) vào bản gửi khách.
    mo_dun = collect_submodules("chedongaytuan", filter=lambda t: not t.startswith("chedongaytuan.cong_cu"))
    PyInstaller.__main__.run([
        str(diem_vao), "--name", TEN, "--windowed", "--noconfirm", "--clean", "--log-level", "WARN",
        "--paths", str(GOC),
        "--add-data", f"{TAI_NGUYEN}{os.pathsep}chedongaytuan/tai_nguyen",
        *(x for m in mo_dun for x in ("--hidden-import", m)),
        "--exclude-module", "chedongaytuan.cong_cu", "--exclude-module", "pytest", "--exclude-module", "tkinter",
        "--icon", str(tao_bieu_tuong(tam / "bieu-tuong.ico")),
        "--version-file", str(thong_tin),
        "--distpath", str(tam / "dist"), "--workpath", str(tam / "build"), "--specpath", str(tam), *them,
    ])
    return tam / "dist" / TEN


def chay_thu(thu_muc: Path, key: str = "") -> Path:
    """Mở bản đóng gói ẩn, đợi tự đóng; trả về thư mục dữ liệu nó tạo ra."""
    tam = Path(tempfile.mkdtemp(prefix="cdnt-thu-"))
    if key:
        (tam / "license.key").write_text(key, encoding="utf-8")
    moi_truong = {**os.environ, "CDNT_THU_MUC_DU_LIEU": str(tam), "QT_QPA_PLATFORM": "offscreen",
                  "CDNT_TU_THOAT_SAU_MS": "4000"}
    kq = subprocess.run([str(thu_muc / f"{TEN}.exe")], env=moi_truong, timeout=180)
    if kq.returncode != 0:
        raise SystemExit(f"Chạy thử bản đóng gói thất bại (mã {kq.returncode}).")
    return tam


def _kiem_tra_khoa(phan_mem: Path, bi_mat: bytes) -> None:
    from chedongaytuan.cong_cu.cap_license import tao_key
    from chedongaytuan.may_tinh import uuid_may

    if (chay_thu(phan_mem) / "che-do-ngay-tuan.db").exists():
        raise SystemExit("Bản đóng gói chạy được khi chưa có key. Không gửi bản này cho khách.")
    uuid = uuid_may()
    if uuid and not (chay_thu(phan_mem, tao_key(bi_mat, uuid)) / "che-do-ngay-tuan.db").exists():
        raise SystemExit("Bản đóng gói không nhận key đúng. Không gửi bản này cho khách.")


def tim_inno() -> Path | None:
    """Trình tạo bộ cài Inno Setup, cài cho mọi người dùng hoặc riêng người dùng này."""
    noi = [os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles")]
    if rieng := os.environ.get("LOCALAPPDATA"):
        noi.append(str(Path(rieng) / "Programs"))
    return max((p for n in noi if n for p in Path(n).glob("Inno Setup */ISCC.exe")), default=None)


def _cai_inno() -> Path | None:
    """Hỏi rồi cài Inno Setup bằng winget có sẵn trong Windows. Chỉ cần một lần trên máy đóng gói."""
    if not shutil.which("winget") or not sys.stdin.isatty():
        return None
    if input("Máy chưa có Inno Setup (miễn phí) để tạo bộ cài. Tải và cài ngay? [C/k] ").strip().lower() in ("k", "n"):
        return None
    subprocess.run(["winget", "install", "--exact", "--id", "JRSoftware.InnoSetup", "--source", "winget",
                    "--accept-package-agreements", "--accept-source-agreements"])
    return tim_inno()


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.platform != "win32":
        print("Cần chạy trên Windows: PyInstaller chỉ đóng gói cho hệ điều hành đang chạy.")
        return 1
    from chedongaytuan.cong_cu.cap_license import doc_bi_mat, ghi_khoa_cong_khai, thu_muc_bi_mat

    tam = RA / "tam"
    print(f"1/4 Khoá bản quyền. Khoá bí mật nằm ở: {thu_muc_bi_mat()}", flush=True)
    bi_mat = doc_bi_mat(thu_muc_bi_mat())
    ghi_khoa_cong_khai(bi_mat)
    print("2/4 Đóng gói phần mềm, mất vài phút…", flush=True)
    phan_mem = dong_goi_exe(GOC / "chedongaytuan" / "__main__.py", tam)
    print("3/4 Chạy thử: chưa có key thì không vào được, key đúng thì vào được…", flush=True)
    _kiem_tra_khoa(phan_mem, bi_mat)
    print("4/4 Tạo bộ cài…", flush=True)
    inno = tim_inno() or _cai_inno()
    if inno:
        subprocess.run([inno, "/Q", f"/DAppVersion={__version__}", f"/DNguon={phan_mem}",
                        f"/DBieuTuong={tam / 'bieu-tuong.ico'}", f"/O{RA}", GOC / "cai-dat" / "bo-cai.iss"], check=True)
        kq = RA / f"CaiDat-{TEN}-{__version__}.exe"
    else:
        print("Chưa có Inno Setup nên chỉ tạo tệp .zip (khách giải nén rồi chạy).")
        print("Muốn có bộ cài .exe: cài https://jrsoftware.org/isdl.php rồi chạy lại.")
        kq = Path(shutil.make_archive(str(RA / f"{TEN}-{__version__}"), "zip", phan_mem.parent, phan_mem.name))
    shutil.rmtree(tam, ignore_errors=True)
    print(f"\nXong ({kq.stat().st_size / 1_048_576:.0f} MB). Gửi khách tệp này:\n{kq}")
    if not os.environ.get("CI"):
        subprocess.run(["explorer", "/select,", str(kq)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
