"""Đường dẫn dữ liệu. Mặc định lưu cạnh chương trình (thư mục ``du-lieu``) để chép USB là chạy được.

Có thể đặt biến môi trường ``CDNT_THU_MUC_DU_LIEU`` để dùng thư mục khác (dùng khi thử nghiệm).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

TEN_PHAN_MEM = "Quản lý Chế độ ngày, tuần"


def thu_muc_chuong_trinh() -> Path:
    if getattr(sys, "frozen", False):  # bản đóng gói PyInstaller
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def thu_muc_tai_nguyen() -> Path:
    goc = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return goc / "chedongaytuan" / "tai_nguyen"


def thu_muc_du_lieu() -> Path:
    tu_bien = os.environ.get("CDNT_THU_MUC_DU_LIEU")
    thu_muc = Path(tu_bien) if tu_bien else thu_muc_chuong_trinh() / "du-lieu"
    thu_muc.mkdir(parents=True, exist_ok=True)
    return thu_muc


def duong_dan_csdl() -> Path:
    return thu_muc_du_lieu() / "che-do-ngay-tuan.db"


def thu_muc_bao_cao() -> Path:
    thu_muc = thu_muc_du_lieu() / "bao-cao"
    thu_muc.mkdir(parents=True, exist_ok=True)
    return thu_muc
