"""Cửa sổ chính: cột điều hướng, thanh trạng thái trên cùng, vùng nội dung có nền lưới."""

from __future__ import annotations

import math
from datetime import datetime

from PySide6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QTimer, QVariantAnimation, Signal
from PySide6.QtGui import QFont, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import (QGraphicsOpacityEffect, QHBoxLayout, QLabel, QMainWindow, QVBoxLayout,
                               QWidget)

from chedongaytuan import __version__
from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.giao_dien.chu_de import PHONG_HUY_HIEU, PHONG_TIEU_DE, Mau, phong, phong_nhan
from chedongaytuan.giao_dien.thanh_phan import (ChamNhay, DieuHuong, DongHo, HuyHieu, NenLuoi, NganXep,
                                                ThongBaoNhanh, duong_vat, hoa, nhan, ve_soc)
from chedongaytuan.nghiep_vu.che_do_mac_dinh import MUA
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
    """Cột điều hướng tự thu gọn: bình thường chỉ lộ dải hẹp (huy hiệu + số thứ tự phân hệ);
    lia chuột vào thì trượt mở đè lên nội dung, rời chuột thì thu lại."""

    HEP = 84
    RONG = 268

    def __init__(self, parent):
        super().__init__(parent)
        self.do_mo = 0.0
        self.mo_rong_co_dinh = False  # dùng khi chụp ảnh / kiểm thử
        self.theo_chuot = True        # tắt khi chụp ảnh (con trỏ ảo có thể nằm trên cột)
        self.ben_trong = QWidget(self)
        self.ben_trong.setFixedWidth(self.RONG)
        self.ben_trong.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.chu_mo_dan: list[QWidget] = []
        self.man_che: QWidget | None = None
        self._hieu_ung = QVariantAnimation(self)
        self._hieu_ung.valueChanged.connect(self._dat_do_mo)
        self._cho = QTimer(self, singleShot=True)
        self._cho.timeout.connect(self._thuc_hien)
        self._muon_mo = False
        self.setMouseTracking(True)

    def lam_mo_dan(self, *w: QWidget) -> None:
        """Các chữ chỉ hiện khi cột mở rộng (mờ dần theo độ mở)."""
        for x in w:
            hu = QGraphicsOpacityEffect(x)
            hu.setOpacity(0.0)
            x.setGraphicsEffect(hu)
            self.chu_mo_dan.append(x)

    # ---------------------------------------------------------------- lia chuột
    def enterEvent(self, _):
        self._hen(True, 90)

    def leaveEvent(self, _):
        self._hen(False, 260)

    def _hen(self, mo: bool, tre: int) -> None:
        if not self.theo_chuot:
            return
        self._muon_mo = mo
        self._cho.start(tre)

    def _thuc_hien(self) -> None:
        dich = 1.0 if self._muon_mo or self.mo_rong_co_dinh else 0.0
        if abs(dich - self.do_mo) < 1e-3:
            return
        self._hieu_ung.stop()
        self._hieu_ung.setStartValue(self.do_mo)
        self._hieu_ung.setEndValue(dich)
        self._hieu_ung.setDuration(int((300 if dich else 230) * abs(dich - self.do_mo)) + 40)
        self._hieu_ung.setEasingCurve(QEasingCurve.Type.OutCubic if dich else QEasingCurve.Type.InOutCubic)
        self._hieu_ung.start()

    def dat_mo(self, mo: bool, hieu_ung: bool = True) -> None:
        self._muon_mo = mo
        if hieu_ung:
            self._thuc_hien()
        else:
            self._hieu_ung.stop()
            self._dat_do_mo(1.0 if mo else 0.0)

    def _dat_do_mo(self, v) -> None:
        self.do_mo = float(v)
        rong = round(self.HEP + (self.RONG - self.HEP) * self.do_mo)
        self.resize(rong, self.height())
        a = max(0.0, min(1.0, (self.do_mo - 0.35) / 0.65))
        for x in self.chu_mo_dan:
            x.graphicsEffect().setOpacity(a)
        dh = getattr(self, "dieu_huong", None)
        if dh is not None:
            dh.rong_hien = rong - 8
            dh.do_mo = self.do_mo
            dh.update()
        if self.man_che is not None:
            self.man_che.setVisible(self.do_mo > 0.01)
            self.man_che.update()
        self.update()

    def resizeEvent(self, e):
        self.ben_trong.setGeometry(0, 0, self.RONG, self.height())
        super().resizeEvent(e)

    def paintEvent(self, _):
        p = QPainter(self)
        p.fillRect(self.rect(), Q("#0A0D0A"))
        p.setPen(QPen(Q(Mau.VIEN), 1))
        p.drawLine(self.width() - 1, 0, self.width() - 1, self.height())
        # dải sọc dọc mảnh sát mép phải
        ve_soc(p, QRectF(self.width() - 7, 0, 5, self.height()), Q(Mau.VIEN, 160), 9, 1)
        if self.do_mo > 0:  # viền vàng sáng dần khi mở
            p.fillRect(QRectF(self.width() - 2, 0, 2, self.height()), Q(Mau.VANG, int(150 * self.do_mo)))


