"""Bộ thành phần giao diện tự vẽ: khung vát góc, nút lệnh, thẻ chỉ số, thanh đoạn, điều hướng, huy hiệu...

Tất cả vẽ bằng QPainter – không dùng ảnh, icon hay tài nguyên ngoài.
"""

from __future__ import annotations

import math
from datetime import datetime

from PySide6.QtCore import (QEasingCurve, QPointF, QRectF, QSize, Qt, QTimer, QVariantAnimation, Signal,
                            QPropertyAnimation, QAbstractAnimation)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QFont, QLinearGradient, QPainter, QPainterPath,
                           QPen, QPolygonF, QRadialGradient)
from PySide6.QtWidgets import (QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
                               QStackedWidget, QStyle, QStyledItemDelegate, QStyleOptionViewItem, QVBoxLayout,
                               QWidget)

from chedongaytuan.giao_dien.chu_de import (KY_HIEU_TRANG_THAI, MAU_TRANG_THAI, PHONG_HUY_HIEU, PHONG_TIEU_DE, Mau,
                                            phong, phong_nhan, phong_so)

Q = Mau.q


# =============================================================================== hình học
def duong_vat(r: QRectF, vat: float, goc: str = "tl-br") -> QPainterPath:
    """Hình chữ nhật vát góc 45°. ``goc`` gồm các góc bị vát: tl, tr, br, bl."""
    tl, tr, br, bl = (("tl" in goc) * vat, ("tr" in goc) * vat, ("br" in goc) * vat, ("bl" in goc) * vat)
    p = QPainterPath()
    p.moveTo(r.left() + tl, r.top())
    p.lineTo(r.right() - tr, r.top())
    p.lineTo(r.right(), r.top() + tr)
    p.lineTo(r.right(), r.bottom() - br)
    p.lineTo(r.right() - br, r.bottom())
    p.lineTo(r.left() + bl, r.bottom())
    p.lineTo(r.left(), r.bottom() - bl)
    p.lineTo(r.left(), r.top() + tl)
    p.closeSubpath()
    return p


def ve_ngoac_goc(p: QPainter, r: QRectF, dai: float, mau: QColor, goc: str = "tr bl", day: float = 2) -> None:
    """Vẽ dấu ngoặc góc kiểu kính ngắm."""
    p.save()
    p.setPen(QPen(mau, day, Qt.PenStyle.SolidLine, Qt.PenCapStyle.SquareCap))
    if "tl" in goc:
        p.drawLine(QPointF(r.left(), r.top() + dai), r.topLeft())
        p.drawLine(r.topLeft(), QPointF(r.left() + dai, r.top()))
    if "tr" in goc:
        p.drawLine(QPointF(r.right() - dai, r.top()), r.topRight())
        p.drawLine(r.topRight(), QPointF(r.right(), r.top() + dai))
    if "br" in goc:
        p.drawLine(QPointF(r.right(), r.bottom() - dai), r.bottomRight())
        p.drawLine(r.bottomRight(), QPointF(r.right() - dai, r.bottom()))
    if "bl" in goc:
        p.drawLine(QPointF(r.left() + dai, r.bottom()), r.bottomLeft())
        p.drawLine(r.bottomLeft(), QPointF(r.left(), r.bottom() - dai))
    p.restore()


def ve_soc(p: QPainter, r: QRectF, mau: QColor, buoc: float = 7, day: float = 2) -> None:
    """Sọc chéo kiểu vạch cảnh báo, cắt trong ``r``."""
    p.save()
    p.setClipRect(r)
    p.setPen(QPen(mau, day))
    x = r.left() - r.height()
    while x < r.right():
        p.drawLine(QPointF(x, r.bottom()), QPointF(x + r.height(), r.top()))
        x += buoc
    p.restore()


def ve_ngoi_sao(p: QPainter, tam: QPointF, ban_kinh: float, mau: QColor) -> None:
    diem = []
    for i in range(10):
        r = ban_kinh if i % 2 == 0 else ban_kinh * 0.382
        g = -math.pi / 2 + i * math.pi / 5
        diem.append(QPointF(tam.x() + r * math.cos(g), tam.y() + r * math.sin(g)))
    p.save()
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(mau)
    p.drawPolygon(QPolygonF(diem))
    p.restore()


def nhan(van_ban: str = "", font: QFont | None = None, mau: str = Mau.CHU, xuong_dong: bool = False) -> QLabel:
    lb = QLabel(van_ban)
    if font is not None:
        lb.setFont(font)
    lb.setStyleSheet(f"color: {mau}; background: transparent;")
    lb.setWordWrap(xuong_dong)
    return lb


def hoa(s: str) -> str:
    return s.upper()


