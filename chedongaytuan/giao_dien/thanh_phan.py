"""Thành phần giao diện dùng chung: logo, biểu tượng, thẻ, nút, nhãn trạng thái, bộ chọn, cột mục, thông báo."""

from __future__ import annotations

import math
from functools import lru_cache

from PySide6.QtCore import (QByteArray, QEasingCurve, QPointF, QPropertyAnimation, QRectF, QSize, Qt, QTimer,
                            QVariantAnimation, Signal)
from PySide6.QtGui import QFont, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from chedongaytuan.cau_hinh import thu_muc_tai_nguyen
from chedongaytuan.giao_dien import am_thanh
from chedongaytuan.giao_dien.chu_de import DAM, VUA, Mau, phong, phong_tieu_de

Q = Mau.q
_MAU_GOC_SVG = "#4A4842"  # màu nét trong các file .svg, thay khi vẽ


# =============================================================================== biểu tượng
@lru_cache(maxsize=None)
def _svg(ten: str, mau: str) -> QSvgRenderer:
    chu = (thu_muc_tai_nguyen() / "bieu_tuong" / f"{ten}.svg").read_text(encoding="utf-8")
    return QSvgRenderer(QByteArray(chu.replace(_MAU_GOC_SVG, mau).encode()))


def ve_bieu_tuong(p: QPainter, ten: str, r: QRectF, mau: str = Mau.CHU) -> None:
    _svg(ten, mau).render(p, r)


def bieu_tuong(ten: str, mau: str = Mau.CHU, co: int = 20) -> QIcon:
    anh = QPixmap(co * 3, co * 3)  # vẽ lớn để vẫn nét trên màn hình phóng to
    anh.fill(Qt.GlobalColor.transparent)
    p = QPainter(anh)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    ve_bieu_tuong(p, ten, QRectF(anh.rect()), mau)
    p.end()
    return QIcon(anh)


class Logo(QWidget):
    """Logo: ô vàng bo tròn, ngôi sao trắng cánh mềm."""

    def __init__(self, co: int = 40, parent=None):
        super().__init__(parent)
        self.setFixedSize(co, co)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        co = self.width()
        nen = QLinearGradient(0, 0, co, co)
        nen.setColorAt(0, Q("#F8D35A"))
        nen.setColorAt(1, Q("#E9B21C"))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(nen)
        p.drawRoundedRect(QRectF(0, 0, co, co), co * 0.3, co * 0.3)
        sao = QPainterPath()
        tam = QPointF(co / 2, co * 0.52)
        for i in range(10):
            r = co * (0.25 if i % 2 == 0 else 0.125)
            a = math.radians(-90 + i * 36)
            d = QPointF(tam.x() + r * math.cos(a), tam.y() + r * math.sin(a))
            sao.moveTo(d) if i == 0 else sao.lineTo(d)
        sao.closeSubpath()
        p.setBrush(Q(Mau.THE))
        p.setPen(QPen(Q(Mau.THE), co * 0.09, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                      Qt.PenJoinStyle.RoundJoin))  # viền tròn làm mềm đầu cánh sao
        p.drawPath(sao)


# =============================================================================== chữ, thẻ, ô nhập
def nhan(van_ban: str = "", font: QFont | None = None, mau: str = Mau.CHU, xuong_dong: bool = False) -> QLabel:
    lb = QLabel(van_ban)
    lb.setFont(font or phong())
    lb.setStyleSheet(f"color: {mau};")
    lb.setWordWrap(xuong_dong)
    return lb


