"""Cửa sổ chính: cột điều hướng, thanh trạng thái trên cùng, vùng nội dung có nền lưới."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QFont, QPainter, QPen
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMainWindow, QStackedWidget, QVBoxLayout, QWidget

from chedongaytuan import __version__
from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.giao_dien.chu_de import PHONG_HUY_HIEU, PHONG_TIEU_DE, Mau, phong, phong_nhan
from chedongaytuan.giao_dien.thanh_phan import (ChamNhay, DieuHuong, DongHo, HuyHieu, NenLuoi, NganXep,
                                                ThongBaoNhanh, duong_vat, hoa, nhan, ve_soc)
from chedongaytuan.nghiep_vu.thong_ke import khung_dang_dien_ra, phut

Q = Mau.q

PHAN_HE = [
    ("01", "Tổng quan"),
    ("02", "Quân nhân"),
    ("03", "Quân số"),
    ("04", "Chế độ ngày"),
    ("05", "Chế độ tuần"),
    ("06", "Báo cáo"),
    ("07", "Danh mục"),
]


class _CotTrai(QWidget):
    def paintEvent(self, _):
        p = QPainter(self)
        p.fillRect(self.rect(), Q("#0A0D0A"))
        p.setPen(QPen(Q(Mau.VIEN), 1))
        p.drawLine(self.width() - 1, 0, self.width() - 1, self.height())
        # dải sọc dọc mảnh sát mép phải
        ve_soc(p, QRectF(self.width() - 7, 0, 5, self.height()), Q(Mau.VIEN, 160), 9, 1)


class _ThanhTren(QWidget):
    def paintEvent(self, _):
        p = QPainter(self)
        p.fillRect(self.rect(), Q("#0B0E0B"))
        p.setPen(QPen(Q(Mau.VIEN), 1))
        p.drawLine(0, self.height() - 1, self.width(), self.height() - 1)
        p.fillRect(QRectF(0, self.height() - 2, 180, 2), Q(Mau.VANG))


class CuaSoChinh(QMainWindow):
    def __init__(self, kho: Kho):
        super().__init__()
        self.kho = kho
        self.bay_gio_co_dinh: datetime | None = None
        dd = kho.dai_doi()
        self.setWindowTitle(f"{dd.get('ten', 'Đại đội')} · Quản lý chế độ ngày, tuần")
        self.setMinimumSize(1280, 760)

        goc = QWidget()
        ngang = QHBoxLayout(goc)
        ngang.setContentsMargins(0, 0, 0, 0)
        ngang.setSpacing(0)

        # ---------------------------------------------------------------- cột trái
        cot = _CotTrai()
        cot.setFixedWidth(268)
        doc = QVBoxLayout(cot)
        doc.setContentsMargins(0, 22, 8, 18)
        doc.setSpacing(0)
        dau = QHBoxLayout()
        dau.setContentsMargins(22, 0, 16, 0)
        dau.setSpacing(12)
        dau.addWidget(HuyHieu(48))
        ten = QVBoxLayout()
        ten.setSpacing(0)
        ten.addWidget(nhan(hoa(dd.get("ten", "Đại đội")), phong(PHONG_HUY_HIEU, 23), Mau.CHU))
        ten.addWidget(nhan(f"// {hoa(kho.doc('ten_cap_tren', ''))}", phong_nhan(9.5), Mau.VANG))
        dau.addLayout(ten, 1)
        doc.addLayout(dau)
        doc.addSpacing(30)
        doc.addWidget(self._nhan_muc("PHÂN HỆ"))
        doc.addSpacing(8)
        self.dieu_huong = DieuHuong(PHAN_HE)
        doc.addWidget(self.dieu_huong)
        doc.addStretch(1)
        doc.addWidget(self._nhan_muc("TRẠNG THÁI"))
        doc.addSpacing(10)
        tt = QHBoxLayout()
        tt.setContentsMargins(24, 0, 16, 0)
        tt.setSpacing(8)
        tt.addWidget(ChamNhay(Mau.REU))
        tt.addWidget(nhan("NGOẠI TUYẾN · DỮ LIỆU CỤC BỘ", phong_nhan(10), Mau.REU), 1)
        doc.addLayout(tt)
        doc.addSpacing(16)
        nd = kho.nguoi_dung or {}
        o_nd = QHBoxLayout()
        o_nd.setContentsMargins(24, 12, 16, 0)
        o_nd.setSpacing(10)
        vuong = QLabel((nd.get("ho_ten") or "?")[:1].upper())
        vuong.setFixedSize(36, 36)
        vuong.setAlignment(Qt.AlignmentFlag.AlignCenter)
        vuong.setFont(phong(PHONG_TIEU_DE, 16, QFont.Weight.Bold))
        vuong.setStyleSheet(f"background:{Mau.NEN_NOI}; color:{Mau.VANG}; border:1px solid {Mau.VANG_TOI};")
        o_nd.addWidget(vuong)
        tt_nd = QVBoxLayout()
        tt_nd.setSpacing(0)
        tt_nd.addWidget(nhan(nd.get("ho_ten", "Khách"), phong(co=14.5, dam=QFont.Weight.DemiBold), Mau.CHU))
        tt_nd.addWidget(nhan(hoa(nd.get("chuc_vu", "")), phong_nhan(9.5), Mau.CHU_MO))
        o_nd.addLayout(tt_nd, 1)
        doc.addLayout(o_nd)
        doc.addSpacing(12)
        doc.addWidget(nhan(f"      PHIÊN BẢN {__version__}", phong_nhan(9), Mau.CHU_MO))
        ngang.addWidget(cot)

        # ---------------------------------------------------------------- phải
        phai = QWidget()
        doc_phai = QVBoxLayout(phai)
        doc_phai.setContentsMargins(0, 0, 0, 0)
        doc_phai.setSpacing(0)
        tren = _ThanhTren()
        tren.setFixedHeight(68)
        hang_tren = QHBoxLayout(tren)
        hang_tren.setContentsMargins(36, 8, 30, 8)
        hang_tren.setSpacing(12)
        self.cham = ChamNhay(Mau.VANG)
        hang_tren.addWidget(self.cham)
        khoi = QVBoxLayout()
        khoi.setSpacing(0)
        self.nhan_dang = nhan("", phong_nhan(10), Mau.VANG)
        self.nhan_che_do = nhan("", phong(PHONG_TIEU_DE, 17, QFont.Weight.DemiBold, gian=0.8), Mau.CHU)
        khoi.addWidget(self.nhan_dang)
        khoi.addWidget(self.nhan_che_do)
        hang_tren.addLayout(khoi)
        hang_tren.addSpacing(36)
        khoi2 = QVBoxLayout()
        khoi2.setSpacing(0)
        khoi2.addWidget(nhan("TIẾP THEO", phong_nhan(10), Mau.CHU_MO))
        self.nhan_tiep = nhan("", phong(PHONG_TIEU_DE, 14, QFont.Weight.Medium), Mau.CHU_PHU)
        khoi2.addWidget(self.nhan_tiep)
        hang_tren.addLayout(khoi2)
        hang_tren.addStretch(1)
        self.dong_ho = DongHo()
        hang_tren.addWidget(self.dong_ho)
        doc_phai.addWidget(tren)

        nen = NenLuoi()
        lop = QVBoxLayout(nen)
        lop.setContentsMargins(0, 0, 0, 0)
        self.ngan_xep = NganXep()
        lop.addWidget(self.ngan_xep)
        doc_phai.addWidget(nen, 1)
        ngang.addWidget(phai, 1)
        self.setCentralWidget(goc)

        from chedongaytuan.giao_dien.man_hinh import (bao_cao, che_do_ngay, che_do_tuan, danh_muc, quan_nhan,
                                                      quan_so, tong_quan)
        self.man_hinh = [
            tong_quan.ManHinhTongQuan(kho, self),
            quan_nhan.ManHinhQuanNhan(kho, self),
            quan_so.ManHinhQuanSo(kho, self),
            che_do_ngay.ManHinhCheDoNgay(kho, self),
            che_do_tuan.ManHinhCheDoTuan(kho, self),
            bao_cao.ManHinhBaoCao(kho, self),
            danh_muc.ManHinhDanhMuc(kho, self),
        ]
        for mh in self.man_hinh:
            self.ngan_xep.addWidget(mh)
        self.thong_bao = ThongBaoNhanh(self)
        self.dieu_huong.chon.connect(self.mo)
        self.man_hinh[0].lam_moi()

        self._gio = QTimer(self, interval=30_000)
        self._gio.timeout.connect(self.cap_nhat_thanh_tren)
        self._gio.start()
        self.cap_nhat_thanh_tren()

    def _nhan_muc(self, van_ban: str) -> QWidget:
        w = nhan(f"// {van_ban}", phong_nhan(10), Mau.CHU_MO)
        w.setContentsMargins(26, 0, 0, 0)
        return w

    def mo(self, i: int, hieu_ung: bool = True) -> None:
        self.dieu_huong.dat_chon(i, phat=False)
        self.man_hinh[i].lam_moi()
        self.ngan_xep.chuyen(i, hieu_ung)

    def cap_nhat_thanh_tren(self) -> None:
        bay_gio = self.bay_gio_co_dinh or datetime.now()
        self.dong_ho.luc_co_dinh = self.bay_gio_co_dinh
        luc = bay_gio.time()
        m = luc.hour * 60 + luc.minute
        dang, tiep = None, None
        khoang_tiep = 24 * 60
        for cd in self.kho.danh_sach_che_do("ngay") + [
                c for c in self.kho.danh_sach_che_do("tuan") if c["thu"] == bay_gio.weekday()]:
            for k in cd["khung_gio"]:
                if khung_dang_dien_ra(k["bat_dau"], k["ket_thuc"], luc):
                    dang = (cd, k)
                kc = (phut(k["bat_dau"]) - m) % (24 * 60)
                if 0 < kc < khoang_tiep:
                    khoang_tiep, tiep = kc, (cd, k)
        if dang:
            cd, k = dang
            self.nhan_dang.setText("ĐANG DIỄN RA")
            self.nhan_che_do.setText(f"{hoa(cd['ten'])}   {k['bat_dau']}–{k['ket_thuc']}")
        else:
            self.nhan_dang.setText("NGOÀI GIỜ CHẾ ĐỘ")
            self.nhan_che_do.setText("SINH HOẠT TỰ DO")
        if tiep:
            cd, k = tiep
            self.nhan_tiep.setText(f"{k['bat_dau']}  {cd['ten']}  ·  sau {khoang_tiep // 60:d} giờ {khoang_tiep % 60:02d} phút"
                                   if khoang_tiep >= 60 else f"{k['bat_dau']}  {cd['ten']}  ·  sau {khoang_tiep} phút")