# =============================================================================== huy hiệu
class HuyHieu(QWidget):
    """Huy hiệu đơn vị: khiên vát góc, sao đỏ, viền vàng."""

    def __init__(self, co: int = 44, parent=None):
        super().__init__(parent)
        self.setFixedSize(co, co)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        v = r.width() * 0.22
        khien = duong_vat(r, v, "tl tr br bl")
        g = QLinearGradient(r.topLeft(), r.bottomRight())
        g.setColorAt(0, QColor("#3A1712"))
        g.setColorAt(1, QColor("#1C0B08"))
        p.fillPath(khien, g)
        p.setPen(QPen(Q(Mau.VANG), 1.6))
        p.drawPath(khien)
        trong = r.adjusted(r.width() * 0.12, r.width() * 0.12, -r.width() * 0.12, -r.width() * 0.12)
        p.setPen(QPen(Q(Mau.VANG, 90), 1))
        p.drawPath(duong_vat(trong, v * 0.6, "tl tr br bl"))
        ve_ngoi_sao(p, r.center() + QPointF(0, r.height() * 0.03), r.width() * 0.3, Q(Mau.DO))
        ve_ngoi_sao(p, r.center() + QPointF(0, r.height() * 0.03), r.width() * 0.12, Q("#F6C75A"))


# =============================================================================== khung vát góc
class KhungVat(QFrame):
    """Tấm nội dung vát góc, có thanh tiêu đề kiểu "// MÃ  TIÊU ĐỀ" và ngoặc góc kính ngắm."""

    def __init__(self, tieu_de: str = "", ma: str = "", parent=None, le: int = 18, nhan_manh: bool = False):
        super().__init__(parent)
        self._tieu_de = tieu_de
        self._ma = ma
        self._nhan_manh = nhan_manh
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        bo = QVBoxLayout(self)
        bo.setContentsMargins(le, 14 if tieu_de else le, le, le)
        bo.setSpacing(12)
        self.thanh_tieu_de = QHBoxLayout()
        self.thanh_tieu_de.setSpacing(10)
        if tieu_de:
            self._nhan_ma = nhan(f"// {ma}" if ma else "//", phong_nhan(10.5), Mau.VANG)
            self._nhan_td = nhan(hoa(tieu_de), phong(PHONG_TIEU_DE, 14, QFont.Weight.DemiBold, gian=1.2), Mau.CHU)
            self.thanh_tieu_de.addWidget(self._nhan_ma)
            self.thanh_tieu_de.addWidget(self._nhan_td)
            self.thanh_tieu_de.addStretch(1)
            bo.addLayout(self.thanh_tieu_de)
            bo.addSpacing(6)
        self.noi_dung = QVBoxLayout()
        self.noi_dung.setSpacing(10)
        bo.addLayout(self.noi_dung, 1)

    def dat_tieu_de(self, tieu_de: str) -> None:
        self._nhan_td.setText(hoa(tieu_de))

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        duong = duong_vat(r, 14, "tl br")
        g = QLinearGradient(r.topLeft(), r.bottomLeft())
        g.setColorAt(0, Q("#171D16"))
        g.setColorAt(1, Q(Mau.NEN_TAM))
        p.fillPath(duong, g)
        p.setPen(QPen(Q(Mau.VANG_TOI if self._nhan_manh else Mau.VIEN), 1))
        p.drawPath(duong)
        if self._tieu_de:
            y = 14 + 30
            p.setPen(QPen(Q(Mau.VIEN), 1))
            p.drawLine(QPointF(18, y), QPointF(r.right() - 18, y))
            p.setPen(QPen(Q(Mau.VANG), 2))
            p.drawLine(QPointF(18, y), QPointF(58, y))
            # vạch chia nhỏ cuối đường kẻ
            p.setPen(QPen(Q(Mau.VIEN_SANG), 1))
            for i in range(5):
                x = r.right() - 18 - i * 6
                p.drawLine(QPointF(x, y - 3), QPointF(x, y))
        ve_ngoac_goc(p, r.adjusted(4, 4, -4, -4), 9, Q(Mau.VANG, 170 if self._nhan_manh else 90), "tr bl", 1.5)


