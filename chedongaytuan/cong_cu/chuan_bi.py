"""Chuẩn bị môi trường .venv rồi mở phần mềm từ mã nguồn. Chạy qua chay.bat, dong-goi.bat, cap-license.bat.

Chỉ dùng thư viện chuẩn vì tệp này chạy trước khi có .venv. Thư viện chỉ được tải lần đầu và khi danh sách thay đổi.
--chi-cai-dat: chỉ chuẩn bị · --cap-license: mở công cụ cấp key · --dong-goi: tạo bộ cài gửi khách.
"""

import subprocess
import sys
import venv
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
VENV = GOC / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
DANH_SACH = [GOC / "requirements.txt", GOC / "requirements-dong-goi.txt"]
DA_CAI = VENV / "thu-vien-da-cai.txt"
CONG_CU = {"--cap-license": "chedongaytuan.cong_cu.cap_license", "--dong-goi": "chedongaytuan.cong_cu.dong_goi"}


def chuan_bi() -> None:
    if not PYTHON.exists():
        print("Đang tạo môi trường .venv…", flush=True)
        venv.create(VENV, with_pip=True)
    can = b"".join(t.read_bytes() for t in DANH_SACH)
    if DA_CAI.exists() and DA_CAI.read_bytes() == can:
        return
    print("Đang tải thư viện, chỉ làm lần đầu hoặc khi có thay đổi…", flush=True)
    subprocess.run([PYTHON, "-m", "pip", "install", "--disable-pip-version-check", "-r", DANH_SACH[-1]], check=True)
    DA_CAI.write_bytes(can)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        chuan_bi()
    except (subprocess.CalledProcessError, OSError) as loi:
        print(f"Chưa cài được thư viện ({loi}). Hãy kiểm tra mạng rồi chạy lại.")
        return 1
    tham_so = sys.argv[1:]
    if "--chi-cai-dat" in tham_so:
        print("Đã sẵn sàng.")
        return 0
    goi = "chedongaytuan"
    for ten, mo_dun in CONG_CU.items():
        if ten in tham_so:
            tham_so.remove(ten)
            goi = mo_dun
    return subprocess.run([PYTHON, "-m", goi, *tham_so], cwd=GOC).returncode


if __name__ == "__main__":
    sys.exit(main())
