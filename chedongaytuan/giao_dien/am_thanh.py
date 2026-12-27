"""Âm thanh giao diện. Dùng ``winsound`` có sẵn trên Windows; hệ khác thì im lặng."""

from __future__ import annotations

import sys

from chedongaytuan.cau_hinh import thu_muc_tai_nguyen

_bat = True


def dat_bat(bat: bool) -> None:
    global _bat
    _bat = bat


def phat(ten: str) -> None:
    """Phát một tệp trong ``tai_nguyen/am_thanh``; tiếng mới ngắt tiếng cũ."""
    if not _bat or sys.platform != "win32":
        return
    import winsound

    try:
        winsound.PlaySound(str(thu_muc_tai_nguyen() / "am_thanh" / f"{ten}.wav"),
                           winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
    except RuntimeError:
        pass  # máy không có loa hoặc thiết bị âm thanh đang bận