# =============================================================================== nút lệnh
class NutLenh(QPushButton):
    """Nút vát góc, chữ in hoa. Kiểu: ``chinh`` (vàng đặc), ``phu`` (viền), ``nguy`` (đỏ), ``ma`` (trong suốt)."""

    def __init__(self, van_ban: str, kieu: str = "phu", ky_hieu: str = "", parent=None, nho: bool = False):
        super().__init__(van_ban, parent)
        self.kieu = kieu
        self.ky_hieu = ky_hieu
        self.nho = nho
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFont(phong(PHONG_TIEU_DE, 11.5 if nho else 12.5, QFont.Weight.DemiBold, gian=1.6, hoa=True))
        self._tien = 0.0
        self._hieu_ung = QVariantAnimation(self, duration=160, startValue=0.0, endValue=1.0)
        self._hieu_ung.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._hieu_ung.valueChanged.connect(self._cap_nhat)

    def _cap_nhat(self, v):
        self._tien = float(v)
        self.update()

    def enterEvent(self, e):
        self._hieu_ung.setDirection(QAbstractAnimation.Direction.Forward)
        self._hieu_ung.start()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._hieu_ung.setDirection(QAbstractAnimation.Direction.Backward)
        self._hieu_ung.start()
        super().leaveEvent(e)

    def sizeHint(self) -> QSize:
        fm = self.fontMetrics()
        rong = fm.horizontalAdvance(self.text().upper()) + (fm.horizontalAdvance(self.ky_hieu) + 10 if self.ky_hieu else 0)
        return QSize(rong + (28 if self.nho else 40), 30 if self.nho else 38)

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        if self.isDown():
            r.translate(0, 1)
        duong = duong_vat(r, 8 if not self.nho else 6, "tl br")
        t = self._tien
        bat = self.isEnabled()

        def tron(a: str, b: str) -> QColor:
            ca, cb = QColor(a), QColor(b)
            return QColor.fromRgbF(ca.redF() + (cb.redF() - ca.redF()) * t, ca.greenF() + (cb.greenF() - ca.greenF()) * t,
                                   ca.blueF() + (cb.blueF() - ca.blueF()) * t)

        if not bat:
            nen, vien, chu = Q(Mau.NEN_NOI), Q(Mau.VIEN), Q(Mau.CHU_MO)
        elif self.kieu == "chinh":
            nen, vien, chu = tron(Mau.VANG, "#FFC94D"), tron(Mau.VANG, "#FFD36B"), Q("#141106")
        elif self.kieu == "nguy":
            nen, vien, chu = tron(Mau.DO_TOI, Mau.DO), Q(Mau.DO), Q(Mau.CHU)
        elif self.kieu == "ma":
            nen, vien, chu = Q(Mau.VANG, int(28 * t)), Q(Mau.VANG, int(160 * t)), tron(Mau.CHU_PHU, Mau.VANG)
        else:
            nen, vien, chu = Q(Mau.VANG, int(22 + 30 * t)), tron(Mau.VIEN_SANG, Mau.VANG), tron(Mau.CHU, Mau.VANG)
        p.fillPath(duong, nen)
        p.setPen(QPen(vien, 1))
        p.drawPath(duong)
        if self.kieu == "chinh" and bat:
            # vạch sọc nhỏ ở góc phải dưới
            ve_soc(p, QRectF(r.right() - 22, r.bottom() - 6, 14, 4), Q("#141106", 120), 4, 1.2)
        p.setPen(chu)
        p.setFont(self.font())
        van_ban = self.text().upper()
        if self.ky_hieu:
            van_ban = f"{self.ky_hieu}  {van_ban}"
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, van_ban)


# =============================================================================== thanh đoạn
class ThanhDoan(QWidget):
    """Thanh tiến độ chia đoạn (kiểu băng đạn), có hiệu ứng nạp dần."""

    def __init__(self, so_doan: int = 24, mau: str = Mau.REU, cao: int = 10, parent=None):
        super().__init__(parent)
        self.so_doan = so_doan
        self.mau = mau
        self._ti_le = 0.0
        self._hien = 0.0
        self.setFixedHeight(cao)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._hieu_ung = QVariantAnimation(self, duration=700)
        self._hieu_ung.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._hieu_ung.valueChanged.connect(self._dat_hien)

    def _dat_hien(self, v):
        self._hien = float(v)
        self.update()

    def dat_ti_le(self, ti_le: float, hieu_ung: bool = True) -> None:
        self._ti_le = max(0.0, min(1.0, ti_le))
        if hieu_ung:
            self._hieu_ung.stop()
            self._hieu_ung.setStartValue(0.0)
            self._hieu_ung.setEndValue(self._ti_le)
            self._hieu_ung.start()
        else:
            self._dat_hien(self._ti_le)

    def paintEvent(self, _):
        p = QPainter(self)
        w, h = self.width(), self.height()
        khe = 2
        rong = (w - khe * (self.so_doan - 1)) / self.so_doan
        day = self._hien * self.so_doan
        for i in range(self.so_doan):
            x = i * (rong + khe)
            r = QRectF(x, 0, rong, h)
            p.fillRect(r, Q(Mau.NEN_SAU))
            p.fillRect(QRectF(x, h - 1, rong, 1), Q(Mau.VIEN))
            phan = min(1.0, max(0.0, day - i))
            if phan > 0:
                p.fillRect(QRectF(x, 0, rong * phan, h), Q(self.mau, 235 if i < int(day) else 170))


