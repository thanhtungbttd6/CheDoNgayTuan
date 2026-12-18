"""Hệ thống thiết kế "SỞ CHỈ HUY": bảng màu, phông chữ nhúng, QSS toàn cục.

Định hướng: nền than chì xanh quân phục, đường kẻ lưới bản đồ, góc vát 45°, chữ in hoa giãn cách,
màu vàng hiệu lệnh cho hành động chính, đỏ báo động cho cảnh báo. Mọi phông chữ nhúng trong
``tai_nguyen/phong_chu`` (giấy phép OFL) – không tải gì từ Internet.
"""

from __future__ import annotations

from PySide6.QtGui import QColor, QFont, QFontDatabase

from chedongaytuan.cau_hinh import thu_muc_tai_nguyen


class Mau:
    NEN = "#0D100D"          # nền cửa sổ
    NEN_TAM = "#141913"      # tấm / khung
    NEN_NOI = "#1B2119"      # ô nổi, hàng chọn
    NEN_SAU = "#090B09"      # ô nhập, rãnh thanh tiến độ
    LUOI = "#1A2018"         # lưới bản đồ nền
    VIEN = "#2A3326"
    VIEN_SANG = "#3D4936"
    CHU = "#E6E8DC"
    CHU_PHU = "#97A08A"
    CHU_MO = "#5E6757"
    VANG = "#E8AE2E"         # vàng hiệu lệnh – hành động chính, mục đang chọn
    VANG_TOI = "#7A5A15"
    REU = "#9CB04F"          # xanh rêu sáng – hoàn thành, có mặt
    REU_TOI = "#3E4A22"
    DO = "#E0482F"           # đỏ báo động
    DO_TOI = "#5A1E14"
    THEP = "#6E9BB8"         # xanh thép – thông tin
    CAM = "#D9822B"          # chưa hoàn thành

    @staticmethod
    def q(ma: str, alpha: int = 255) -> QColor:
        c = QColor(ma)
        c.setAlpha(alpha)
        return c


MAU_TRANG_THAI = {
    "chua_cap_nhat": Mau.CHU_MO,
    "hoan_thanh": Mau.REU,
    "chua_hoan_thanh": Mau.CAM,
    "khong_thuc_hien": Mau.DO,
}

KY_HIEU_TRANG_THAI = {"chua_cap_nhat": "—", "hoan_thanh": "HT", "chua_hoan_thanh": "CHT", "khong_thuc_hien": "KTH"}

PHONG_TIEU_DE = "Chakra Petch"
PHONG_NOI_DUNG = "Barlow Semi Condensed"
PHONG_HUY_HIEU = "Saira Stencil One"


def nap_phong_chu() -> None:
    thu_muc = thu_muc_tai_nguyen() / "phong_chu"
    for tep in sorted(thu_muc.glob("*.ttf")):
        QFontDatabase.addApplicationFont(str(tep))


def phong(ho: str = PHONG_NOI_DUNG, co: float = 13, dam: QFont.Weight = QFont.Weight.Normal,
          gian: float = 0.0, hoa: bool = False) -> QFont:
    f = QFont(ho)
    f.setPixelSize(round(co))
    f.setWeight(dam)
    f.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    if gian:
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, gian)
    if hoa:
        f.setCapitalization(QFont.Capitalization.AllUppercase)
    return f


def phong_nhan(co: float = 11) -> QFont:
    """Nhãn nhỏ in hoa giãn cách – dùng cho tiêu đề cột, nhãn trường."""
    return phong(PHONG_TIEU_DE, co + 0.5, QFont.Weight.DemiBold, gian=1.4, hoa=True)


def phong_so(co: float = 36) -> QFont:
    return phong(PHONG_TIEU_DE, co, QFont.Weight.Bold)


