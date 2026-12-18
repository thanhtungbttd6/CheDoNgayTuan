"""Màn hình đăng nhập / thiết lập lần đầu: chữ khắc stencil, minh hoạ sổ theo dõi chế độ, khung đăng nhập."""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QFont, QPainter, QPen
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLineEdit, QVBoxLayout, QWidget

from chedongaytuan import __version__
from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.giao_dien.chu_de import PHONG_HUY_HIEU, PHONG_TIEU_DE, Mau, phong, phong_nhan
from chedongaytuan.giao_dien.thanh_phan import (HuyHieu, KhungVat, MinhHoaTheoDoi, NenLuoi, NutLenh, ThongBaoNhanh, hoa, nhan,
                                                truong, ve_ngoac_goc, ve_soc)

Q = Mau.q


class _VungGioiThieu(QWidget):
    """Nửa trái: chữ lớn + minh hoạ theo dõi chế độ, quân số."""

    def __init__(self, kho: Kho, parent=None):
        super().__init__(parent)
        self.minh_hoa = MinhHoaTheoDoi(self)
        dd = kho.dai_doi() if kho.da_khoi_tao else {}
        self.ten = hoa(dd.get("ten", "Đại đội"))
        self.cap_tren = hoa(kho.doc("ten_cap_tren", ""))

    def resizeEvent(self, e):
        rong = min(self.width() - 120, 720)
        self.minh_hoa.setGeometry(60, 370, int(rong), max(200, min(self.height() - 370 - 100, 380)))
        super().resizeEvent(e)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Q(Mau.VANG))
        p.setFont(phong_nhan(12))
        p.drawText(QRectF(60, 60, 600, 20), Qt.AlignmentFlag.AlignLeft, f"{self.cap_tren}  ·  {self.ten}")
        p.setFont(phong(PHONG_HUY_HIEU, 84))
        p.setPen(Q(Mau.CHU))
        p.drawText(QRectF(56, 90, 900, 100), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, "CHẾ ĐỘ")
        p.setPen(Q(Mau.VANG))
        p.drawText(QRectF(56, 180, 900, 100), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, "NGÀY · TUẦN")
        p.setFont(phong(co=17))
        p.setPen(Q(Mau.CHU_PHU))
        p.drawText(QRectF(60, 290, 520, 60), Qt.TextFlag.TextWordWrap,
                   "Theo dõi quân số, kết quả thực hiện chế độ ngày, tuần và lập báo cáo gửi cấp trên.")
        y = self.height() - 70
        ve_soc(p, QRectF(60, y, 120, 8), Q(Mau.VANG, 200), 9, 3)
        p.setFont(phong_nhan(10.5))
        p.setPen(Q(Mau.CHU_MO))
        p.drawText(QRectF(200, y - 6, 900, 20), Qt.AlignmentFlag.AlignVCenter,
                   f"KHÔNG CẦN KẾT NỐI MẠNG   ·   DỮ LIỆU LƯU TRÊN MÁY NÀY   ·   PHIÊN BẢN {__version__.split('a')[0]}")


