"""06 – Báo cáo: chọn mẫu, kỳ báo cáo, điền thể thức, xem trước dạng trang giấy rồi xuất Excel / Word."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from datetime import datetime

from PySide6.QtCore import QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QFont, QPainter, QPen
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QTextBrowser, QVBoxLayout, QWidget

from chedongaytuan import bao_cao as bc
from chedongaytuan.bao_cao.excel import xuat_excel
from chedongaytuan.bao_cao.html import xuat_html
from chedongaytuan.bao_cao.word import xuat_word
from chedongaytuan.cau_hinh import thu_muc_bao_cao
from chedongaytuan.giao_dien.chu_de import PHONG_TIEU_DE, Mau, phong, phong_nhan
from chedongaytuan.giao_dien.man_hinh.co_so import ManHinh, ngay_tu_o, o_ngay
from chedongaytuan.giao_dien.thanh_phan import BoChon, KhungVat, NutLenh, duong_vat, hoa, nhan, truong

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
        p.drawText(QRectF(18, 28, r.width() - 30, 24), Qt.AlignmentFlag.AlignVCenter,
                   p.fontMetrics().elidedText(hoa(self.mau.ten), Qt.TextElideMode.ElideRight, int(r.width() - 32)))
        p.setFont(phong(co=12.5))
        p.setPen(Q(Mau.CHU_PHU))
        p.drawText(QRectF(18, 52, r.width() - 32, 26), Qt.AlignmentFlag.AlignVCenter,
                   p.fontMetrics().elidedText(self.mau.mo_ta, Qt.TextElideMode.ElideRight, int(r.width() - 32)))


class TrangGiay(QWidget):
    """Bản xem trước: một trang giấy trắng đúng tỷ lệ A4 (dọc / ngang), co theo bề rộng chỗ trống."""

    MM = 96 / 25.4  # điểm ảnh trên một milimét ở tỷ lệ 1:1

    def __init__(self, parent=None):
        super().__init__(parent)
        bo = QHBoxLayout(self)
        bo.setContentsMargins(14, 14, 14, 14)
        self.giay = QTextBrowser()
        self.giay.setObjectName("trangGiay")
        self.giay.setOpenLinks(False)
        self.giay.setStyleSheet("QTextBrowser#trangGiay { background: #FFFFFF; color: #000000; border: none; }")
        bo.addStretch(1)
        bo.addWidget(self.giay)
        bo.addStretch(1)
        self.vb: bc.VanBanBaoCao | None = None
        self.ts: bc.ThamSoBaoCao | None = None

    def dat(self, vb: bc.VanBanBaoCao, ts: bc.ThamSoBaoCao) -> None:
        self.vb, self.ts = vb, ts
        self._ve()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._ve()

    def _ve(self) -> None:
        if self.vb is None:
            return
        rong_mm, le_mm = (297, 20) if self.vb.ngang else (210, 22)
        ty = min(1.0, max(0.45, (self.width() - 28) / (rong_mm * self.MM)))
        self.giay.setFixedWidth(round(rong_mm * self.MM * ty))
        self.giay.document().setDocumentMargin(le_mm * self.MM * ty)
        html = re.sub(r"(\d+(?:\.\d+)?)pt\b", lambda m: f"{float(m.group(1)) * ty:.1f}pt",
                      xuat_html(self.vb, self.ts))
        cuon = self.giay.verticalScrollBar().value()
        self.giay.setHtml(html)
        self.giay.verticalScrollBar().setValue(cuon)

    def van_ban(self) -> str:
        return self.giay.toPlainText()


class ManHinhBaoCao(ManHinh):
    MA = "BÁO CÁO CẤP TRÊN"
    TIEU_DE = "Báo cáo"
    MO_TA = "Chọn mẫu và kỳ báo cáo, xem trước trang giấy rồi xuất ra file Excel hoặc Word để gửi cấp trên"

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        hang = QHBoxLayout()
        hang.setSpacing(16)
        self.khung_mau = KhungVat("Mẫu báo cáo")
        self.khung_mau.setFixedWidth(380)
        self.the: list[TheMau] = []
        for m in bc.DANH_SACH:
            t = TheMau(m)
            t.bam.connect(lambda t=t: self.chon_mau(t))
            self.the.append(t)
            self.khung_mau.noi_dung.addWidget(t)
        self.khung_mau.noi_dung.addStretch(1)
        self.nhan_tm = nhan("", phong(co=12.5), Mau.CHU_MO, True)
        self.khung_mau.noi_dung.addWidget(self.nhan_tm)
        hang.addWidget(self.khung_mau)

        phai = QVBoxLayout()
        phai.setSpacing(16)
        self.khung_ts = KhungVat("Thông tin văn bản", nhan_manh=True)
        f = self.khung_ts.noi_dung
        self.chon_ky = BoChon([bc.KY[k] for k in bc.KY])
        self.chon_ky.doi.connect(lambda _: self.xem_truoc())
        self.o_ngay = o_ngay()
        self.o_ngay.dateChanged.connect(lambda _: self.xem_truoc())
        self.o_ngay_ky = o_ngay()
        self.o_ngay_ky.dateChanged.connect(lambda _: self.xem_truoc())
        self.o_so = QLineEdit()
        self.o_so.setPlaceholderText("Để trống để ghi tay")
        self.o_dia_danh = QLineEdit()
        self.o_dia_danh.setPlaceholderText("Ví dụ: Hà Nội")
        self.o_nguoi_ky = QLineEdit()
        self.o_chuc_vu = QLineEdit()
        self.o_noi_nhan = QLineEdit()
        for o in (self.o_so, self.o_dia_danh, self.o_nguoi_ky, self.o_chuc_vu, self.o_noi_nhan):
            o.textEdited.connect(lambda _: self._hen_gio.start())
        self._hen_gio = QTimer(self, singleShot=True, interval=450)
        self._hen_gio.timeout.connect(self.xem_truoc)
        dong1 = QHBoxLayout()
        dong1.setSpacing(14)
        dong1.addWidget(truong("Kỳ báo cáo", self.chon_ky))
        dong1.addWidget(truong("Ngày trong kỳ", self.o_ngay))
        dong1.addWidget(truong("Số văn bản", self.o_so), 1)
        dong1.addWidget(truong("Địa danh", self.o_dia_danh), 1)
        dong1.addWidget(truong("Ngày ký", self.o_ngay_ky))
        f.addLayout(dong1)
        dong2 = QHBoxLayout()
        dong2.setSpacing(14)
        dong2.addWidget(truong("Chức vụ người ký", self.o_chuc_vu), 1)
        dong2.addWidget(truong("Cấp bậc, họ tên người ký", self.o_nguoi_ky), 1)
        dong2.addWidget(truong("Nơi nhận (cách nhau dấu chấm phẩy)", self.o_noi_nhan), 2)
        f.addLayout(dong2)
        nut = QHBoxLayout()
        nut.setSpacing(10)
        self.nhan_the_thuc = nhan("Phông Times New Roman, cỡ chữ 14 · khổ A4", phong(co=12.5), Mau.CHU_MO)
        self.nut_excel = NutLenh("Xuất Excel", "chinh", "▤")
        self.nut_word = NutLenh("Xuất Word", "phu", "▥")
        self.nut_excel.clicked.connect(lambda: self.xuat("xlsx"))
        self.nut_word.clicked.connect(lambda: self.xuat("docx"))
        nut.addWidget(self.nhan_the_thuc)
        nut.addStretch(1)
        nut.addWidget(self.nut_word)
        nut.addWidget(self.nut_excel)
        f.addLayout(nut)
        phai.addWidget(self.khung_ts)

        self.khung_xt = KhungVat("Xem trước")
        self.nhan_xt = nhan("", phong_nhan(10.5), Mau.VANG)
        self.khung_xt.thanh_tieu_de.addWidget(self.nhan_xt)
        self.trang = TrangGiay()
        self.khung_xt.noi_dung.addWidget(self.trang, 1)
        self.khung_xt.setMinimumHeight(480)
        phai.addWidget(self.khung_xt, 1)
        hang.addLayout(phai, 1)
        self.bo.addLayout(hang, 1)
        self.mau_chon: bc.MauBaoCao = bc.DANH_SACH[0]
        self.the[0].chon = True

    def lam_moi(self):
        nd = self.kho.nguoi_dung or {}
        if not self.o_nguoi_ky.text():
            ho_ten, cap_bac = nd.get("ho_ten", ""), nd.get("cap_bac", "")
            self.o_nguoi_ky.setText(ho_ten if ho_ten.startswith(cap_bac) else f"{cap_bac} {ho_ten}")
        if not self.o_dia_danh.text():
            self.o_dia_danh.setText(self.kho.doc("bao_cao_dia_danh"))
        if not self.o_chuc_vu.text():
            self.o_chuc_vu.setText(self.kho.doc("bao_cao_chuc_vu_ky", nd.get("chuc_vu") or "Đại đội trưởng"))
        if not self.o_noi_nhan.text():
            ky_hieu = self.kho.dai_doi().get("ky_hieu", "")
            mac_dinh = f"{self.kho.doc('ten_cap_tren') or 'Cấp trên'}; Lưu: VT, {ky_hieu}"
            self.o_noi_nhan.setText(self.kho.doc("bao_cao_noi_nhan", mac_dinh))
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
        noi_nhan = [x.strip() for x in self.o_noi_nhan.text().split(";") if x.strip()]
        return bc.ThamSoBaoCao(ky=ky, ngay=ngay_tu_o(self.o_ngay), so_van_ban=self.o_so.text().strip(),
                               dia_danh=self.o_dia_danh.text().strip(), ngay_ky=ngay_tu_o(self.o_ngay_ky),
                               chuc_vu_ky=self.o_chuc_vu.text().strip() or "Đại đội trưởng",
                               nguoi_ky=self.o_nguoi_ky.text().strip(), noi_nhan=noi_nhan or None)

    def xem_truoc(self):
        ts = self.tham_so()
        vb = self.mau_chon.lap(self.kho, ts)
        self.nhan_xt.setText(f"{self.mau_chon.ma} · {'KHỔ NGANG' if vb.ngang else 'KHỔ DỌC'} · "
                             f"{len(vb.bang())} BẢNG")
        self.trang.dat(vb, ts)

    def xuat(self, dinh_dang: str):
        ts = self.tham_so()
        self.kho.ghi("bao_cao_dia_danh", ts.dia_danh)
        self.kho.ghi("bao_cao_chuc_vu_ky", ts.chuc_vu_ky)
        self.kho.ghi("bao_cao_noi_nhan", self.o_noi_nhan.text().strip())
        vb = self.mau_chon.lap(self.kho, ts)
        tu, _ = ts.khoang()
        ten = f"{self.mau_chon.ma}_{ts.ky}_{tu:%Y%m%d}_{datetime.now():%H%M%S}.{dinh_dang}"
        duong = thu_muc_bao_cao() / ten
        (xuat_excel if dinh_dang == "xlsx" else xuat_word)(vb, ts, duong)
        self.bao(f"Đã xuất {ten}")
        if sys.platform == "win32" and not os.environ.get("CDNT_KHONG_MO_FILE"):
            os.startfile(str(duong))  # noqa: S606 – mở bằng Excel / Word cài sẵn trên máy
        elif sys.platform.startswith("linux") and os.environ.get("CDNT_MO_FILE"):
            subprocess.Popen(["xdg-open", str(duong)])