M = Mau
_BT = (thu_muc_tai_nguyen() / "bieu_tuong").as_posix()  # biểu tượng SVG nhúng (mũi tên)
QSS = f"""
* {{
    color: {M.CHU};
    outline: none;
}}
QMainWindow, QDialog {{ background: {M.NEN}; }}
QToolTip {{
    background: {M.NEN_NOI}; color: {M.CHU}; border: 1px solid {M.VANG}; padding: 4px 8px;
}}
QLabel {{ background: transparent; }}

/* ---------- ô nhập ---------- */
QLineEdit, QDateEdit, QTimeEdit, QSpinBox, QComboBox, QPlainTextEdit {{
    background: {M.NEN_SAU};
    border: 1px solid {M.VIEN};
    border-left: 3px solid {M.VIEN_SANG};
    padding: 6px 10px;
    min-height: 22px;
    selection-background-color: {M.VANG};
    selection-color: {M.NEN};
}}
QLineEdit:hover, QDateEdit:hover, QTimeEdit:hover, QSpinBox:hover, QComboBox:hover, QPlainTextEdit:hover {{
    border-color: {M.VIEN_SANG};
}}
QLineEdit:focus, QDateEdit:focus, QTimeEdit:focus, QSpinBox:focus, QComboBox:focus, QPlainTextEdit:focus {{
    border-color: {M.VANG_TOI}; border-left: 3px solid {M.VANG};
}}
QLineEdit[loi="true"] {{ border-left: 3px solid {M.DO}; }}
QComboBox::drop-down, QDateEdit::drop-down {{
    border: none; width: 26px;
}}
QComboBox::down-arrow, QDateEdit::down-arrow {{
    image: url("{_BT}/mui_ten_xuong.svg"); width: 10px; height: 6px; margin-right: 8px;
}}
QComboBox QAbstractItemView {{
    background: {M.NEN_NOI}; border: 1px solid {M.VANG_TOI};
    selection-background-color: {M.VANG}; selection-color: {M.NEN}; padding: 2px;
}}
QSpinBox::up-button, QSpinBox::down-button, QTimeEdit::up-button, QTimeEdit::down-button {{ width: 0; border: none; }}

/* ---------- lịch ---------- */
QCalendarWidget QWidget {{ alternate-background-color: {M.NEN_TAM}; }}
QCalendarWidget QToolButton {{
    color: {M.CHU}; background: transparent; font-family: "{PHONG_TIEU_DE}"; font-weight: 600; padding: 4px 8px;
}}
QCalendarWidget QToolButton:hover {{ color: {M.VANG}; }}
QCalendarWidget #qt_calendar_navigationbar {{ background: {M.NEN_NOI}; border-bottom: 2px solid {M.VANG}; }}
QCalendarWidget QAbstractItemView {{
    background: {M.NEN_TAM}; selection-background-color: {M.VANG}; selection-color: {M.NEN};
    color: {M.CHU};
}}
QCalendarWidget QAbstractItemView:disabled {{ color: {M.CHU_MO}; }}

/* ---------- bảng ---------- */
QTableView, QTableWidget, QListWidget {{
    background: transparent;
    border: none;
    gridline-color: {M.VIEN};
    selection-background-color: {M.NEN_NOI};
    selection-color: {M.CHU};
}}
QTableView::item, QTableWidget::item {{ padding: 0 10px; border-bottom: 1px solid {M.VIEN}; }}
QTableView::item:selected, QTableWidget::item:selected {{
    background: {M.NEN_NOI}; color: {M.CHU}; border-bottom: 1px solid {M.VANG_TOI};
}}
QTableView::item:hover, QTableWidget::item:hover {{ background: #161C15; }}
QHeaderView {{ background: transparent; }}
QHeaderView::section {{
    background: {M.NEN_SAU};
    color: {M.CHU_PHU};
    font-family: "{PHONG_TIEU_DE}"; font-size: 11px; font-weight: 600;
    border: none; border-bottom: 2px solid {M.VIEN_SANG};
    padding: 9px 10px;
}}
QTableCornerButton::section {{ background: {M.NEN_SAU}; border: none; }}
QHeaderView::section:hover {{ color: {M.CHU}; }}
QHeaderView#tieuDeSapXep::section {{ padding-right: 26px; }}
QHeaderView#tieuDeSapXep::up-arrow, QHeaderView#tieuDeSapXep::down-arrow {{ image: none; width: 0px; height: 0px; }}
QHeaderView::down-arrow {{
    image: url("{_BT}/mui_ten_xuong.svg"); width: 9px; height: 6px; subcontrol-position: center right; right: 8px;
}}
QHeaderView::up-arrow {{
    image: url("{_BT}/mui_ten_len.svg"); width: 9px; height: 6px; subcontrol-position: center right; right: 8px;
}}

/* ---------- thanh cuộn: mảnh, góc vuông ---------- */
QScrollBar:vertical {{ background: transparent; width: 8px; margin: 0; }}
QScrollBar::handle:vertical {{ background: {M.VIEN_SANG}; min-height: 32px; }}
QScrollBar::handle:vertical:hover {{ background: {M.VANG}; }}
QScrollBar:horizontal {{ background: transparent; height: 8px; margin: 0; }}
QScrollBar::handle:horizontal {{ background: {M.VIEN_SANG}; min-width: 32px; }}
QScrollBar::handle:horizontal:hover {{ background: {M.VANG}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}
QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}

QCheckBox {{ spacing: 8px; }}
QCheckBox::indicator {{ width: 14px; height: 14px; border: 1px solid {M.VIEN_SANG}; background: {M.NEN_SAU}; }}
QCheckBox::indicator:checked {{ background: {M.VANG}; border-color: {M.VANG}; }}
QMessageBox {{ background: {M.NEN_TAM}; }}
"""
