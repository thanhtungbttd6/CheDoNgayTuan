"""Kiểm tra bản quyền khi mở phần mềm. Chỉ bản đóng gói mới đòi key; chạy từ mã nguồn thì không."""

from __future__ import annotations

import sys
from pathlib import Path

from chedongaytuan import cau_hinh
from chedongaytuan.may_tinh import uuid_may
from chedongaytuan.nghiep_vu import ban_quyen

TEN_TEP = "license.key"
THU = "--thu-kich-hoat"  # mở màn hình kích hoạt khi chạy từ mã nguồn


def khoa_cong_khai() -> bytes:
    """Khoá công khai do ``cong_cu/dong_goi.py`` ghi vào trước khi đóng gói."""
    try:
        from chedongaytuan.khoa_cong_khai import KHOA
    except ImportError:
        return b""
    return bytes.fromhex(KHOA)


def can_key() -> bool:
    return THU in sys.argv or (cau_hinh.DA_DONG_GOI and not cau_hinh.LA_BAN_DEMO)


def bao_dam_kich_hoat(thu_muc: Path) -> bool:
    """True nếu được phép chạy; máy chưa kích hoạt thì hỏi key."""
    if not can_key():
        return True
    uuid, khoa, tep = uuid_may(), khoa_cong_khai(), thu_muc / TEN_TEP

    def dung(key: str) -> bool:
        return ban_quyen.hop_le(key, uuid, khoa)

    da_co_key = tep.exists()
    try:
        if dung(tep.read_text(encoding="utf-8")):
            return True
    except (OSError, UnicodeDecodeError):
        pass
    from chedongaytuan.giao_dien.kich_hoat import ManHinhKichHoat

    return ManHinhKichHoat(uuid, dung, lambda key: tep.write_text(key, encoding="utf-8"), da_co_key).chay()
