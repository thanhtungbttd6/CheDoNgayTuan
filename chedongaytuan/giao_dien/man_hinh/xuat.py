"""Dùng chung cho các màn hình có báo cáo: thông tin in trên văn bản và xuất ra file Word / Excel."""

from __future__ import annotations

import logging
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
from chedongaytuan.giao_dien import thong_bao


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


def mo_file(duong: Path) -> bool:
    """Mở file hoặc thư mục bằng chương trình cài sẵn trên máy; False nếu máy không có chương trình phù hợp."""
    if os.environ.get("CDNT_KHONG_MO_FILE"):
        return True
    try:
        if sys.platform == "win32":
            os.startfile(str(duong))  # noqa: S606
        elif sys.platform.startswith("linux") and os.environ.get("CDNT_MO_FILE"):
            subprocess.Popen(["xdg-open", str(duong)])
    except OSError:
        return False
    return True


def xuat_va_mo(man_hinh, mau: bc.MauBaoCao, ts: bc.ThamSoBaoCao, dinh_dang: str) -> None:
    """Xuất báo cáo từ một màn hình, mở file và báo kết quả."""
    cs = man_hinh.window()
    try:
        duong = xuat_file(man_hinh.kho, mau, ts, dinh_dang)
    except OSError as loi:
        logging.exception("Không xuất được báo cáo")
        thong_bao.bao(cs, "loi", "Không xuất được báo cáo",
                      f"Kiểm tra ổ đĩa còn chỗ trống rồi thử lại. ({loi.strerror or loi})")
        return
    if mo_file(duong):
        man_hinh.bao(f"Đã xuất {duong.name}")
    elif thong_bao.bao(cs, "canh_bao", "Đã xuất nhưng chưa mở được",
                       f"Máy chưa có chương trình mở file {'Excel' if dinh_dang == 'xlsx' else 'Word'}. "
                       f"File đã lưu: {duong.name}", ("Đóng", "Mở thư mục")) == 1:
        mo_file(duong.parent)


def xuat_file(kho: Kho, mau: bc.MauBaoCao, ts: bc.ThamSoBaoCao, dinh_dang: str) -> Path:
    """Xuất ra thư mục báo cáo."""
    tu, _ = ts.khoang()
    duong = thu_muc_bao_cao() / f"{mau.ma}_{ts.ky}_{tu:%Y%m%d}_{datetime.now():%H%M%S}.{dinh_dang}"
    (xuat_excel if dinh_dang == "xlsx" else xuat_word)(mau.lap(kho, ts), ts, duong)
    return duong
