"""Điểm khởi động ứng dụng."""

from __future__ import annotations

import argparse
import logging
import os
import sqlite3
import sys
from pathlib import Path

from PySide6.QtCore import QLockFile, QTimer
from PySide6.QtWidgets import QApplication

from chedongaytuan.cau_hinh import duong_dan_csdl, thu_muc_du_lieu
from chedongaytuan.kich_hoat import bao_dam_kich_hoat


def tao_app(argv: list[str] | None = None) -> QApplication:
    from chedongaytuan.giao_dien.chu_de import QSS, nap_phong_chu, phong

    app = QApplication.instance() or QApplication(argv or sys.argv)
    if sys.platform == "win32":  # để thanh tác vụ hiện đúng biểu tượng của phần mềm
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("QuanLyCheDoNgayTuan")
    app.setApplicationName("Quản lý quân số và chế độ")
    app.setStyle("Fusion")
    nap_phong_chu()
    app.setFont(phong(15))
    app.setStyleSheet(QSS)
    app.setWindowIcon(bieu_tuong())
    return app


def bieu_tuong(co: int = 256):
    """Biểu tượng phần mềm: logo vẽ bằng QPainter (dùng cho cửa sổ và file .ico khi đóng gói)."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QIcon, QPixmap

    from chedongaytuan.giao_dien.thanh_phan import Logo

    hh = Logo(co)
    anh = QPixmap(co, co)
    anh.fill(Qt.GlobalColor.transparent)
    hh.render(anh)
    return QIcon(anh)


def chay(argv: list[str] | None = None) -> int:
    ts = argparse.ArgumentParser(prog="python -m chedongaytuan", description="Phần mềm quản lý quân số và chế độ – cấp đại đội (offline)")
    ts.add_argument("--du-lieu-mau", action="store_true", help="nạp dữ liệu mẫu (tên giả) nếu CSDL đang trống")
    tham_so, con_lai = ts.parse_known_args(argv)

    _ghi_nhat_ky()
    app = tao_app([sys.argv[0], *con_lai])
    if os.environ.get("CDNT_TU_THOAT_SAU_MS"):  # chạy thử bản đóng gói: mở xong tự đóng
        QTimer.singleShot(int(os.environ["CDNT_TU_THOAT_SAU_MS"]), lambda: (app.closeAllWindows(), app.exit()))
    from chedongaytuan.giao_dien import thong_bao

    sys.excepthook = _bao_loi_la
    khoa = QLockFile(str(thu_muc_du_lieu() / "dang-mo.lock"))
    khoa.setStaleLockTime(0)  # chỉ coi là khoá cũ khi phần mềm trước đó không còn chạy
    if not khoa.tryLock(200) and khoa.error() == QLockFile.LockError.LockFailedError:
        thong_bao.bao(None, "thong_tin", "Phần mềm đang mở", "Phần mềm đã được mở sẵn trên máy này. Hãy tìm cửa sổ đó ở thanh "
                      "tác vụ phía dưới màn hình.")
        return 0
    if not bao_dam_kich_hoat(thu_muc_du_lieu()):
        return 0

    from chedongaytuan.du_lieu.kho import Kho
    from chedongaytuan.giao_dien.chao_mung import HopChaoMung
    from chedongaytuan.giao_dien.cua_so_chinh import CuaSoChinh
    from chedongaytuan.giao_dien.dang_nhap import ManHinhDangNhap

    try:
        kho = Kho(duong_dan_csdl())
    except (sqlite3.Error, OSError):
        logging.exception("Không mở được dữ liệu")
        thong_bao.bao(None, "loi", "Không mở được dữ liệu", f"Đừng xoá gì. Hãy báo người cung cấp phần mềm và gửi kèm tệp "
                      f"{_tep_nhat_ky()}")
        return 1
    if tham_so.du_lieu_mau:
        from chedongaytuan.du_lieu import du_lieu_mau
        du_lieu_mau.nap(kho)

    cua_so: dict = {}
    dang_nhap = ManHinhDangNhap(kho)

    def vao():
        cs = cua_so["chinh"] = CuaSoChinh(kho)
        cs.showMaximized()
        dang_nhap.close()
        QTimer.singleShot(300, lambda: HopChaoMung(cs, kho).exec())  # đợi cửa sổ phóng to xong

    dang_nhap.thanh_cong.connect(vao)
    dang_nhap.resize(1280, 760)
    dang_nhap.show()
    ma = app.exec()
    kho.dong()
    return ma


def _tep_nhat_ky() -> Path:
    return thu_muc_du_lieu() / "nhat-ky-loi.txt"


def _ghi_nhat_ky() -> None:
    """Chỉ ghi lỗi, ra một tệp trong thư mục dữ liệu; quá 1 MB thì ghi lại từ đầu."""
    tep = _tep_nhat_ky()
    qua_dai = tep.exists() and tep.stat().st_size > 1_000_000
    logging.basicConfig(filename=tep, filemode="w" if qua_dai else "a", encoding="utf-8", level=logging.WARNING,
                        format="%(asctime)s %(levelname)s %(message)s", force=True)


_dang_bao = False


def _bao_loi_la(loai, loi, vet) -> None:
    """Lỗi chưa lường trước: ghi nhật ký và báo một lần, kể cả khi lỗi lặp lại lúc hộp thoại đang mở."""
    global _dang_bao
    logging.error("Lỗi chưa xử lý", exc_info=(loai, loi, vet))
    sys.__excepthook__(loai, loi, vet)
    if _dang_bao:
        return
    _dang_bao = True
    try:
        from chedongaytuan.giao_dien import thong_bao

        thong_bao.bao(QApplication.activeWindow(), "loi", "Có lỗi xảy ra",
                      f"Dữ liệu đã lưu vẫn còn nguyên. Hãy gửi tệp sau cho người cung cấp phần mềm: {_tep_nhat_ky()}")
    finally:
        _dang_bao = False
