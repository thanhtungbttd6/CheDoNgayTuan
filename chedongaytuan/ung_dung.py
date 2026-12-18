"""Điểm khởi động ứng dụng."""

from __future__ import annotations

import argparse
import sys

from PySide6.QtWidgets import QApplication

from chedongaytuan.cau_hinh import duong_dan_csdl


def tao_app(argv: list[str] | None = None) -> QApplication:
    from chedongaytuan.giao_dien.chu_de import QSS, nap_phong_chu, phong

    app = QApplication.instance() or QApplication(argv or sys.argv)
    app.setApplicationName("Quản lý chế độ ngày, tuần")
    app.setStyle("Fusion")
    nap_phong_chu()
    app.setFont(phong(co=14))
    app.setStyleSheet(QSS)
    return app


def chay(argv: list[str] | None = None) -> int:
    ts = argparse.ArgumentParser(prog="python -m chedongaytuan", description="Phần mềm quản lý chế độ ngày, tuần – cấp đại đội (offline)")
    ts.add_argument("--du-lieu-mau", action="store_true", help="nạp dữ liệu mẫu (tên giả) nếu CSDL đang trống")
    tham_so, con_lai = ts.parse_known_args(argv)

    app = tao_app([sys.argv[0], *con_lai])
    from chedongaytuan.du_lieu.kho import Kho
    from chedongaytuan.giao_dien.cua_so_chinh import CuaSoChinh
    from chedongaytuan.giao_dien.dang_nhap import ManHinhDangNhap

    kho = Kho(duong_dan_csdl())
    if tham_so.du_lieu_mau:
        from chedongaytuan.du_lieu import du_lieu_mau
        du_lieu_mau.nap(kho)

    cua_so: dict = {}
    dang_nhap = ManHinhDangNhap(kho)

    def vao():
        cua_so["chinh"] = CuaSoChinh(kho)
        cua_so["chinh"].showMaximized()
        dang_nhap.close()

    dang_nhap.thanh_cong.connect(vao)
    dang_nhap.resize(1280, 760)
    dang_nhap.show()
    ma = app.exec()
    kho.dong()
    return ma
