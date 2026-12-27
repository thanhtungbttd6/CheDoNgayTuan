"""Hộp thông báo và hộp hỏi: thẻ bo góc hiện giữa cửa sổ, nền phía sau tối nhẹ, có biểu tượng và âm thanh.

``bao(...)`` để báo tin, ``hoi(...)`` để hỏi có / không. Không dùng ``QMessageBox``.
"""

from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QEvent, QPropertyAnimation, QRectF, Qt, QVariantAnimation
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QDialog, QHBoxLayout, QVBoxLayout, QWidget

from chedongaytuan.giao_dien import am_thanh
from chedongaytuan.giao_dien.chu_de import Mau, phong, phong_tieu_de
from chedongaytuan.giao_dien.thanh_phan import Nut, The, nhan, ve_bieu_tuong

GIUA = Qt.AlignmentFlag.AlignHCenter

# kiểu: (biểu tượng, màu nét, màu nền, âm thanh)
KIEU = {
    "thong_tin": ("thong_tin", Mau.CHU, Mau.VANG_NHAT, "thong_tin"),
    "thanh_cong": ("dau", Mau.XANH, Mau.XANH_NHAT, "thanh_cong"),
    "chot": ("dau", Mau.XANH, Mau.XANH_NHAT, "chot"),
    "canh_bao": ("canh_bao", Mau.CAM, Mau.CAM_NHAT, "canh_bao"),
    "loi": ("loi", Mau.DO, Mau.DO_NHAT, "loi"),
    "hoi": ("hoi", Mau.CHU, Mau.VANG_NHAT, "hoi"),
    "xoa": ("xoa", Mau.DO, Mau.DO_NHAT, "canh_bao"),
}


class _ManMo(QWidget):
    """Lớp tối nhẹ phủ lên cửa sổ đang mở hộp thoại."""

    def __init__(self, cua_so: QWidget):
        super().__init__(cua_so)
        self._dam = 0.0
        cua_so.installEventFilter(self)
        self.setGeometry(cua_so.rect())
        self._hien = QVariantAnimation(self, duration=160, startValue=0.0, endValue=1.0)
        self._hien.valueChanged.connect(self._doi)
        self.show()
        self.raise_()
        self._hien.start()

    def _doi(self, v):
        self._dam = v
        self.update()

    def eventFilter(self, o, e):
        if e.type() == QEvent.Type.Resize:
            self.setGeometry(o.rect())
        return False

    def paintEvent(self, _):
        QPainter(self).fillRect(self.rect(), Mau.q(Mau.CHU, round(95 * self._dam)))


class HopCoNen(QDialog):
    """Hộp thoại làm tối cửa sổ phía sau và phát âm thanh khi mở."""

    AM_THANH = "mo"
    _man: _ManMo | None = None

    def showEvent(self, e):
        super().showEvent(e)
        if self._man is None and self.parentWidget():
            self._man = _ManMo(self.parentWidget().window())
        am_thanh.phat(self.AM_THANH)

    def hideEvent(self, e):
        super().hideEvent(e)
        if self._man is not None:
            self._man.hide()
            self._man.deleteLater()
            self._man = None


class _HuyHieu(QWidget):
    """Biểu tượng trong hình tròn, nảy nhẹ khi hiện."""

    CO = 64

    def __init__(self, hinh: str, mau: str, nen: str):
        super().__init__()
        self.setFixedSize(self.CO + 8, self.CO + 8)
        self._hinh, self._mau, self._nen = hinh, mau, nen
        self._ty = 0.6
        self._nay = QVariantAnimation(self, duration=380, startValue=0.6, endValue=1.0)
        self._nay.setEasingCurve(QEasingCurve.Type.OutBack)
        self._nay.valueChanged.connect(self._doi)

    def _doi(self, v):
        self._ty = v
        self.update()

    def showEvent(self, e):
        super().showEvent(e)
        self._nay.start()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(self.width() / 2, self.height() / 2)
        p.scale(self._ty, self._ty)
        r = self.CO / 2
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(Mau.q(self._nen))
        p.drawEllipse(QRectF(-r, -r, 2 * r, 2 * r))
        ve_bieu_tuong(p, self._hinh, QRectF(-17, -17, 34, 34), self._mau)


