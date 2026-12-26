"""Lớp cơ sở cho mọi màn hình (một cột nội dung ở giữa) và các hàm tạo bảng, ô ngày."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (QAbstractItemView, QDateEdit, QHBoxLayout, QHeaderView, QScrollArea, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.giao_dien.chu_de import VUA, Mau, phong, phong_tieu_de
from chedongaytuan.giao_dien.thanh_phan import nhan

VAI_TRO_ID = Qt.ItemDataRole.UserRole + 1
VAI_TRO_SAP_XEP = Qt.ItemDataRole.UserRole + 2


class ManHinh(QWidget):
    TIEU_DE = ""
    RONG = 1140  # bề rộng tối đa của cột nội dung

    def __init__(self, kho: Kho, cua_so):
        super().__init__()
        self.kho = kho
        self.cua_so = cua_so
        ngang = QHBoxLayout(self)
        ngang.setContentsMargins(24, 0, 24, 0)
        cot = QWidget()
        cot.setMaximumWidth(self.RONG)
        ngang.addStretch(1)
        ngang.addWidget(cot, 1000)
        ngang.addStretch(1)
        doc = QVBoxLayout(cot)
        doc.setContentsMargins(0, 24, 0, 20)
        doc.setSpacing(16)
        self.dau_trang = QHBoxLayout()
        self.dau_trang.setSpacing(8)
        self.nhan_tieu_de = nhan(self.TIEU_DE, phong_tieu_de(34))
        self.dau_trang.addWidget(self.nhan_tieu_de)
        self.dau_trang.addStretch(1)
        doc.addLayout(self.dau_trang)
        than = QWidget()
        than.setObjectName("than")
        self.bo = QVBoxLayout(than)
        self.bo.setContentsMargins(0, 0, 0, 0)
        self.bo.setSpacing(16)
        vung = QScrollArea()
        vung.setWidgetResizable(True)
        vung.setFrameShape(QScrollArea.Shape.NoFrame)
        vung.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        vung.setWidget(than)
        doc.addWidget(vung, 1)
        self.chan_trang = QVBoxLayout()  # luôn hiện dưới cùng, không cuộn theo nội dung
        doc.addLayout(self.chan_trang)

    def lam_moi(self) -> None:
        """Nạp lại dữ liệu khi màn hình được mở."""

    def bao(self, van_ban: str, loi: bool = False) -> None:
        self.cua_so.thong_bao.bao(van_ban, loi)


def o_ngay(ngay: date | None = None) -> QDateEdit:
    o = QDateEdit()
    o.setCalendarPopup(True)
    o.setDisplayFormat("dd/MM/yyyy")
    o.setDate(QDate(ngay or date.today()))
    o.setFixedSize(156, 42)
    return o


def ngay_tu_o(o: QDateEdit) -> date:
    return o.date().toPython()


def tao_bang(cot: list[str], do_rong: list[int], cao_hang: int = 42, sap_xep: bool = False) -> QTableWidget:
    """Bảng chỉ xem. ``do_rong``: 0 = cột co giãn."""
    b = QTableWidget(0, len(cot))
    b.setHorizontalHeaderLabels(cot)
    b.verticalHeader().setVisible(False)
    b.verticalHeader().setDefaultSectionSize(cao_hang)
    b.setShowGrid(False)
    b.setWordWrap(False)
    b.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    b.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    b.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    b.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
    tieu_de = b.horizontalHeader()
    tieu_de.setFont(phong(14, VUA))
    tieu_de.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    tieu_de.setHighlightSections(False)
    tieu_de.setFixedHeight(40)
    if sap_xep:
        b.setSortingEnabled(True)
        tieu_de.setToolTip("Bấm vào tên cột để sắp xếp")
    for i, w in enumerate(do_rong):
        if w:
            b.setColumnWidth(i, w)
        else:
            tieu_de.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
    return b


class _O(QTableWidgetItem):
    """Ô sắp xếp theo khoá riêng thay vì theo chữ hiển thị."""

    def __lt__(self, khac):
        a, b = self.data(VAI_TRO_SAP_XEP), khac.data(VAI_TRO_SAP_XEP)
        return super().__lt__(khac) if a is None or b is None else a < b


def o_bang(van_ban, mau: str = Mau.CHU, font=None, du_lieu=None, khoa_sap_xep=None) -> QTableWidgetItem:
    it = _O("" if van_ban is None else str(van_ban))
    it.setForeground(Mau.q(mau))
    it.setFont(font or phong(15))
    if du_lieu is not None:
        it.setData(VAI_TRO_ID, du_lieu)
    if khoa_sap_xep is not None:
        it.setData(VAI_TRO_SAP_XEP, khoa_sap_xep)
    return it


def chieu_cao_vua(b: QTableWidget) -> None:
    """Bảng cao vừa đủ số hàng (cuộn cả trang thay vì cuộn trong bảng)."""
    b.setFixedHeight(b.horizontalHeader().height() + b.verticalHeader().defaultSectionSize() * b.rowCount() + 2)
    b.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