class The(QFrame):
    """Thẻ trắng bo góc; ``noi_dung`` là nơi thêm thành phần."""

    def __init__(self, tieu_de: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("the")
        self.noi_dung = QVBoxLayout(self)
        self.noi_dung.setContentsMargins(24, 20, 24, 20)
        self.noi_dung.setSpacing(14)
        if tieu_de:
            self.noi_dung.addWidget(nhan(tieu_de, phong(18, DAM)))


def truong(ten: str, o: QWidget, ghi_chu: str = "") -> QWidget:
    """Nhãn phía trên một ô nhập."""
    w = QWidget()
    bo = QVBoxLayout(w)
    bo.setContentsMargins(0, 0, 0, 0)
    bo.setSpacing(6)
    bo.addWidget(nhan(ten, phong(15, VUA), Mau.CHU_PHU))
    bo.addWidget(o)
    if ghi_chu:
        bo.addWidget(nhan(ghi_chu, phong(14), Mau.CHU_MO, True))
    return w


# =============================================================================== nút
class Nut(QPushButton):
    """Kiểu: ``chinh`` (vàng, mỗi màn hình chỉ một nút), ``phu`` (trắng viền xám), ``mo`` (không viền)."""

    def __init__(self, van_ban: str, kieu: str = "phu", hinh: str = "", parent=None):
        super().__init__(van_ban, parent)
        self.setProperty("kieu", kieu)
        self.setProperty("tron", not van_ban)
        self.setFont(phong(15, DAM if kieu == "chinh" else VUA))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAutoDefault(False)
        self.pressed.connect(lambda: am_thanh.phat("bam"))
        if hinh:
            self.setIcon(bieu_tuong(hinh))
            self.setIconSize(QSize(20, 20))


# =============================================================================== nhãn trạng thái
class NhanTrangThai(QLabel):
    """Nhãn nhỏ bo tròn có nền nhạt: "Đã chốt", "Chưa chốt"."""

    def __init__(self):
        super().__init__()
        self.setFont(phong(14, DAM))

    def dat(self, van_ban: str, tot: bool) -> None:
        self.setText(van_ban)
        chu, nen = (Mau.XANH, Mau.XANH_NHAT) if tot else (Mau.CAM, Mau.CAM_NHAT)
        self.setStyleSheet(f"color: {chu}; background: {nen}; border-radius: 13px; padding: 4px 12px;")


# =============================================================================== bộ chọn
class BoChon(QWidget):
    """Dãy lựa chọn liền nhau; nền vàng trượt tới mục được chọn. ``chon = -1``: chưa chọn mục nào."""

    doi = Signal(int)
    CAO = 42

    def __init__(self, muc: list[str], parent=None):
        super().__init__(parent)
        self.muc = muc
        self.chon = 0
        self._re = -1
        self._vung = QRectF()
        self._truot = QVariantAnimation(self, duration=180)
        self._truot.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._truot.valueChanged.connect(self._dat_vung)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFont(phong(15, VUA))
        self._tinh()

    def _tinh(self):
        fm = self.fontMetrics()
        self._o = []
        x = 4.0
        for m in self.muc:
            w = fm.horizontalAdvance(m) + 32
            self._o.append(QRectF(x, 4, w, self.CAO - 8))
            x += w
        self.setFixedSize(round(x) + 4, self.CAO)
        self._vung = self._o[self.chon] if 0 <= self.chon < len(self._o) else QRectF()

    def _dat_vung(self, v):
        self._vung = v
        self.update()

    def dat_muc(self, muc: list[str]) -> None:
        self.muc = muc
        self.chon = min(self.chon, len(muc) - 1)
        self._tinh()
        self.update()

    def dat_chon(self, i: int) -> None:
        """Đổi mục chọn bằng mã, không phát tín hiệu."""
        self._truot.stop()
        self.chon = i
        self._dat_vung(self._o[i] if i >= 0 else QRectF())

    def bam(self, i: int) -> None:
        if not 0 <= i < len(self.muc) or i == self.chon:
            return
        cu, self.chon = self.chon, i
        self._truot.stop()
        self._truot.setStartValue(self._o[cu] if cu >= 0 else self._o[i])
        self._truot.setEndValue(self._o[i])
        self._truot.start()
        am_thanh.phat("chuyen_muc")
        self.doi.emit(i)

    def _tai(self, x: float) -> int:
        return next((i for i, r in enumerate(self._o) if r.left() <= x < r.right()), -1)

    def mouseMoveEvent(self, e):
        self._re = self._tai(e.position().x())
        self.update()

    def leaveEvent(self, _):
        self._re = -1
        self.update()

    def mousePressEvent(self, e):
        self.bam(self._tai(e.position().x()))

    def keyPressEvent(self, e):
        buoc = {Qt.Key.Key_Left: -1, Qt.Key.Key_Right: 1}.get(e.key())
        if buoc is None:
            super().keyPressEvent(e)
        else:
            self.bam(max(0, self.chon + buoc))

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(Q(Mau.CHU_MO if self.hasFocus() else Mau.VIEN), 1))
        p.setBrush(Q(Mau.NEN_BEN))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 13, 13)
        p.setPen(Qt.PenStyle.NoPen)
        if not self._vung.isEmpty():
            p.setBrush(Q(Mau.VANG if self.isEnabled() else Mau.VIEN_DAM))
            p.drawRoundedRect(self._vung, 10, 10)
        for i, (m, r) in enumerate(zip(self.muc, self._o)):
            if i == self._re and i != self.chon:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(Q(Mau.THE))
                p.drawRoundedRect(r, 10, 10)
            p.setPen(Q(Mau.CHU if self.isEnabled() else Mau.CHU_MO))
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, m)