class _ManChe(QWidget):
    """Lớp phủ tối nhẹ trên nội dung khi cột trái mở rộng, kèm bóng đổ sát mép cột. Không nhận chuột."""

    def __init__(self, parent, cot: _CotTrai):
        super().__init__(parent)
        self.cot = cot
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.hide()

    def paintEvent(self, _):
        p = QPainter(self)
        m = self.cot.do_mo
        p.fillRect(self.rect(), Q("#050705", int(120 * m)))
        x = self.cot.width()
        bong = QLinearGradient(x, 0, x + 36, 0)
        bong.setColorAt(0, Q("#000000", int(170 * m)))
        bong.setColorAt(1, Q("#000000", 0))
        p.fillRect(QRectF(x, 0, 36, self.height()), bong)


class _Goc(QWidget):
    """Khung gốc: giữ cột trái và lớp phủ nằm đè, luôn cao bằng cửa sổ."""

    def __init__(self):
        super().__init__()
        self.cot: _CotTrai | None = None
        self.man_che: _ManChe | None = None

    def resizeEvent(self, e):
        if self.cot is not None:
            self.cot.resize(self.cot.width(), self.height())
        if self.man_che is not None:
            self.man_che.setGeometry(self.rect())
        super().resizeEvent(e)


class _ChipMua(QWidget):
    """Mùa đang áp dụng trên thanh trên cùng; bấm để chuyển mùa nóng ↔ mùa lạnh."""

    bam = Signal()

    def __init__(self):
        super().__init__()
        self.mua = "nong"
        self._re = False
        self.setFixedSize(132, 40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Thời gian biểu đang áp dụng. Bấm để chuyển mùa nóng / mùa lạnh.")

    def dat(self, mua: str) -> None:
        self.mua = mua
        self.update()

    def enterEvent(self, _):
        self._re = True
        self.update()

    def leaveEvent(self, _):
        self._re = False
        self.update()

    def mousePressEvent(self, _):
        self.bam.emit()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        mau = Mau.CAM if self.mua == "nong" else Mau.THEP
        r = QRectF(self.rect()).adjusted(0.5, 4.5, -0.5, -4.5)
        d = duong_vat(r, 7, "tl br")
        p.fillPath(d, Q(mau, 46 if self._re else 22))
        p.setPen(QPen(Q(mau, 230 if self._re else 150), 1))
        p.drawPath(d)
        # biểu tượng: mặt trời (mùa nóng) / bông tuyết (mùa lạnh) vẽ bằng nét
        c = QPointF(r.left() + 18, r.center().y())
        p.setPen(QPen(Q(mau), 1.6))
        if self.mua == "nong":
            p.drawEllipse(c, 4.2, 4.2)
            for i in range(8):
                a = math.radians(i * 45)
                p.drawLine(QPointF(c.x() + 6.5 * math.cos(a), c.y() + 6.5 * math.sin(a)),
                           QPointF(c.x() + 9 * math.cos(a), c.y() + 9 * math.sin(a)))
        else:
            for i in range(3):
                a = math.radians(i * 60 + 90)
                p.drawLine(QPointF(c.x() - 8.5 * math.cos(a), c.y() - 8.5 * math.sin(a)),
                           QPointF(c.x() + 8.5 * math.cos(a), c.y() + 8.5 * math.sin(a)))
        p.setFont(phong(PHONG_TIEU_DE, 11.5, QFont.Weight.Bold, gian=1.2))
        p.setPen(Q(mau))
        p.drawText(r.adjusted(34, 0, -6, 0), Qt.AlignmentFlag.AlignVCenter, hoa(MUA[self.mua]))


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

        goc = _Goc()
        ngang = QHBoxLayout(goc)
        ngang.setContentsMargins(_CotTrai.HEP, 0, 0, 0)  # chừa chỗ cho dải hẹp của cột trái
        ngang.setSpacing(0)

        # ---------------------------------------------------------------- cột trái (nằm đè, tự thu gọn)
        cot = _CotTrai(goc)
        self.cot_trai = cot
        doc = QVBoxLayout(cot.ben_trong)
        doc.setContentsMargins(0, 22, 8, 18)
        doc.setSpacing(0)
        dau = QHBoxLayout()
        dau.setContentsMargins(22, 0, 16, 0)
        dau.setSpacing(12)
        dau.addWidget(HuyHieu(48))
        khoi_ten = QWidget()
        ten = QVBoxLayout(khoi_ten)
        ten.setContentsMargins(0, 0, 0, 0)
        ten.setSpacing(0)
        ten.addWidget(nhan(hoa(dd.get("ten", "Đại đội")), phong(PHONG_HUY_HIEU, 23), Mau.CHU))
        ten.addWidget(nhan(hoa(kho.doc("ten_cap_tren", "")), phong_nhan(9.5), Mau.VANG))
        dau.addWidget(khoi_ten, 1)
        doc.addLayout(dau)
        doc.addSpacing(30)
        nhan_muc = self._nhan_muc("CHỨC NĂNG")
        doc.addWidget(nhan_muc)
        doc.addSpacing(8)
        self.dieu_huong = DieuHuong(PHAN_HE)
        cot.dieu_huong = self.dieu_huong
        doc.addWidget(self.dieu_huong)
        doc.addStretch(1)
        tt = QHBoxLayout()
        tt.setContentsMargins(24, 0, 16, 0)
        tt.setSpacing(8)
        tt.addWidget(ChamNhay(Mau.REU))
        nhan_luu = nhan("Dữ liệu lưu trên máy này", phong(co=13), Mau.REU)
        tt.addWidget(nhan_luu, 1)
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
        khoi_nd = QWidget()
        tt_nd = QVBoxLayout(khoi_nd)
        tt_nd.setContentsMargins(0, 0, 0, 0)
        tt_nd.setSpacing(0)
        tt_nd.addWidget(nhan(nd.get("ho_ten", "Khách"), phong(co=14.5, dam=QFont.Weight.DemiBold), Mau.CHU))
        tt_nd.addWidget(nhan(hoa(nd.get("chuc_vu", "")), phong_nhan(9.5), Mau.CHU_MO))
        o_nd.addWidget(khoi_nd, 1)
        doc.addLayout(o_nd)
        doc.addSpacing(12)
        nhan_pb = nhan(f"      Phiên bản {__version__.split('a')[0]} (thử nghiệm)", phong(co=12), Mau.CHU_MO)
        doc.addWidget(nhan_pb)
        cot.lam_mo_dan(khoi_ten, nhan_muc, nhan_luu, khoi_nd, nhan_pb)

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
        self.chip_mua = _ChipMua()
        self.chip_mua.bam.connect(self.doi_mua)
        hang_tren.addWidget(self.chip_mua)
        hang_tren.addSpacing(18)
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
        man_che = _ManChe(goc, cot)
        cot.man_che = man_che
        goc.cot, goc.man_che = cot, man_che
        man_che.raise_()
        cot.raise_()
        cot.dat_mo(False, hieu_ung=False)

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

    def doi_mua(self) -> None:
        """Chuyển mùa nóng ↔ mùa lạnh: đổi toàn bộ thời gian biểu đang áp dụng."""
        moi = "lanh" if self.kho.mua_hien_tai() == "nong" else "nong"
        self.kho.dat_mua(moi)
        self.cap_nhat_thanh_tren()
        self.mo(self.dieu_huong.dang_chon, hieu_ung=False)
        self.thong_bao.bao(f"Đã chuyển sang thời gian biểu {MUA[moi].lower()}")

    def _nhan_muc(self, van_ban: str) -> QWidget:
        w = nhan(van_ban, phong_nhan(10), Mau.CHU_MO)
        w.setContentsMargins(26, 0, 0, 0)
        return w

    def mo(self, i: int, hieu_ung: bool = True) -> None:
        self.dieu_huong.dat_chon(i, phat=False)
        self.man_hinh[i].lam_moi()
        self.ngan_xep.chuyen(i, hieu_ung)
        if hieu_ung and not self.cot_trai.mo_rong_co_dinh:
            self.cot_trai.dat_mo(False)  # chọn xong thì thu cột lại, nhường chỗ cho nội dung

    def cap_nhat_thanh_tren(self) -> None:
        bay_gio = self.bay_gio_co_dinh or datetime.now()
        self.dong_ho.luc_co_dinh = self.bay_gio_co_dinh
        luc = bay_gio.time()
        m = luc.hour * 60 + luc.minute
        dang, tiep = None, None
        khoang_tiep = 24 * 60
        self.chip_mua.dat(self.kho.mua_hien_tai())
        for cd in self.kho.danh_sach_che_do("ngay") + [
                c for c in self.kho.danh_sach_che_do("tuan") if c["thu"] == bay_gio.weekday()]:
            if not cd.get("dai_doi_thuc_hien", 1):
                continue
            for k in cd["khung_gio"]:
                if khung_dang_dien_ra(k["bat_dau"], k["ket_thuc"], luc):
                    dang = (cd, k)
                kc = (phut(k["bat_dau"]) - m) % (24 * 60)
                if 0 < kc < khoang_tiep:
                    khoang_tiep, tiep = kc, (cd, k)
        if dang:
            cd, k = dang
            self.nhan_dang.setText("ĐANG DIỄN RA")
            self.nhan_che_do.setText(f"{hoa(k['ghi_chu'] or cd['ten'])}   {k['bat_dau']}–{k['ket_thuc']}")
        else:
            self.nhan_dang.setText("NGOÀI GIỜ CHẾ ĐỘ")
            self.nhan_che_do.setText("GIỜ TỰ DO")
        if tiep:
            cd, k = tiep
            self.nhan_tiep.setText(f"{k['bat_dau']}  {k['ghi_chu'] or cd['ten']}  ·  sau {khoang_tiep // 60:d} giờ {khoang_tiep % 60:02d} phút"
                                   if khoang_tiep >= 60 else f"{k['bat_dau']}  {cd['ten']}  ·  sau {khoang_tiep} phút")