class HopThe(HopCoNen):
    """Hộp thoại không viền cửa sổ: một thẻ bo góc ở giữa; ``than`` là nơi thêm nội dung."""

    def __init__(self, cha: QWidget | None, tieu_de: str, rong: int):
        super().__init__(cha)
        self.setObjectName("hopThe")
        self.setWindowTitle(tieu_de)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        ngoai = QVBoxLayout(self)
        ngoai.setContentsMargins(0, 0, 0, 0)
        the = The()
        the.setFixedWidth(rong)
        self.than = the.noi_dung
        self.than.setContentsMargins(32, 28, 32, 26)
        self.than.setSpacing(10)
        ngoai.addWidget(the)
        self._ro = QPropertyAnimation(self, b"windowOpacity", self, duration=160, startValue=0.0, endValue=1.0)

    def showEvent(self, e):
        super().showEvent(e)
        if self.parentWidget():
            o = self.parentWidget().window().frameGeometry()
            self.move(o.center() - self.rect().center())
        self._ro.start()


class HopThongBao(HopThe):
    """``chon``: thứ tự nút đã bấm, -1 nếu đóng bằng phím Esc. Nút ``mac_dinh`` có nền vàng và nhận phím Enter."""

    def __init__(self, cha: QWidget | None, kieu: str, tieu_de: str, noi_dung: str, nut: tuple[str, ...] = ("Đã hiểu",),
                 mac_dinh: int = -1):
        super().__init__(cha, tieu_de, 470)
        self.kieu, self.tieu_de, self.noi_dung = kieu, tieu_de, noi_dung
        hinh, mau, nen, self.AM_THANH = KIEU[kieu]
        self.chon = -1
        self.than.addWidget(_HuyHieu(hinh, mau, nen), 0, GIUA)
        for chu, font, mau_chu in ((tieu_de, phong_tieu_de(26), Mau.CHU), (noi_dung, phong(16), Mau.CHU_PHU)):
            lb = nhan(chu, font, mau_chu, True)
            lb.setTextFormat(Qt.TextFormat.PlainText)  # nội dung có thể chứa tên người dùng tự nhập
            lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.than.addWidget(lb)
        self.than.addSpacing(12)
        hang = QHBoxLayout()
        hang.setSpacing(12)
        self.nut = [Nut(chu, "chinh" if i == mac_dinh % len(nut) else "phu") for i, chu in enumerate(nut)]
        for i, n in enumerate(self.nut):
            n.setMinimumHeight(46)
            n.clicked.connect(lambda _=False, i=i: self._bam(i))
            hang.addWidget(n, 1)
        self.than.addLayout(hang)
        self.nut[mac_dinh].setDefault(True)
        self.nut[mac_dinh].setFocus()

    def _bam(self, i: int):
        self.chon = i
        self.accept()


def bao(cha: QWidget | None, kieu: str, tieu_de: str, noi_dung: str, nut: tuple[str, ...] = ("Đã hiểu",)) -> int:
    """Báo tin, trả về thứ tự nút đã bấm."""
    hop = HopThongBao(cha, kieu, tieu_de, noi_dung, nut)
    hop.exec()
    hop.deleteLater()
    return hop.chon


def hoi(cha: QWidget | None, tieu_de: str, noi_dung: str, dong_y: str, khong: str, kieu: str = "hoi") -> bool:
    """Hỏi trước khi làm. Kiểu ``xoa`` / ``canh_bao``: nút vàng và phím Enter là phương án an toàn."""
    hop = HopThongBao(cha, kieu, tieu_de, noi_dung, (khong, dong_y), mac_dinh=1 if kieu == "hoi" else 0)
    hop.exec()
    hop.deleteLater()
    return hop.chon == 1
