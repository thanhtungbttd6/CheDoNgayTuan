"""Dùng chung cho các màn hình có báo cáo: thông tin in trên văn bản và xuất ra file Word / Excel."""

from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from chedongaytuan import bao_cao as bc
from chedongaytuan.bao_cao.excel import xuat_excel
from chedongaytuan.bao_cao.word import xuat_word
from chedongaytuan.cau_hinh import thu_muc_bao_cao
from chedongaytuan.du_lieu.kho import Kho


def the_thuc(kho: Kho) -> dict[str, str]:
    """Địa danh, người ký, nơi nhận đã lưu ở Cài đặt; chưa lưu thì lấy theo tài khoản và đơn vị."""
    nd = kho.nguoi_dung or {}
    ho_ten, cap_bac = nd.get("ho_ten", ""), nd.get("cap_bac", "")
    nguoi_ky = ho_ten if ho_ten.startswith(cap_bac) else f"{cap_bac} {ho_ten}"
    noi_nhan = f"{kho.doc('ten_cap_tren') or 'Cấp trên'}; Lưu: VT, {kho.dai_doi().get('ky_hieu', '')}"
    return {
        "dia_danh": kho.doc("bao_cao_dia_danh"),
        "chuc_vu_ky": kho.doc("bao_cao_chuc_vu_ky") or nd.get("chuc_vu") or "Đại đội trưởng",
        "nguoi_ky": kho.doc("bao_cao_nguoi_ky") or nguoi_ky,
        "noi_nhan": kho.doc("bao_cao_noi_nhan") or noi_nhan,
    }


def luu_the_thuc(kho: Kho, dia_danh: str, chuc_vu_ky: str, nguoi_ky: str, noi_nhan: str) -> None:
    for khoa, gia_tri in (("dia_danh", dia_danh), ("chuc_vu_ky", chuc_vu_ky), ("nguoi_ky", nguoi_ky),
                          ("noi_nhan", noi_nhan)):
        kho.ghi(f"bao_cao_{khoa}", gia_tri.strip())


def tham_so(kho: Kho, **rieng) -> bc.ThamSoBaoCao:
    tt = the_thuc(kho)
    tt["noi_nhan"] = [x.strip() for x in tt["noi_nhan"].split(";") if x.strip()]
    return bc.ThamSoBaoCao(**tt, **rieng)


def xuat_file(kho: Kho, mau: bc.MauBaoCao, ts: bc.ThamSoBaoCao, dinh_dang: str) -> Path:
    """Xuất ra thư mục báo cáo rồi mở bằng Word / Excel cài sẵn trên máy."""
    tu, _ = ts.khoang()
    duong = thu_muc_bao_cao() / f"{mau.ma}_{ts.ky}_{tu:%Y%m%d}_{datetime.now():%H%M%S}.{dinh_dang}"
    (xuat_excel if dinh_dang == "xlsx" else xuat_word)(mau.lap(kho, ts), ts, duong)
    if sys.platform == "win32" and not os.environ.get("CDNT_KHONG_MO_FILE"):
        os.startfile(str(duong))  # noqa: S606
    elif sys.platform.startswith("linux") and os.environ.get("CDNT_MO_FILE"):
        subprocess.Popen(["xdg-open", str(duong)])
    return duong
