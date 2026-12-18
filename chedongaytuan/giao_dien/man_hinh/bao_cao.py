"""06 – Báo cáo: chọn mẫu, kỳ báo cáo, xem trước và xuất Excel / Word để gửi cấp trên."""

from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QFont, QPainter, QPen
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QVBoxLayout, QWidget

from chedongaytuan import bao_cao as bc
from chedongaytuan.bao_cao.excel import xuat_excel
from chedongaytuan.bao_cao.word import xuat_word
from chedongaytuan.cau_hinh import thu_muc_bao_cao
from chedongaytuan.giao_dien.chu_de import PHONG_TIEU_DE, Mau, phong, phong_nhan
from chedongaytuan.giao_dien.man_hinh.co_so import ManHinh, ngay_tu_o, o_bang, o_ngay, tao_bang
from chedongaytuan.giao_dien.thanh_phan import BoChon, KhungVat, NutLenh, duong_vat, hoa, nhan, truong, ve_soc

Q = Mau.q


class TheMau(QWidget):
    """Thẻ chọn mẫu báo cáo."""

    bam = Signal()

    def __init__(self, mau: bc.MauBaoCao, parent=None):
        super().__init__(parent)
        self.mau = mau
        self.chon = False
        self.re = False
        self.setFixedHeight(84)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def enterEvent(self, _):
        self.re = True
        self.update()

    def leaveEvent(self, _):
        self.re = False
        self.update()

    def mousePressEvent(self, _):
        self.bam.emit()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        d = duong_vat(r, 10, "tl br")
        p.fillPath(d, Q(Mau.VANG, 24) if self.chon else (Q(Mau.NEN_NOI) if self.re else Q(Mau.NEN_SAU)))
        p.setPen(QPen(Q(Mau.VANG if self.chon else (Mau.VIEN_SANG if self.re else Mau.VIEN)), 1))
        p.drawPath(d)
        if self.chon:
            p.fillRect(QRectF(r.left(), r.top() + 14, 4, r.height() - 28), Q(Mau.VANG))
        p.setFont(phong(PHONG_TIEU_DE, 11, QFont.Weight.Bold, gian=1.2))
        p.setPen(Q(Mau.VANG if self.chon else Mau.CHU_MO))
        p.drawText(QRectF(18, 10, 120, 18), Qt.AlignmentFlag.AlignVCenter, "MẪU " + self.mau.ma.split("-")[-1])
        p.setPen(Q(Mau.CHU_MO))
        p.drawText(QRectF(r.right() - 220, 10, 206, 18), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight,
                   " · ".join(bc.KY[k].upper() for k in self.mau.ky_ho_tro))
        p.setFont(phong(PHONG_TIEU_DE, 15, QFont.Weight.DemiBold))
        p.setPen(Q(Mau.CHU))
        p.drawText(QRectF(18, 28, r.width() - 30, 24), Qt.AlignmentFlag.AlignVCenter, hoa(self.mau.ten))
        p.setFont(phong(co=12.5))
        p.setPen(Q(Mau.CHU_PHU))
        p.drawText(QRectF(18, 52, r.width() - 32, 26), Qt.AlignmentFlag.AlignVCenter,
                   p.fontMetrics().elidedText(self.mau.mo_ta, Qt.TextElideMode.ElideRight, int(r.width() - 32)))