# =============================================================================== thẻ chỉ số
class TheChiSo(QWidget):
    """Thẻ chỉ số lớn (quân số, có mặt...) với hiệu ứng đếm số."""

    def __init__(self, nhan_tren: str, ma: str, mau: str = Mau.CHU, hau_to: str = "", parent=None):
        super().__init__(parent)
        self.nhan_tren = nhan_tren
        self.ma = ma
        self.mau = mau
        self.hau_to = hau_to
        self.mo_ta = ""
        self._gia_tri = 0.0
        self._hien = 0.0
        self.setMinimumHeight(140)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._hieu_ung = QVariantAnimation(self, duration=900)
        self._hieu_ung.setEasingCurve(QEasingCurve.Type.OutExpo)
        self._hieu_ung.valueChanged.connect(self._dat)
        self.thanh = ThanhDoan(20, mau, 6, self)

    def _dat(self, v):
        self._hien = float(v)
        self.update()

    def dat(self, gia_tri: float, mo_ta: str = "", ti_le: float | None = None) -> None:
        self.mo_ta = mo_ta
        self._hieu_ung.stop()
        self._hieu_ung.setStartValue(0.0)
        self._hieu_ung.setEndValue(float(gia_tri))
        self._hieu_ung.start()
        self._gia_tri = gia_tri
        self.thanh.setVisible(ti_le is not None)
        if ti_le is not None:
            self.thanh.dat_ti_le(ti_le)

    def resizeEvent(self, e):
        self.thanh.setGeometry(22, self.height() - 18, self.width() - 44, 6)
        super().resizeEvent(e)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        duong = duong_vat(r, 16, "tr")
        p.fillPath(duong, Q(Mau.NEN_TAM))
        # sọc chìm góc phải trên
        p.save()
        p.setClipPath(duong)
        ve_soc(p, QRectF(r.right() - 90, r.top(), 90, 26), Q(self.mau, 26), 8, 3)
        p.restore()
        p.setPen(QPen(Q(Mau.VIEN), 1))
        p.drawPath(duong)
        p.fillRect(QRectF(r.left(), r.top() + 14, 3, 30), Q(self.mau))
        p.setPen(Q(Mau.CHU_MO))
        p.setFont(phong_nhan(10))
        p.drawText(QRectF(22, 12, r.width() - 40, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.ma)
        p.setPen(Q(Mau.CHU_PHU))
        p.setFont(phong_nhan(11.5))
        p.drawText(QRectF(22, 28, r.width() - 40, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   hoa(self.nhan_tren))
        so = f"{self._hien:.0f}" if self.hau_to != "%" else f"{self._hien:.1f}"
        f_so = phong_so(44)
        p.setFont(f_so)
        p.setPen(Q(self.mau))
        rect_so = QRectF(20, 46, r.width() - 40, 52)
        p.drawText(rect_so, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, so)
        rong_so = p.fontMetrics().horizontalAdvance(so)
        if self.hau_to:
            p.setFont(phong(PHONG_TIEU_DE, 18, QFont.Weight.DemiBold))
            p.setPen(Q(self.mau, 160))
            p.drawText(QRectF(24 + rong_so, 60, 60, 34), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                       self.hau_to)
        p.setFont(phong(co=13))
        p.setPen(Q(Mau.CHU_PHU))
        p.drawText(QRectF(22, 96, r.width() - 40, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   p.fontMetrics().elidedText(self.mo_ta, Qt.TextElideMode.ElideRight, int(r.width() - 40)))


# =============================================================================== chip trạng thái
def ve_chip(p: QPainter, r: QRectF, van_ban: str, mau: str, dac: bool = False) -> None:
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    duong = duong_vat(r, 5, "tl br")
    p.fillPath(duong, Q(mau, 235 if dac else 34))
    p.setPen(QPen(Q(mau, 255 if dac else 150), 1))
    p.drawPath(duong)
    p.setPen(Q("#10130E") if dac else Q(mau))
    p.setFont(phong(PHONG_TIEU_DE, 11, QFont.Weight.Bold, gian=1.0))
    p.drawText(r, Qt.AlignmentFlag.AlignCenter, van_ban)
    p.restore()


class ChipTrangThai(QWidget):
    def __init__(self, van_ban: str, mau: str, dac: bool = False, parent=None):
        super().__init__(parent)
        self.van_ban, self.mau, self.dac = van_ban, mau, dac
        fm = self.fontMetrics()
        self.setFixedSize(max(44, fm.horizontalAdvance(van_ban) + 26), 22)

    def dat(self, van_ban: str, mau: str, dac: bool = False):
        self.van_ban, self.mau, self.dac = van_ban, mau, dac
        self.setFixedWidth(max(44, self.fontMetrics().horizontalAdvance(van_ban) + 26))
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        ve_chip(p, QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), self.van_ban.upper(), self.mau, self.dac)


class UyQuyenTrangThai(QStyledItemDelegate):
    """Vẽ ô kết quả chế độ thành chip màu. Dữ liệu ô: Qt.UserRole = mã trạng thái."""

    def paint(self, p: QPainter, opt: QStyleOptionViewItem, idx):
        ma = idx.data(Qt.ItemDataRole.UserRole)
        if ma is None:
            return super().paint(p, opt, idx)
        r = QRectF(opt.rect)
        if opt.state & QStyle.StateFlag.State_Selected:
            p.fillRect(r, Q(Mau.NEN_NOI))
            p.fillRect(QRectF(r.left(), r.bottom() - 2, r.width(), 2), Q(Mau.VANG))
        elif opt.state & QStyle.StateFlag.State_MouseOver:
            p.fillRect(r, Q("#161C15"))
        p.fillRect(QRectF(r.left(), r.bottom() - 1, r.width(), 1), Q(Mau.VIEN))
        chip = QRectF(0, 0, min(r.width() - 16, 76), 24)
        chip.moveCenter(r.center())
        ve_chip(p, chip, KY_HIEU_TRANG_THAI[ma], MAU_TRANG_THAI[ma], ma == "hoan_thanh")


# =============================================================================== tiêu đề trang
class TieuDeTrang(QWidget):
    """Đầu trang: mã phân hệ, tiêu đề lớn in hoa, mô tả, thước kẻ có vạch chia."""

    def __init__(self, ma: str, tieu_de: str, mo_ta: str = "", parent=None):
        super().__init__(parent)
        bo = QHBoxLayout(self)
        bo.setContentsMargins(0, 0, 0, 16)
        trai = QVBoxLayout()
        trai.setSpacing(2)
        self.nhan_ma = nhan(ma, phong_nhan(11), Mau.VANG)
        self.nhan_tieu_de = nhan(hoa(tieu_de), phong(PHONG_TIEU_DE, 30, QFont.Weight.Bold, gian=1.0), Mau.CHU)
        self.nhan_mo_ta = nhan(mo_ta, phong(co=14), Mau.CHU_PHU)
        trai.addWidget(self.nhan_ma)
        trai.addWidget(self.nhan_tieu_de)
        trai.addWidget(self.nhan_mo_ta)
        bo.addLayout(trai, 1)
        self.hanh_dong = QHBoxLayout()
        self.hanh_dong.setSpacing(10)
        bo.addLayout(self.hanh_dong)
        bo.setAlignment(self.hanh_dong, Qt.AlignmentFlag.AlignBottom)

    def paintEvent(self, _):
        p = QPainter(self)
        y = self.height() - 4
        p.setPen(QPen(Q(Mau.VIEN_SANG), 1))
        p.drawLine(0, y, self.width(), y)
        p.fillRect(QRectF(0, y - 1, 120, 3), Q(Mau.VANG))
        p.fillRect(QRectF(124, y - 1, 10, 3), Q(Mau.VANG))
        p.fillRect(QRectF(138, y - 1, 4, 3), Q(Mau.VANG))
        p.setPen(QPen(Q(Mau.VIEN_SANG), 1))
        x = self.width() - 1
        i = 0
        while x > self.width() - 240:
            p.drawLine(x, y, x, y - (7 if i % 5 == 0 else 3))
            x -= 8
            i += 1


# =============================================================================== nền lưới bản đồ
class NenLuoi(QWidget):
    """Nền lưới tọa độ kiểu bản đồ tác chiến."""

    def paintEvent(self, _):
        p = QPainter(self)
        p.fillRect(self.rect(), Q(Mau.NEN))
        o = 32
        p.setPen(QPen(Q(Mau.LUOI), 1))
        for x in range(0, self.width(), o):
            p.drawLine(x, 0, x, self.height())
        for y in range(0, self.height(), o):
            p.drawLine(0, y, self.width(), y)
        p.setPen(QPen(Q(Mau.VIEN), 1))
        for x in range(0, self.width(), o * 5):
            for y in range(0, self.height(), o * 5):
                p.drawLine(x - 4, y, x + 4, y)
                p.drawLine(x, y - 4, x, y + 4)
        # quầng sáng mờ góc trên trái
        g = QRadialGradient(QPointF(0, 0), max(self.width(), self.height()) * 0.7)
        g.setColorAt(0, Q(Mau.REU, 14))
        g.setColorAt(1, Q(Mau.REU, 0))
        p.fillRect(self.rect(), QBrush(g))


# =============================================================================== điều hướng
class DieuHuong(QWidget):
    """Danh sách phân hệ bên trái: mã số + tên. Khối vàng trượt tới mục đang chọn."""

    chon = Signal(int)
    CAO = 52

    def __init__(self, muc: list[tuple[str, str]], parent=None):
        super().__init__(parent)
        self.muc = muc
        self.dang_chon = 0
        self.re_chuot = -1
        self._y = 0.0
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(self.CAO * len(muc))
        self._hieu_ung = QVariantAnimation(self, duration=260)
        self._hieu_ung.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._hieu_ung.valueChanged.connect(lambda v: (setattr(self, "_y", float(v)), self.update()))

    def dat_chon(self, i: int, phat: bool = True) -> None:
        if i == self.dang_chon and self._y == i * self.CAO:
            return
        self._hieu_ung.stop()
        self._hieu_ung.setStartValue(self._y)
        self._hieu_ung.setEndValue(float(i * self.CAO))
        self._hieu_ung.start()
        self.dang_chon = i
        if phat:
            self.chon.emit(i)
        self.update()

    def mouseMoveEvent(self, e):
        i = int(e.position().y() // self.CAO)
        if i != self.re_chuot:
            self.re_chuot = i
            self.update()

    def leaveEvent(self, _):
        self.re_chuot = -1
        self.update()

    def mousePressEvent(self, e):
        i = int(e.position().y() // self.CAO)
        if 0 <= i < len(self.muc):
            self.dat_chon(i)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        # khối chọn trượt
        r = QRectF(12, self._y + 6, w - 24, self.CAO - 12)
        p.fillPath(duong_vat(r, 10, "tl br"), Q(Mau.VANG, 26))
        p.fillRect(QRectF(0, self._y + 10, 4, self.CAO - 20), Q(Mau.VANG))
        ve_ngoac_goc(p, r, 6, Q(Mau.VANG, 200), "tr bl", 1.5)
        for i, (ma, ten) in enumerate(self.muc):
            y = i * self.CAO
            chon = i == self.dang_chon
            re = i == self.re_chuot and not chon
            if re:
                p.fillRect(QRectF(12, y + 6, w - 24, self.CAO - 12), Q(Mau.VANG, 10))
            p.setFont(phong(PHONG_TIEU_DE, 12, QFont.Weight.Bold, gian=1))
            p.setPen(Q(Mau.VANG if chon else (Mau.CHU_PHU if re else Mau.CHU_MO)))
            p.drawText(QRectF(28, y, 30, self.CAO), Qt.AlignmentFlag.AlignVCenter, ma)
            p.setFont(phong(PHONG_TIEU_DE, 13.5, QFont.Weight.DemiBold if chon else QFont.Weight.Medium, gian=1.3))
            p.setPen(Q(Mau.CHU if chon or re else Mau.CHU_PHU))
            p.drawText(QRectF(62, y, w - 70, self.CAO), Qt.AlignmentFlag.AlignVCenter, hoa(ten))
            if chon:
                p.setPen(Q(Mau.VANG))
                p.drawText(QRectF(w - 40, y, 20, self.CAO), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, "▸")


# =============================================================================== đồng hồ
class DongHo(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(170, 48)
        self._gio = QTimer(self, interval=1000)
        self._gio.timeout.connect(self.update)
        self._gio.start()
        self.luc_co_dinh: datetime | None = None  # dùng khi chụp giao diện

    def paintEvent(self, _):
        from chedongaytuan.nghiep_vu.danh_muc import THU
        bay_gio = self.luc_co_dinh or datetime.now()
        p = QPainter(self)
        p.setFont(phong_so(14))
        p.setPen(Q(Mau.VANG))
        giay = bay_gio.strftime(":%S")
        rong_giay = p.fontMetrics().horizontalAdvance(giay) + 2
        p.drawText(QRectF(0, 0, self.width(), 26), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom, giay)
        p.setFont(phong_so(26))
        p.setPen(Q(Mau.CHU))
        p.drawText(QRectF(0, 0, self.width() - rong_giay, 28), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom,
                   bay_gio.strftime("%H:%M"))
        p.setFont(phong_nhan(10))
        p.setPen(Q(Mau.CHU_PHU))
        p.drawText(QRectF(0, 31, self.width(), 16), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                   f"{THU[bay_gio.weekday()]} · {bay_gio:%d.%m.%Y}")


# =============================================================================== chấm nhấp nháy
class ChamNhay(QWidget):
    """Chấm tròn có vòng lan tỏa – báo "đang diễn ra"."""

    def __init__(self, mau: str = Mau.REU, parent=None):
        super().__init__(parent)
        self.mau = mau
        self.setFixedSize(18, 18)
        self._pha = 0.0
        self._hieu_ung = QVariantAnimation(self, startValue=0.0, endValue=1.0, duration=1400, loopCount=-1)
        self._hieu_ung.valueChanged.connect(lambda v: (setattr(self, "_pha", float(v)), self.update()))
        self._hieu_ung.start()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = QPointF(9, 9)
        p.setPen(QPen(Q(self.mau, int(200 * (1 - self._pha))), 1.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(c, 3 + 6 * self._pha, 3 + 6 * self._pha)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(Q(self.mau))
        p.drawEllipse(c, 3.5, 3.5)


# =============================================================================== radar (màn đăng nhập)
class Radar(QWidget):
    """Màn radar quét – hiệu ứng nền màn hình đăng nhập."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._goc = 0.0
        self._hieu_ung = QVariantAnimation(self, startValue=0.0, endValue=360.0, duration=4200, loopCount=-1)
        self._hieu_ung.valueChanged.connect(lambda v: (setattr(self, "_goc", float(v)), self.update()))
        self._hieu_ung.start()
        self.diem = [(0.35, 40), (0.62, 130), (0.8, 215), (0.5, 300), (0.25, 250)]

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = QPointF(self.width() / 2, self.height() / 2)
        R = min(self.width(), self.height()) / 2 - 10
        p.setPen(QPen(Q(Mau.REU, 60), 1))
        for k in (0.25, 0.5, 0.75, 1.0):
            p.drawEllipse(c, R * k, R * k)
        p.drawLine(QPointF(c.x() - R, c.y()), QPointF(c.x() + R, c.y()))
        p.drawLine(QPointF(c.x(), c.y() - R), QPointF(c.x(), c.y() + R))
        p.setPen(QPen(Q(Mau.REU, 90), 1))
        for d in range(0, 360, 10):
            g = math.radians(d)
            dai = 10 if d % 30 == 0 else 5
            p.drawLine(QPointF(c.x() + (R - dai) * math.cos(g), c.y() + (R - dai) * math.sin(g)),
                       QPointF(c.x() + R * math.cos(g), c.y() + R * math.sin(g)))
        quet = QConicalGradient(c, -self._goc)
        quet.setColorAt(0.0, Q(Mau.REU, 140))
        quet.setColorAt(0.12, Q(Mau.REU, 0))
        quet.setColorAt(1.0, Q(Mau.REU, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(quet))
        p.drawEllipse(c, R, R)
        g = math.radians(self._goc)
        p.setPen(QPen(Q(Mau.REU, 220), 1.5))
        p.drawLine(c, QPointF(c.x() + R * math.cos(-g), c.y() + R * math.sin(-g)))
        for kc, goc in self.diem:
            lech = (self._goc - goc) % 360
            sang = max(0.0, 1 - lech / 300)
            if sang <= 0:
                continue
            gr = math.radians(goc)
            d = QPointF(c.x() + R * kc * math.cos(-gr), c.y() + R * kc * math.sin(-gr))
            p.setBrush(Q(Mau.VANG, int(255 * sang)))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(d, 3.5, 3.5)


# =============================================================================== chuyển cảnh
class _VetQuet(QWidget):
    """Lớp phủ trong suốt: một vạch sáng quét từ trên xuống khi đổi trang."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self._y = -1.0
        self._hieu_ung = QVariantAnimation(self, startValue=0.0, endValue=1.0, duration=420)
        self._hieu_ung.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self._hieu_ung.valueChanged.connect(lambda v: (setattr(self, "_y", float(v)), self.update()))
        self._hieu_ung.finished.connect(self.hide)
        self.hide()

    def chay(self):
        self.setGeometry(self.parentWidget().rect())
        self.raise_()
        self.show()
        self._hieu_ung.start()

    def paintEvent(self, _):
        p = QPainter(self)
        y = self._y * self.height()
        g = QLinearGradient(0, y - 60, 0, y)
        g.setColorAt(0, Q(Mau.VANG, 0))
        g.setColorAt(1, Q(Mau.VANG, 22))
        p.fillRect(QRectF(0, y - 60, self.width(), 60), g)
        p.fillRect(QRectF(0, y, self.width(), 1.5), Q(Mau.VANG, 150))


class NganXep(QStackedWidget):
    """QStackedWidget có hiệu ứng hiện dần + vạch quét khi chuyển trang."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._vet = _VetQuet(self)
        self._hieu_ung: QPropertyAnimation | None = None

    def chuyen(self, i: int, hieu_ung: bool = True) -> None:
        if i == self.currentIndex():
            return
        self.setCurrentIndex(i)
        if not hieu_ung:
            return
        w = self.currentWidget()
        mo = QGraphicsOpacityEffect(w)
        w.setGraphicsEffect(mo)
        self._hieu_ung = QPropertyAnimation(mo, b"opacity", self)
        self._hieu_ung.setDuration(260)
        self._hieu_ung.setStartValue(0.0)
        self._hieu_ung.setEndValue(1.0)
        self._hieu_ung.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._hieu_ung.finished.connect(lambda: w.setGraphicsEffect(None))
        self._hieu_ung.start()
        self._vet.chay()


# =============================================================================== thông báo nhanh
class ThongBaoNhanh(QWidget):
    """Thông báo nổi góc phải dưới, tự ẩn."""

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.van_ban = ""
        self.mau = Mau.REU
        self._mo = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._mo)
        self._hieu_ung = QPropertyAnimation(self._mo, b"opacity", self)
        self._an = QTimer(self, singleShot=True, interval=2600)
        self._an.timeout.connect(self._bat_dau_an)
        self.hide()

    def bao(self, van_ban: str, mau: str = Mau.REU) -> None:
        self.van_ban, self.mau = van_ban, mau
        fm = self.fontMetrics()
        self.setFont(phong(co=14, dam=QFont.Weight.Medium))
        rong = self.fontMetrics().horizontalAdvance(van_ban) + 70
        cha = self.parentWidget()
        self.setGeometry(cha.width() - rong - 28, cha.height() - 80, rong, 48)
        self.raise_()
        self.show()
        self._hieu_ung.stop()
        self._hieu_ung.setDuration(180)
        self._hieu_ung.setStartValue(0.0)
        self._hieu_ung.setEndValue(1.0)
        self._hieu_ung.start()
        self._an.start()
        del fm

    def _bat_dau_an(self):
        self._hieu_ung.stop()
        self._hieu_ung.setDuration(400)
        self._hieu_ung.setStartValue(1.0)
        self._hieu_ung.setEndValue(0.0)
        self._hieu_ung.start()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        d = duong_vat(r, 10, "tl br")
        p.fillPath(d, Q(Mau.NEN_NOI))
        p.setPen(QPen(Q(self.mau), 1))
        p.drawPath(d)
        p.fillRect(QRectF(r.left() + 14, r.top() + 14, 4, r.height() - 28), Q(self.mau))
        p.setPen(Q(Mau.CHU))
        p.setFont(self.font())
        p.drawText(r.adjusted(32, 0, -16, 0), Qt.AlignmentFlag.AlignVCenter, self.van_ban)


# =============================================================================== nhãn trường
def truong(nhan_truong: str, o: QWidget, ghi_chu: str = "") -> QWidget:
    """Nhãn in hoa nhỏ phía trên một ô nhập."""
    w = QWidget()
    bo = QVBoxLayout(w)
    bo.setContentsMargins(0, 0, 0, 0)
    bo.setSpacing(5)
    bo.addWidget(nhan(hoa(nhan_truong), phong_nhan(10.5), Mau.CHU_PHU))
    bo.addWidget(o)
    if ghi_chu:
        bo.addWidget(nhan(ghi_chu, phong(co=12), Mau.CHU_MO, True))
    return w


class DuongKe(QWidget):
    """Đường kẻ ngang mảnh có điểm nhấn."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(9)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setPen(QPen(Q(Mau.VIEN), 1))
        p.drawLine(0, 4, self.width(), 4)
        p.fillRect(QRectF(0, 3, 6, 3), Q(Mau.VANG))


# =============================================================================== bộ chọn phân đoạn
class BoChon(QWidget):
    """Dãy lựa chọn liền nhau (TẤT CẢ / BCH / B1 ...), mục chọn tô vàng."""

    doi = Signal(int)

    def __init__(self, muc: list[str], parent=None):
        super().__init__(parent)
        self.muc = muc
        self.chon = 0
        self.re = -1
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFont(phong(PHONG_TIEU_DE, 12, QFont.Weight.DemiBold, gian=1.2, hoa=True))
        self._tinh()

    def dat_muc(self, muc: list[str]) -> None:
        self.muc = muc
        self.chon = min(self.chon, len(muc) - 1)
        self._tinh()
        self.update()

    def _tinh(self):
        fm = self.fontMetrics()
        self._rong = [fm.horizontalAdvance(m.upper()) + 30 for m in self.muc]
        self.setFixedSize(sum(self._rong) + 2, 34)

    def _o(self, x: float) -> int:
        tich = 0
        for i, r in enumerate(self._rong):
            tich += r
            if x < tich:
                return i
        return -1

    def mouseMoveEvent(self, e):
        self.re = self._o(e.position().x())
        self.update()

    def leaveEvent(self, _):
        self.re = -1
        self.update()

    def mousePressEvent(self, e):
        i = self._o(e.position().x())
        if i >= 0 and i != self.chon:
            self.chon = i
            self.update()
            self.doi.emit(i)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        khung = duong_vat(r, 7, "tl br")
        p.fillPath(khung, Q(Mau.NEN_SAU))
        p.setPen(QPen(Q(Mau.VIEN_SANG), 1))
        p.drawPath(khung)
        x = 1.0
        for i, (m, w) in enumerate(zip(self.muc, self._rong)):
            o = QRectF(x, 1, w, r.height() - 1)
            if i == self.chon:
                p.save()
                p.setClipPath(khung)
                p.fillRect(o.adjusted(2, 2, -2, -2), Q(Mau.VANG))
                p.restore()
                p.setPen(Q("#141106"))
            else:
                if i == self.re:
                    p.fillRect(o.adjusted(2, 2, -2, -2), Q(Mau.VANG, 20))
                p.setPen(Q(Mau.CHU if i == self.re else Mau.CHU_PHU))
                if i > 0 and i - 1 != self.chon:
                    p.save()
                    p.setPen(QPen(Q(Mau.VIEN), 1))
                    p.drawLine(QPointF(x, 9), QPointF(x, r.height() - 9))
                    p.restore()
            p.setFont(self.font())
            p.drawText(o, Qt.AlignmentFlag.AlignCenter, m.upper())
            x += w