class ManHinhDangNhap(QWidget):
    thanh_cong = Signal()

    def __init__(self, kho: Kho):
        super().__init__()
        self.kho = kho
        self.setWindowTitle("Đăng nhập · Quản lý chế độ ngày, tuần")
        self.setMinimumSize(1180, 720)
        nen = NenLuoi(self)
        self._nen = nen
        ngang = QHBoxLayout(self)
        ngang.setContentsMargins(0, 0, 70, 0)
        ngang.setSpacing(0)
        self.gioi_thieu = _VungGioiThieu(kho)
        ngang.addWidget(self.gioi_thieu, 1)

        lan_dau = not kho.co_tai_khoan()
        khung = KhungVat("Thiết lập lần đầu" if lan_dau else "Đăng nhập", le=28, nhan_manh=True)
        khung.setFixedWidth(440)
        f = khung.noi_dung
        dau = QHBoxLayout()
        dau.setSpacing(14)
        dau.addWidget(HuyHieu(54))
        cot = QVBoxLayout()
        cot.setSpacing(0)
        cot.addWidget(nhan("CHÀO ĐỒNG CHÍ" if not lan_dau else "KHỞI TẠO ĐƠN VỊ", phong(PHONG_TIEU_DE, 20, QFont.Weight.Bold, gian=1.2), Mau.CHU))
        cot.addWidget(nhan("Nhập tài khoản để bắt đầu làm việc" if not lan_dau else "Nhập thông tin đơn vị và tài khoản chỉ huy",
                           phong(co=13.5), Mau.CHU_PHU))
        dau.addLayout(cot, 1)
        f.addLayout(dau)
        f.addSpacing(8)

        self.o_ten = QLineEdit()
        self.o_mk = QLineEdit()
        self.o_mk.setEchoMode(QLineEdit.EchoMode.Password)
        self.o_ten.setPlaceholderText("Tên đăng nhập")
        self.o_mk.setPlaceholderText("••••••")
        if lan_dau:
            self.o_dd = QLineEdit("Đại đội 1")
            self.o_ky_hieu = QLineEdit("c1")
            self.o_cap_tren = QLineEdit("Tiểu đoàn 1")
            self.o_ho_ten = QLineEdit()
            self.o_chuc_vu = QLineEdit("Đại đội trưởng")
            self.o_mk2 = QLineEdit()
            self.o_mk2.setEchoMode(QLineEdit.EchoMode.Password)
            luoi = QGridLayout()
            luoi.setHorizontalSpacing(12)
            luoi.setVerticalSpacing(10)
            luoi.addWidget(truong("Tên đại đội", self.o_dd), 0, 0)
            luoi.addWidget(truong("Ký hiệu", self.o_ky_hieu), 0, 1)
            luoi.addWidget(truong("Cấp trên trực tiếp", self.o_cap_tren), 1, 0, 1, 2)
            luoi.addWidget(truong("Họ tên người dùng", self.o_ho_ten), 2, 0)
            luoi.addWidget(truong("Chức vụ", self.o_chuc_vu), 2, 1)
            luoi.addWidget(truong("Tên đăng nhập", self.o_ten), 3, 0, 1, 2)
            luoi.addWidget(truong("Mật khẩu", self.o_mk), 4, 0)
            luoi.addWidget(truong("Nhập lại mật khẩu", self.o_mk2), 4, 1)
            f.addLayout(luoi)
        else:
            f.addWidget(truong("Tên đăng nhập", self.o_ten))
            f.addWidget(truong("Mật khẩu", self.o_mk))
        self.loi = nhan("", phong(co=13.5, dam=QFont.Weight.Medium), Mau.DO)
        f.addWidget(self.loi)
        nut = NutLenh("Khởi tạo và bắt đầu" if lan_dau else "Đăng nhập", "chinh", "▸")
        nut.setMinimumHeight(44)
        nut.clicked.connect(self.thiet_lap if lan_dau else self.dang_nhap)
        self.o_mk.returnPressed.connect(nut.click)
        f.addWidget(nut)
        f.addSpacing(4)
        f.addWidget(nhan("Quên mật khẩu: liên hệ cán bộ quản lý phần mềm của đơn vị.", phong(co=12.5), Mau.CHU_MO, True))
        ngang.addWidget(khung, 0, Qt.AlignmentFlag.AlignVCenter)
        self.thong_bao = ThongBaoNhanh(self)

    def resizeEvent(self, e):
        self._nen.setGeometry(self.rect())
        super().resizeEvent(e)

    def dang_nhap(self):
        if self.kho.dang_nhap(self.o_ten.text().strip(), self.o_mk.text()):
            self.thanh_cong.emit()
        else:
            self.loi.setText("Sai tên đăng nhập hoặc mật khẩu")
            self.o_mk.selectAll()

    def thiet_lap(self):
        ten, mk = self.o_ten.text().strip(), self.o_mk.text()
        if not (ten and self.o_ho_ten.text().strip() and self.o_dd.text().strip()):
            self.loi.setText("Nhập đủ tên đại đội, họ tên và tên đăng nhập")
            return
        if len(mk) < 6 or mk != self.o_mk2.text():
            self.loi.setText("Mật khẩu tối thiểu 6 ký tự và hai lần nhập phải khớp")
            return
        if not self.kho.da_khoi_tao:
            self.kho.khoi_tao(self.o_dd.text().strip(), self.o_ky_hieu.text().strip() or "c", self.o_cap_tren.text().strip())
        self.kho.tao_tai_khoan(ten, mk, self.o_ho_ten.text().strip(), "", self.o_chuc_vu.text().strip())
        self.kho.dang_nhap(ten, mk)
        self.thanh_cong.emit()