class ManHinhBaoCao(ManHinh):
    MA = "BÁO CÁO CẤP TRÊN"
    TIEU_DE = "Báo cáo"
    MO_TA = "Chọn mẫu, chọn kỳ báo cáo, xem trước rồi xuất ra file Excel hoặc Word để gửi tiểu đoàn"

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        canh_bao = _DaiCanhBao("BIỂU MẪU TẠM THỜI — sẽ thay bằng biểu mẫu thống nhất khi có mẫu chính thức của đơn vị")
        self.bo.addWidget(canh_bao)

        hang = QHBoxLayout()
        hang.setSpacing(16)
        self.khung_mau = KhungVat("Mẫu báo cáo")
        self.khung_mau.setFixedWidth(400)
        self.the: list[TheMau] = []
        for m in bc.DANH_SACH:
            t = TheMau(m)
            t.bam.connect(lambda t=t: self.chon_mau(t))
            self.the.append(t)
            self.khung_mau.noi_dung.addWidget(t)
        self.khung_mau.noi_dung.addStretch(1)
        self.nhan_tm = nhan("", phong(co=12.5), Mau.CHU_MO, True)
        self.khung_mau.noi_dung.addWidget(self.nhan_tm)
        hang.addWidget(self.khung_mau, 0, Qt.AlignmentFlag.AlignTop)

        phai = QVBoxLayout()
        phai.setSpacing(16)
        self.khung_ts = KhungVat("Thông tin báo cáo", nhan_manh=True)
        f = self.khung_ts.noi_dung
        self.chon_ky = BoChon([bc.KY[k] for k in bc.KY])
        self.chon_ky.doi.connect(lambda _: self.xem_truoc())
        self.o_ngay = o_ngay()
        self.o_ngay.dateChanged.connect(lambda _: self.xem_truoc())
        self.o_nguoi_lap = QLineEdit()
        self.o_nguoi_ky = QLineEdit()
        dong1 = QHBoxLayout()
        dong1.setSpacing(14)
        dong1.addWidget(truong("Kỳ báo cáo", self.chon_ky))
        dong1.addWidget(truong("Ngày trong kỳ", self.o_ngay))
        dong1.addWidget(truong("Người lập", self.o_nguoi_lap), 1)
        dong1.addWidget(truong("Người ký (đại đội trưởng)", self.o_nguoi_ky), 1)
        f.addLayout(dong1)
        nut = QHBoxLayout()
        nut.setSpacing(10)
        self.nut_excel = NutLenh("Xuất Excel", "chinh", "▤")
        self.nut_word = NutLenh("Xuất Word", "phu", "▥")
        self.nut_excel.clicked.connect(lambda: self.xuat("xlsx"))
        self.nut_word.clicked.connect(lambda: self.xuat("docx"))
        nut.addStretch(1)
        nut.addWidget(self.nut_word)
        nut.addWidget(self.nut_excel)
        f.addLayout(nut)
        phai.addWidget(self.khung_ts)

        self.khung_xt = KhungVat("Xem trước")
        self.nhan_xt = nhan("", phong_nhan(10.5), Mau.VANG)
        self.khung_xt.thanh_tieu_de.addWidget(self.nhan_xt)
        self.tieu_de_bc = nhan("", phong(PHONG_TIEU_DE, 18, QFont.Weight.Bold, gian=1), Mau.CHU)
        self.tieu_de_bc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.phu_de_bc = nhan("", phong(co=14), Mau.CHU_PHU)
        self.phu_de_bc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.bang = tao_bang(["—"], None, 34)
        self.ghi_chu_bc = nhan("", phong(co=12.5), Mau.CHU_PHU, True)
        self.khung_xt.noi_dung.addWidget(self.tieu_de_bc)
        self.khung_xt.noi_dung.addWidget(self.phu_de_bc)
        self.khung_xt.noi_dung.addWidget(self.bang, 1)
        self.khung_xt.noi_dung.addWidget(self.ghi_chu_bc)
        self.khung_xt.setMinimumHeight(520)
        phai.addWidget(self.khung_xt, 1)
        hang.addLayout(phai, 1)
        self.bo.addLayout(hang, 1)
        self.mau_chon: bc.MauBaoCao = bc.DANH_SACH[0]
        self.the[0].chon = True

    def lam_moi(self):
        nd = self.kho.nguoi_dung or {}
        if not self.o_nguoi_ky.text():
            self.o_nguoi_ky.setText(nd.get("ho_ten", ""))
        self.nhan_tm.setText(f"File báo cáo được lưu trong thư mục:\n{thu_muc_bao_cao()}")
        self.xem_truoc()

    def chon_mau(self, the: TheMau):
        for t in self.the:
            t.chon = t is the
            t.update()
        self.mau_chon = the.mau
        ky = list(bc.KY)
        if ky[self.chon_ky.chon] not in the.mau.ky_ho_tro:
            self.chon_ky.chon = ky.index(the.mau.ky_ho_tro[0])
            self.chon_ky.update()
        self.xem_truoc()

    def tham_so(self) -> bc.ThamSoBaoCao:
        ky = list(bc.KY)[self.chon_ky.chon]
        if ky not in self.mau_chon.ky_ho_tro:
            ky = self.mau_chon.ky_ho_tro[0]
        return bc.ThamSoBaoCao(ky=ky, ngay=ngay_tu_o(self.o_ngay), nguoi_lap=self.o_nguoi_lap.text().strip(),
                               nguoi_ky=self.o_nguoi_ky.text().strip())

    def xem_truoc(self):
        ts = self.tham_so()
        bang = self.mau_chon.lap(self.kho, ts)
        self.nhan_xt.setText(f"{len(bang.hang)} DÒNG")
        self.tieu_de_bc.setText(bang.tieu_de)
        self.phu_de_bc.setText(f"{bang.don_vi} — {bang.phu_de}")
        hang = bang.hang + ([bang.hang_tong] if bang.hang_tong else [])
        self.bang.clear()
        self.bang.setColumnCount(len(bang.cot))
        self.bang.setHorizontalHeaderLabels([c.upper() for c in bang.cot])
        self.bang.setRowCount(len(hang))
        for r, h in enumerate(hang):
            tong = bang.hang_tong is not None and r == len(hang) - 1
            for c, gt in enumerate(h):
                self.bang.setItem(r, c, o_bang(gt, Mau.VANG if tong else (Mau.CHU if c < 2 else Mau.CHU_PHU),
                                               phong(co=13.5, dam=QFont.Weight.Bold if tong else QFont.Weight.Normal)))
        self.bang.resizeColumnsToContents()
        for c in range(self.bang.columnCount()):
            self.bang.setColumnWidth(c, min(self.bang.columnWidth(c) + 16, 320))
        self.bang.setToolTip(self.mau_chon.mo_ta)
        self.ghi_chu_bc.setText("\n".join(g if len(g) < 400 else g[:400] + "…" for g in bang.ghi_chu))

    def xuat(self, dinh_dang: str):
        ts = self.tham_so()
        bang = self.mau_chon.lap(self.kho, ts)
        tu, _ = ts.khoang()
        ten = f"{self.mau_chon.ma}_{ts.ky}_{tu:%Y%m%d}_{datetime.now():%H%M%S}.{dinh_dang}"
        duong = thu_muc_bao_cao() / ten
        (xuat_excel if dinh_dang == "xlsx" else xuat_word)(bang, ts, duong)
        self.bao(f"Đã xuất {ten}")
        if sys.platform == "win32" and not os.environ.get("CDNT_KHONG_MO_FILE"):
            os.startfile(str(duong))  # noqa: S606 – mở bằng Excel / Word cài sẵn trên máy
        elif sys.platform.startswith("linux") and os.environ.get("CDNT_MO_FILE"):
            subprocess.Popen(["xdg-open", str(duong)])


class _DaiCanhBao(QWidget):
    def __init__(self, van_ban: str, parent=None):
        super().__init__(parent)
        self.van_ban = van_ban
        self.setFixedHeight(40)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.fillRect(r, Q(Mau.VANG, 18))
        ve_soc(p, QRectF(r.left(), r.top(), 54, r.height()), Q(Mau.VANG, 170), 10, 4)
        p.setPen(QPen(Q(Mau.VANG_TOI), 1))
        p.drawRect(r)
        p.setPen(Q(Mau.VANG))
        p.setFont(phong_nhan(11))
        p.drawText(r.adjusted(70, 0, -10, 0), Qt.AlignmentFlag.AlignVCenter, self.van_ban)