# =============================================================================== cột mục
class CotMuc(QWidget):
    """Các mục bên trái: biểu tượng + tên; nền vàng nhạt trượt tới mục đang mở."""

    chon = Signal(int)
    CAO = 52

    def __init__(self, muc: list[tuple[str, str]], parent=None):
        super().__init__(parent)
        self.muc = muc
        self.dang_chon = 0
        self._re = -1
        self._y = 0.0
        self._truot = QVariantAnimation(self, duration=200)
        self._truot.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._truot.valueChanged.connect(self._dat_y)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(self.CAO * len(muc))

    def _dat_y(self, y):
        self._y = float(y)
        self.update()

    def dat_chon(self, i: int) -> None:
        self.dang_chon = i
        self._truot.stop()
        self._truot.setStartValue(self._y)
        self._truot.setEndValue(float(i * self.CAO))
        self._truot.start()

    def mouseMoveEvent(self, e):
        self._re = int(e.position().y() // self.CAO)
        self.update()

    def leaveEvent(self, _):
        self._re = -1
        self.update()

    def mousePressEvent(self, e):
        i = int(e.position().y() // self.CAO)
        if 0 <= i < len(self.muc):
            am_thanh.phat("chuyen_muc")
            self.chon.emit(i)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)

        def nen(y: float, mau: str):
            p.setBrush(Q(mau))
            p.drawRoundedRect(QRectF(12, y + 3, self.width() - 24, self.CAO - 6), 12, 12)

        if self._re >= 0 and self._re != self.dang_chon:
            nen(self._re * self.CAO, Mau.VIEN)
        nen(self._y, Mau.VANG_NHAT)
        for i, (hinh, ten) in enumerate(self.muc):
            y = i * self.CAO
            chon = i == self.dang_chon
            mau = Mau.CHU if chon else Mau.CHU_PHU
            ve_bieu_tuong(p, hinh, QRectF(26, y + (self.CAO - 22) / 2, 22, 22), mau)
            p.setFont(phong(16, DAM if chon else VUA))
            p.setPen(Q(mau))
            p.drawText(QRectF(60, y, self.width() - 72, self.CAO), Qt.AlignmentFlag.AlignVCenter, ten)
            p.setPen(Qt.PenStyle.NoPen)


# =============================================================================== chỉ số
class ChiSo(QWidget):
    """Một con số lớn kèm tên."""

    def __init__(self, ten: str, mau: str = Mau.CHU):
        super().__init__()
        bo = QVBoxLayout(self)
        bo.setContentsMargins(0, 0, 0, 0)
        bo.setSpacing(0)
        self.so = nhan("0", phong_tieu_de(44), mau)
        bo.addWidget(self.so)
        bo.addWidget(nhan(ten, phong(15), Mau.CHU_PHU))

    def dat(self, gia_tri: int) -> None:
        self.so.setText(str(gia_tri))


# =============================================================================== thông báo nhanh
class ThongBaoNhanh(QLabel):
    """Thông báo nổi phía trên, tự ẩn."""

    def __init__(self, cha: QWidget):
        super().__init__(cha)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setFont(phong(15, VUA))
        self._mo = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._mo)
        self._hien = QPropertyAnimation(self._mo, b"opacity", self)
        self._hien.finished.connect(lambda: self._mo.opacity() < 0.01 and self.hide())
        self._an = QTimer(self, singleShot=True, interval=3500)
        self._an.timeout.connect(lambda: self._chay(0.0, 350))
        self.hide()

    def _chay(self, dich: float, ms: int):
        self._hien.stop()
        self._hien.setDuration(ms)
        self._hien.setStartValue(self._mo.opacity())
        self._hien.setEndValue(dich)
        self._hien.start()

    def bao(self, van_ban: str, loi: bool = False) -> None:
        self.setText(van_ban)
        self.setStyleSheet(f"background: {Mau.DO if loi else Mau.CHU}; color: {Mau.THE}; border-radius: 12px; padding: 12px 20px;")
        self.adjustSize()
        self.move((self.parentWidget().width() - self.width()) // 2, 20)
        self.raise_()
        am_thanh.phat("loi" if loi else "thanh_cong")
        self._mo.setOpacity(0.0)
        self.show()
        self._chay(1.0, 180)
        self._an.start()


def hang(*thanh_phan: QWidget, gian: int = 12) -> QHBoxLayout:
    """Xếp các thành phần trên một hàng, căn trái."""
    bo = QHBoxLayout()
    bo.setSpacing(gian)
    for w in thanh_phan:
        bo.addWidget(w)
    bo.addStretch(1)
    return bo
