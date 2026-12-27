"""Chủ đề giao diện: bảng màu, phông chữ nhúng, QSS toàn cục.

Định hướng: nền xám sáng ấm, thẻ trắng bo góc, chữ lớn dễ đọc, màu vàng chỉ dành cho nút chính và mục đang chọn.
Phông chữ nhúng trong ``tai_nguyen/phong_chu`` (giấy phép OFL) – không tải gì từ Internet.
"""

from __future__ import annotations

from PySide6.QtGui import QColor, QFont, QFontDatabase

from chedongaytuan.cau_hinh import thu_muc_tai_nguyen


class Mau:
    NEN = "#F6F5F1"          # nền cửa sổ
    NEN_BEN = "#EEECE6"      # cột bên trái
    THE = "#FFFFFF"          # thẻ, ô nhập
    NEN_NOI = "#F1EFE9"      # rê chuột, hàng đang chọn
    VIEN = "#E4E1D8"
    VIEN_DAM = "#D0CCC0"
    CHU = "#2B2A27"
    CHU_PHU = "#66635B"
    CHU_MO = "#807C72"
    VANG = "#F2C230"         # nút chính, mục đang chọn (chữ trên nền vàng là CHU)
    VANG_DAM = "#E3B01B"     # rê chuột trên nút chính
    VANG_NHAT = "#FBEFC6"    # nền mục đang chọn
    XANH = "#3B7A50"         # có mặt, tốt, đã chốt
    XANH_NHAT = "#E3F0E6"
    CAM = "#A85D12"          # vắng, có tồn tại, chưa chốt
    CAM_NHAT = "#FBEBD9"
    DO = "#B3382C"           # lỗi, xoá
    DO_NHAT = "#F9E3E0"

    @staticmethod
    def q(ma: str, alpha: int = 255) -> QColor:
        c = QColor(ma)
        c.setAlpha(alpha)
        return c


PHONG_CHU = "Be Vietnam Pro"          # nội dung, nút, bảng
PHONG_TIEU_DE = "Source Serif 4"      # tiêu đề trang, số lớn

VUA = QFont.Weight.Medium
DAM = QFont.Weight.DemiBold


def nap_phong_chu() -> None:
    for tep in sorted((thu_muc_tai_nguyen() / "phong_chu").glob("*.ttf")):
        QFontDatabase.addApplicationFont(str(tep))


def phong(co: float = 15, dam: QFont.Weight = QFont.Weight.Normal, ho: str = PHONG_CHU) -> QFont:
    f = QFont(ho)
    f.setPixelSize(round(co))
    f.setWeight(dam)
    f.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    return f


def phong_tieu_de(co: float = 30) -> QFont:
    return phong(co, VUA, PHONG_TIEU_DE)


