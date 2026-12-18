"""Đường dẫn dữ liệu và tài nguyên.

Dữ liệu mặc định lưu ở thư mục ``du-lieu`` tại gốc dự án (đã có trong .gitignore).
Bản đóng gói (bản demo .exe) lưu dữ liệu ở thư mục ``du-lieu`` cạnh file chạy.
Đặt biến môi trường ``CDNT_THU_MUC_DU_LIEU`` để dùng thư mục khác (dùng khi thử nghiệm).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

TEN_PHAN_MEM = "Quản lý Chế độ ngày, tuần"

_GOI = Path(__file__).resolve().parent          # chedongaytuan/
_GOC_DU_AN = _GOI.parent                        # thư mục dự án
DA_DONG_GOI = bool(getattr(sys, "frozen", False))  # đang chạy từ bản đóng gói (PyInstaller)


def thu_muc_tai_nguyen() -> Path:
    return _GOI / "tai_nguyen"


def thu_muc_du_lieu() -> Path:
    tu_bien = os.environ.get("CDNT_THU_MUC_DU_LIEU")
    if tu_bien:
        thu_muc = Path(tu_bien)
    elif DA_DONG_GOI:
        thu_muc = Path(sys.executable).resolve().parent / "du-lieu"
    else:
        thu_muc = _GOC_DU_AN / "du-lieu"
    thu_muc.mkdir(parents=True, exist_ok=True)
    return thu_muc


def duong_dan_csdl() -> Path:
    return thu_muc_du_lieu() / "che-do-ngay-tuan.db"


def thu_muc_bao_cao() -> Path:
    thu_muc = thu_muc_du_lieu() / "bao-cao"
    thu_muc.mkdir(parents=True, exist_ok=True)
    return thu_muc
