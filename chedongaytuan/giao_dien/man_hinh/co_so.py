"""Lớp cơ sở cho mọi màn hình: vùng cuộn + tiêu đề trang + bố cục nội dung."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (QAbstractItemView, QDateEdit, QHeaderView, QScrollArea, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.giao_dien.chu_de import Mau, phong
from chedongaytuan.giao_dien.thanh_phan import TieuDeTrang


class ManHinh(QWidget):
    MA = ""
    TIEU_DE = ""
    MO_TA = ""

    def __init__(self, kho: Kho, cua_so, cuon: bool = True):
        super().__init__()
        self.kho = kho
        self.cua_so = cua_so
        ngoai = QVBoxLayout(self)
        ngoai.setContentsMargins(0, 0, 0, 0)
        than = QWidget()
        self.bo = QVBoxLayout(than)
        self.bo.setContentsMargins(36, 28, 36, 32)
        self.bo.setSpacing(18)
        self.tieu_de = TieuDeTrang(self.MA, self.TIEU_DE, self.MO_TA)
        self.bo.addWidget(self.tieu_de)
        if cuon:
            vung = QScrollArea()
            vung.setWidgetResizable(True)
            vung.setFrameShape(QScrollArea.Shape.NoFrame)
            vung.setWidget(than)
            vung.setStyleSheet("QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; }")
            ngoai.addWidget(vung)
        else:
            ngoai.addWidget(than)

    def lam_moi(self) -> None:
        """Nạp lại dữ liệu khi màn hình được mở."""

    def bao(self, van_ban: str, mau: str = Mau.REU) -> None:
        self.cua_so.thong_bao.bao(van_ban, mau)


def o_ngay(ngay: date | None = None) -> QDateEdit:
    o = QDateEdit()
    o.setCalendarPopup(True)
    o.setDisplayFormat("dd.MM.yyyy")
    o.setDate(QDate(ngay or date.today()))
    o.setFixedWidth(150)
    o.setFont(phong("Chakra Petch", 14))
    return o


def ngay_tu_o(o: QDateEdit) -> date:
    return o.date().toPython()


def tao_bang(cot: list[str], do_rong: list[int] | None = None, cao_hang: int = 40) -> QTableWidget:
    b = QTableWidget(0, len(cot))
    b.setHorizontalHeaderLabels([c.upper() for c in cot])
    b.verticalHeader().setVisible(False)
    b.verticalHeader().setDefaultSectionSize(cao_hang)
    b.setShowGrid(False)
    b.setWordWrap(False)
    b.setTextElideMode(Qt.TextElideMode.ElideRight)
    b.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    b.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    b.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    b.setMouseTracking(True)
    b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    tieu_de = b.horizontalHeader()
    tieu_de.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    tieu_de.setHighlightSections(False)
    if do_rong:
        for i, w in enumerate(do_rong):
            if w <= 0:
                tieu_de.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
            else:
                b.setColumnWidth(i, w)
    return b


class OSapXep(QTableWidgetItem):
    """Ô bảng sắp xếp theo khoá riêng (UserRole + 2) thay vì theo chữ hiển thị."""

    def __lt__(self, khac):
        a = self.data(Qt.ItemDataRole.UserRole + 2)
        b = khac.data(Qt.ItemDataRole.UserRole + 2)
        if a is None or b is None:
            return super().__lt__(khac)
        return a < b


def o_bang(van_ban, mau: str | None = None, font=None, can_phai: bool = False, du_lieu=None,
           khoa_sap_xep=None) -> QTableWidgetItem:
    it = OSapXep("" if van_ban is None else str(van_ban))
    if khoa_sap_xep is not None:
        it.setData(Qt.ItemDataRole.UserRole + 2, khoa_sap_xep)
    if mau:
        it.setForeground(Mau.q(mau))
    if font is not None:
        it.setFont(font)
    if can_phai:
        it.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    if du_lieu is not None:
        it.setData(Qt.ItemDataRole.UserRole + 1, du_lieu)
    return it


def chieu_cao_vua(b: QTableWidget) -> None:
    """Cố định chiều cao bảng vừa đủ số hàng (để cuộn cả trang thay vì cuộn trong bảng)."""
    b.setFixedHeight(b.horizontalHeader().height() + b.verticalHeader().defaultSectionSize() * b.rowCount() + 4)
    b.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
