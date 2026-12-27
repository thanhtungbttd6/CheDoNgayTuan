"""Màn hình đăng nhập / thiết lập lần đầu: logo, lời chào và một thẻ nhập ở giữa."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QGridLayout, QLineEdit, QVBoxLayout, QWidget

from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.giao_dien import am_thanh
from chedongaytuan.giao_dien.chu_de import Mau, phong, phong_tieu_de
from chedongaytuan.giao_dien.thanh_phan import Logo, Nut, The, nhan, truong

GIUA = Qt.AlignmentFlag.AlignHCenter


class ManHinhDangNhap(QWidget):
    thanh_cong = Signal()

    def __init__(self, kho: Kho):
        super().__init__()
        self.kho = kho
        self.setObjectName("nen")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.setWindowTitle("Quản lý quân số và chế độ")
        self.setMinimumSize(800, 560)
        lan_dau = not kho.co_tai_khoan()

        bo = QVBoxLayout(self)
        bo.setContentsMargins(24, 20, 24, 20)
        bo.setSpacing(6)
        bo.addStretch(1)
        bo.addWidget(Logo(44 if lan_dau else 60), 0, GIUA)
        bo.addSpacing(10)
        bo.addWidget(nhan("Thiết lập lần đầu" if lan_dau else "Chào đồng chí", phong_tieu_de(36)), 0, GIUA)
        bo.addWidget(nhan("Nhập thông tin đơn vị và tài khoản chỉ huy" if lan_dau else
                          f"Quản lý quân số và chế độ, {kho.dai_doi().get('ten', 'Đại đội')}",
                          phong(16), Mau.CHU_PHU), 0, GIUA)
        bo.addSpacing(16)

        the = The()
        the.setFixedWidth(780 if lan_dau else 420)
        f = the.noi_dung
        self.o_ten = QLineEdit()
        self.o_mk = QLineEdit()
        self.o_mk.setEchoMode(QLineEdit.EchoMode.Password)
        if lan_dau:
            self.o_dd = QLineEdit("Đại đội 1")
            self.o_ky_hieu = QLineEdit("c1")
            self.o_cap_tren = QLineEdit("Tiểu đoàn 1")
            self.o_ho_ten = QLineEdit()
            self.o_chuc_vu = QLineEdit("Đại đội trưởng")
            self.o_mk2 = QLineEdit()
            self.o_mk2.setEchoMode(QLineEdit.EchoMode.Password)
            luoi = QGridLayout()
            luoi.setHorizontalSpacing(14)
            luoi.setVerticalSpacing(10)
            luoi.addWidget(truong("Tên đại đội", self.o_dd), 0, 0)
            luoi.addWidget(truong("Ký hiệu", self.o_ky_hieu), 0, 1)
            luoi.addWidget(truong("Cấp trên trực tiếp", self.o_cap_tren), 0, 2)
            luoi.addWidget(truong("Tên đăng nhập", self.o_ten), 1, 2)
            luoi.addWidget(truong("Họ tên người dùng", self.o_ho_ten), 1, 0)
            luoi.addWidget(truong("Chức vụ", self.o_chuc_vu), 1, 1)
            luoi.addWidget(truong("Mật khẩu", self.o_mk), 2, 0)
            luoi.addWidget(truong("Nhập lại mật khẩu", self.o_mk2), 2, 1)
            f.addLayout(luoi)
        else:
            f.addWidget(truong("Tên đăng nhập", self.o_ten))
            f.addWidget(truong("Mật khẩu", self.o_mk))
        self.loi = nhan("", phong(14), Mau.DO, True)
        self.loi.hide()
        f.addWidget(self.loi)
        nut = Nut("Bắt đầu" if lan_dau else "Đăng nhập", "chinh")
        nut.setMinimumHeight(46)
        nut.clicked.connect(self.thiet_lap if lan_dau else self.dang_nhap)
        (self.o_mk2 if lan_dau else self.o_mk).returnPressed.connect(nut.click)
        f.addWidget(nut)
        bo.addWidget(the, 0, GIUA)
        bo.addStretch(1)
        bo.addWidget(nhan("Không cần kết nối mạng. Dữ liệu lưu trên máy này.", phong(14), Mau.CHU_MO), 0, GIUA)
        (self.o_dd if lan_dau else self.o_ten).setFocus()

    def _bao_loi(self, van_ban: str):
        self.loi.setText(van_ban)
        self.loi.show()
        am_thanh.phat("loi")

    def dang_nhap(self):
        if self.kho.dang_nhap(self.o_ten.text().strip(), self.o_mk.text()):
            self.thanh_cong.emit()
        else:
            self._bao_loi("Sai tên đăng nhập hoặc mật khẩu")
            self.o_mk.selectAll()

    def thiet_lap(self):
        ten, mk = self.o_ten.text().strip(), self.o_mk.text()
        if not (ten and self.o_ho_ten.text().strip() and self.o_dd.text().strip()):
            self._bao_loi("Nhập đủ tên đại đội, họ tên và tên đăng nhập")
            return
        if len(mk) < 6 or mk != self.o_mk2.text():
            self._bao_loi("Mật khẩu tối thiểu 6 ký tự và hai lần nhập phải khớp")
            return
        if not self.kho.da_khoi_tao:
            self.kho.khoi_tao(self.o_dd.text().strip(), self.o_ky_hieu.text().strip() or "c", self.o_cap_tren.text().strip())
        self.kho.tao_tai_khoan(ten, mk, self.o_ho_ten.text().strip(), "", self.o_chuc_vu.text().strip())
        self.kho.dang_nhap(ten, mk)
        self.thanh_cong.emit()
