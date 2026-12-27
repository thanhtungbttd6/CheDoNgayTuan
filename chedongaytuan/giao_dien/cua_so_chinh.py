"""Cửa sổ chính: cột mục bên trái luôn hiện tên, bên phải là màn hình đang mở."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QStackedWidget, QVBoxLayout, QWidget

from chedongaytuan import __version__
from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.giao_dien import am_thanh, thong_bao
from chedongaytuan.giao_dien.chu_de import DAM, VUA, Mau, phong
from chedongaytuan.giao_dien.man_hinh import bao_cao, cai_dat, quan_nhan, quan_so
from chedongaytuan.giao_dien.thanh_phan import CotMuc, Logo, ThongBaoNhanh, nhan

# (biểu tượng, tên mục, lớp màn hình)
PHAN_HE = [
    ("quan_so", "Quân số", quan_so.ManHinhQuanSo),
    ("quan_nhan", "Quân nhân", quan_nhan.ManHinhQuanNhan),
    ("bao_cao", "Báo cáo", bao_cao.ManHinhBaoCao),
    ("cai_dat", "Cài đặt", cai_dat.ManHinhCaiDat),
]


class CuaSoChinh(QMainWindow):
    def __init__(self, kho: Kho):
        super().__init__()
        self.kho = kho
        self.nhac_khi_thoat = True
        am_thanh.dat_bat(kho.doc("am_thanh", "1") == "1")
        self.setWindowTitle("Quản lý quân số và chế độ")
        self.setMinimumSize(1060, 560)
        goc = QWidget()
        goc.setObjectName("nen")
        ngang = QHBoxLayout(goc)
        ngang.setContentsMargins(0, 0, 0, 0)
        ngang.setSpacing(0)

        cot = QWidget()
        cot.setObjectName("cotBen")
        cot.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        cot.setFixedWidth(220)
        doc = QVBoxLayout(cot)
        doc.setContentsMargins(0, 22, 0, 18)
        doc.setSpacing(0)
        dau = QHBoxLayout()
        dau.setContentsMargins(20, 0, 12, 0)
        dau.setSpacing(12)
        dau.addWidget(Logo(42))
        ten = QVBoxLayout()
        ten.setSpacing(0)
        self.nhan_ten = nhan("", phong(17, DAM))
        self.nhan_cap_tren = nhan("", phong(14), Mau.CHU_PHU)
        ten.addWidget(self.nhan_ten)
        ten.addWidget(self.nhan_cap_tren)
        dau.addLayout(ten, 1)
        doc.addLayout(dau)
        doc.addSpacing(26)
        self.cot_muc = CotMuc([(h, t) for h, t, _ in PHAN_HE])
        self.cot_muc.chon.connect(self.mo)
        doc.addWidget(self.cot_muc)
        doc.addStretch(1)
        nd = kho.nguoi_dung or {}
        for w in (nhan(nd.get("ho_ten", ""), phong(14, VUA), Mau.CHU, True),
                  nhan(nd.get("chuc_vu", ""), phong(14), Mau.CHU_PHU, True),
                  nhan(f"Phiên bản {__version__.split('a')[0]}", phong(13), Mau.CHU_MO)):
            w.setContentsMargins(22, 0, 12, 3)
            doc.addWidget(w)
        ngang.addWidget(cot)

        self.ngan_xep = QStackedWidget()
        ngang.addWidget(self.ngan_xep, 1)
        self.setCentralWidget(goc)
        self.man_hinh = [lop(kho, self) for *_, lop in PHAN_HE]
        for mh in self.man_hinh:
            self.ngan_xep.addWidget(mh)
        self.thong_bao = ThongBaoNhanh(self)
        self.cap_nhat_don_vi()
        self.mo(0)

    def cap_nhat_don_vi(self) -> None:
        self.nhan_ten.setText(self.kho.dai_doi().get("ten", "Đại đội"))
        self.nhan_cap_tren.setText(self.kho.doc("ten_cap_tren"))

    def mo(self, i: int) -> None:
        self.man_hinh[0].luu_dang_go()  # nhận xét vừa gõ phải kịp vào báo cáo
        self.cot_muc.dat_chon(i)
        self.man_hinh[i].lam_moi()
        self.ngan_xep.setCurrentIndex(i)

    def _chua_chot_hom_nay(self) -> bool:
        return bool(self.kho.danh_sach_quan_nhan()) and self.kho.lay_chot(date.today()) is None

    def closeEvent(self, e):
        self.man_hinh[0].luu_dang_go()
        if (self.nhac_khi_thoat and self.isVisible() and not QGuiApplication.instance().isSavingSession()
                and self._chua_chot_hom_nay()
                and not thong_bao.hoi(self, "Hôm nay chưa chốt quân số", "Dữ liệu đã nhập vẫn được lưu. Đồng chí muốn thoát "
                                      "mà chưa chốt?", "Thoát", "Ở lại", "canh_bao")):
            e.ignore()
            return
        super().closeEvent(e)