M = Mau
_BT = (thu_muc_tai_nguyen() / "bieu_tuong").as_posix()
QSS = f"""
* {{ color: {M.CHU}; outline: none; }}
QMainWindow, QDialog, QMessageBox, QWidget#nen {{ background: {M.NEN}; }}
QWidget#cotBen {{ background: {M.NEN_BEN}; border-right: 1px solid {M.VIEN}; }}
QDialog#hopThe {{ background: transparent; }}
QToolTip {{ background: {M.CHU}; color: {M.THE}; border: none; padding: 5px 9px; }}
QLabel {{ background: transparent; }}
QFrame#the {{ background: {M.THE}; border: 1px solid {M.VIEN}; border-radius: 16px; }}
QFrame#soan {{ background: {M.THE}; border: 1px solid {M.VIEN_DAM}; border-radius: 20px; }}
QFrame#soan[dangGo="true"] {{ border: 1px solid {M.VANG_DAM}; }}
QFrame#soan QPlainTextEdit {{ border: none; padding: 0; background: transparent; }}

/* ---------- nút ---------- */
QPushButton {{
    background: {M.THE}; border: 1px solid {M.VIEN_DAM}; border-radius: 11px; padding: 9px 16px;
}}
QPushButton:hover {{ background: {M.NEN_NOI}; }}
QPushButton:pressed {{ background: {M.VIEN}; }}
QPushButton:focus {{ border-color: {M.CHU_MO}; }}
QPushButton:disabled {{ color: {M.CHU_MO}; background: {M.NEN_NOI}; border-color: {M.VIEN}; }}
QPushButton[kieu="chinh"] {{ background: {M.VANG}; border-color: {M.VANG}; }}
QPushButton[kieu="chinh"]:hover {{ background: {M.VANG_DAM}; border-color: {M.VANG_DAM}; }}
QPushButton[kieu="chinh"]:pressed {{ background: #D3A212; }}
QPushButton[kieu="chinh"]:focus {{ border-color: #B98A0E; }}
QPushButton[kieu="chinh"]:disabled {{ background: {M.NEN_NOI}; border-color: {M.VIEN}; }}
QPushButton[kieu="mo"] {{ background: transparent; border-color: transparent; }}
QPushButton[kieu="mo"]:hover {{ background: {M.VIEN}; }}
QPushButton[kieu="mo"]:focus {{ border-color: {M.VIEN_DAM}; }}
QPushButton[tron="true"] {{ padding: 9px; }}

/* ---------- ô nhập ---------- */
QLineEdit, QDateEdit, QComboBox, QPlainTextEdit {{
    background: {M.THE}; border: 1px solid {M.VIEN_DAM}; border-radius: 11px; padding: 8px 12px;
    min-height: 24px; selection-background-color: {M.VANG}; selection-color: {M.CHU};
}}
QLineEdit:hover, QDateEdit:hover, QComboBox:hover {{ border-color: {M.CHU_MO}; }}
QLineEdit:focus, QDateEdit:focus, QComboBox:focus, QPlainTextEdit:focus {{ border-color: {M.VANG_DAM}; }}
QLineEdit:disabled, QDateEdit:disabled, QPlainTextEdit:disabled {{ color: {M.CHU_MO}; background: {M.NEN_NOI}; }}
QComboBox QLineEdit {{ border: none; padding: 0; background: transparent; min-height: 0; }}
QComboBox::drop-down, QDateEdit::drop-down {{ border: none; width: 30px; }}
QComboBox::down-arrow, QDateEdit::down-arrow {{ image: url("{_BT}/xuong.svg"); width: 16px; height: 16px; }}
QAbstractItemView {{
    background: {M.THE}; border: 1px solid {M.VIEN_DAM};
    selection-background-color: {M.VANG_NHAT}; selection-color: {M.CHU};
}}
QComboBox QAbstractItemView::item {{ min-height: 32px; padding: 2px 8px; }}
QCheckBox {{ spacing: 9px; }}
QCheckBox::indicator {{
    width: 18px; height: 18px; border: 1px solid {M.CHU_MO}; border-radius: 6px; background: {M.THE};
}}
QCheckBox::indicator:checked {{
    background: {M.VANG}; border-color: {M.VANG_DAM}; image: url("{_BT}/dau_trang.svg");
}}

/* ---------- lịch ---------- */
QCalendarWidget QWidget {{ background: {M.THE}; alternate-background-color: {M.NEN}; }}
QCalendarWidget QToolButton {{ background: transparent; border: none; border-radius: 8px; padding: 6px 10px; }}
QCalendarWidget QToolButton:hover {{ background: {M.NEN_NOI}; }}
QCalendarWidget QToolButton#qt_calendar_prevmonth {{ qproperty-icon: url("{_BT}/trai.svg"); }}
QCalendarWidget QToolButton#qt_calendar_nextmonth {{ qproperty-icon: url("{_BT}/phai.svg"); }}
QCalendarWidget QAbstractItemView {{ border: none; selection-background-color: {M.VANG}; }}
QCalendarWidget QAbstractItemView:disabled {{ color: {M.VIEN_DAM}; }}

/* ---------- bảng ---------- */
QTableWidget {{ background: transparent; border: none; selection-background-color: {M.VANG_NHAT}; }}
QTableWidget::item {{ padding: 0 10px; border-bottom: 1px solid {M.NEN_NOI}; }}
QTableWidget::item:selected {{ background: {M.VANG_NHAT}; color: {M.CHU}; }}
QHeaderView {{ background: transparent; border: none; }}
QHeaderView::section {{
    background: transparent; color: {M.CHU_PHU}; border: none; border-bottom: 1px solid {M.VIEN}; padding: 9px 13px;
}}
QHeaderView::section:hover {{ color: {M.CHU}; }}
QHeaderView::down-arrow {{ image: url("{_BT}/xuong.svg"); width: 13px; height: 13px; subcontrol-position: center right; right: 6px; }}
QHeaderView::up-arrow {{ image: url("{_BT}/len.svg"); width: 13px; height: 13px; subcontrol-position: center right; right: 6px; }}

/* ---------- cuộn ---------- */
QScrollBar:vertical {{ background: transparent; width: 12px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {M.VIEN_DAM}; border-radius: 4px; min-height: 36px; }}
QScrollBar::handle:vertical:hover {{ background: {M.CHU_MO}; }}
QScrollBar:horizontal {{ background: transparent; height: 12px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {M.VIEN_DAM}; border-radius: 4px; min-width: 36px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}
QScrollArea, QScrollArea > QWidget > QWidget#than {{ background: transparent; border: none; }}
"""
