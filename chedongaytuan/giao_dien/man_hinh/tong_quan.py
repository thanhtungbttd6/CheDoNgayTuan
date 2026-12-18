"""01 – Bảng chỉ huy: tổng quan quân số, thời gian biểu hôm nay, chế độ tuần, nhắc việc."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QFont, QPainter, QPen
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from chedongaytuan.giao_dien.chu_de import PHONG_TIEU_DE, Mau, phong, phong_nhan, phong_so
from chedongaytuan.giao_dien.man_hinh.co_so import ManHinh
from chedongaytuan.giao_dien.thanh_phan import (KhungVat, NutLenh, TheChiSo, ThanhDoan, duong_vat, hoa, nhan,
                                                ve_chip, ve_soc)
from chedongaytuan.nghiep_vu import danh_muc as dm
from chedongaytuan.nghiep_vu.thong_ke import khung_dang_dien_ra, lap_nhac_viec, phut, ti_le_hoan_thanh, tinh_quan_so

Q = Mau.q


class DongThoiGian(QWidget):
    """Biểu đồ thời gian biểu trong ngày: mỗi chế độ một làn, các khung giờ là thanh vát, vạch vàng = hiện tại."""

    TRAI = 230
    PHAI = 92
    CAO_LAN = 30
    DAU = 34
    BAT_DAU = 5 * 60
    KET_THUC = 22 * 60 + 30

    def __init__(self, parent=None):
        super().__init__(parent)
        self.che_do: list[dict] = []
        self.tong_hop: dict[int, tuple[int, int, int]] = {}  # id -> (hoàn thành, đã đánh giá, tổng ô)
        self.bay_gio = datetime.now()

    def dat(self, che_do, tong_hop, bay_gio):
        self.che_do, self.tong_hop, self.bay_gio = che_do, tong_hop, bay_gio
        self.setFixedHeight(self.DAU + self.CAO_LAN * len(che_do) + 8)
        self.update()

    def _x(self, m: int) -> float:
        rong = self.width() - self.TRAI - self.PHAI
        return self.TRAI + (m - self.BAT_DAU) / (self.KET_THUC - self.BAT_DAU) * rong

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        cuoi_y = self.DAU + self.CAO_LAN * len(self.che_do)
        # trục giờ
        p.setFont(phong(PHONG_TIEU_DE, 10.5, QFont.Weight.Medium))
        for gio in range(5, 23):
            x = self._x(gio * 60)
            p.setPen(QPen(Q(Mau.VIEN), 1, Qt.PenStyle.SolidLine if gio % 3 == 0 else Qt.PenStyle.DotLine))
            p.drawLine(QPointF(x, self.DAU - 6), QPointF(x, cuoi_y))
            p.setPen(Q(Mau.CHU_MO if gio % 3 else Mau.CHU_PHU))
            p.drawText(QRectF(x - 20, 4, 40, 18), Qt.AlignmentFlag.AlignCenter, f"{gio:02d}")
        bay_gio_m = self.bay_gio.hour * 60 + self.bay_gio.minute
        for i, cd in enumerate(self.che_do):
            y = self.DAU + i * self.CAO_LAN
            thuc_hien = bool(cd.get("dai_doi_thuc_hien", 1))
            dang = thuc_hien and any(khung_dang_dien_ra(k["bat_dau"], k["ket_thuc"], self.bay_gio.time())
                                     for k in cd["khung_gio"])
            if dang:
                p.fillRect(QRectF(0, y + 1, w, self.CAO_LAN - 2), Q(Mau.VANG, 16))
                p.fillRect(QRectF(0, y + 6, 3, self.CAO_LAN - 12), Q(Mau.VANG))
            elif i % 2 == 0:
                p.fillRect(QRectF(0, y, w, self.CAO_LAN), Q("#FFFFFF", 5))
            p.setFont(phong(PHONG_TIEU_DE, 11, QFont.Weight.Bold))
            p.setPen(Q(Mau.VANG if dang else Mau.CHU_MO))
            p.drawText(QRectF(12, y, 30, self.CAO_LAN), Qt.AlignmentFlag.AlignVCenter, f"{i + 1:02d}")
            p.setFont(phong(co=14, dam=QFont.Weight.DemiBold if dang else QFont.Weight.Medium))
            p.setPen(Q(Mau.CHU if dang else (Mau.CHU_PHU if thuc_hien else Mau.CHU_MO)))
            p.drawText(QRectF(42, y, self.TRAI - 50, self.CAO_LAN), Qt.AlignmentFlag.AlignVCenter,
                       p.fontMetrics().elidedText(cd["ten"], Qt.TextElideMode.ElideRight, int(self.TRAI - 50)))
            for k in cd["khung_gio"]:
                bd, kt = phut(k["bat_dau"]), phut(k["ket_thuc"])
                doan = [(bd, kt)] if kt > bd else [(bd, self.KET_THUC), (self.BAT_DAU, kt)]
                for a, b in doan:
                    a, b = max(a, self.BAT_DAU), min(b, self.KET_THUC)
                    if b <= a:
                        continue
                    r = QRectF(self._x(a), y + 7, max(6.0, self._x(b) - self._x(a)), self.CAO_LAN - 14)
                    qua = b <= bay_gio_m
                    mau = Mau.VANG if dang else (Mau.REU if qua else Mau.THEP) if thuc_hien else Mau.CHU_MO
                    d = duong_vat(r, min(5.0, r.width() / 3), "tl br")
                    p.fillPath(d, Q(mau, 200 if dang else (110 if qua else 70)))
                    p.setPen(QPen(Q(mau), 1))
                    p.drawPath(d)
            chip = QRectF(w - self.PHAI + 12, y + 4, self.PHAI - 16, self.CAO_LAN - 8)
            if not thuc_hien:
                ve_soc(p, chip.adjusted(2, 4, -2, -4), Q(Mau.VIEN_SANG, 150), 7, 1)
                continue
            ht, dg, tong = self.tong_hop.get(cd["id"]) or (0, 0, 0)
            if dg == 0:
                ve_chip(p, chip, "—", Mau.CHU_MO)
            else:
                mau = Mau.REU if ht == dg else (Mau.CAM if ht >= dg / 2 else Mau.DO)
                ve_chip(p, chip, f"{ht}/{tong}", mau, ht == dg == tong)
        # vạch hiện tại
        if self.BAT_DAU <= bay_gio_m <= self.KET_THUC:
            x = self._x(bay_gio_m)
            p.setPen(QPen(Q(Mau.VANG), 1.5))
            p.drawLine(QPointF(x, self.DAU - 4), QPointF(x, cuoi_y + 4))
            nhan_r = QRectF(x - 26, self.DAU - 22, 52, 16)
            p.fillPath(duong_vat(nhan_r, 4, "tl br"), Q(Mau.VANG))
            p.setPen(Q("#141106"))
            p.setFont(phong(PHONG_TIEU_DE, 10.5, QFont.Weight.Bold))
            p.drawText(nhan_r, Qt.AlignmentFlag.AlignCenter, self.bay_gio.strftime("%H:%M"))


class DongDonVi(QWidget):
    """Một dòng quân số của đơn vị: ký hiệu lớn, tên, thanh đoạn, số có mặt / tổng."""

    def __init__(self, parent=None):
        super().__init__(parent)
        bo = QHBoxLayout(self)
        bo.setContentsMargins(0, 4, 0, 4)
        bo.setSpacing(14)
        self.ky_hieu = nhan("", phong_so(19), Mau.CHU)
        self.ky_hieu.setFixedWidth(104)
        giua = QVBoxLayout()
        giua.setSpacing(5)
        self.ten = nhan("", phong(co=13.5, dam=QFont.Weight.Medium), Mau.CHU_PHU)
        self.thanh = ThanhDoan(30, Mau.REU, 9)
        giua.addWidget(self.ten)
        giua.addWidget(self.thanh)
        self.so = QLabel()
        self.so.setTextFormat(Qt.TextFormat.RichText)
        self.so.setFixedWidth(110)
        self.so.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        bo.addWidget(self.ky_hieu)
        bo.addLayout(giua, 1)
        bo.addWidget(self.so)

    def dat(self, ky_hieu, ten, co_mat, tong, vang_chi_tiet):
        self.ky_hieu.setText(ky_hieu)
        self.ten.setText(f"{ten}   ·   {vang_chi_tiet}" if vang_chi_tiet else ten)
        ti_le = co_mat / tong if tong else 0
        self.thanh.mau = Mau.REU if ti_le >= 0.9 else (Mau.CAM if ti_le >= 0.8 else Mau.DO)
        self.thanh.dat_ti_le(ti_le)
        self.so.setText(f"<span style='font-family:Chakra Petch; font-size:22px; font-weight:700; color:{Mau.CHU}'>"
                        f"{co_mat}</span><span style='font-family:Chakra Petch; font-size:14px; color:{Mau.CHU_MO}'>"
                        f" / {tong}</span>")


class TheNhac(QWidget):
    """Một mục nhắc việc: dải màu theo mức độ, vạch sọc với mục khẩn."""

    MAU = {"khan": Mau.DO, "canh_bao": Mau.CAM, "thong_tin": Mau.THEP}
    NHAN = {"khan": "KHẨN", "canh_bao": "CHÚ Ý", "thong_tin": "THÔNG TIN"}

    def __init__(self, muc, parent=None):
        super().__init__(parent)
        self.muc = muc
        self.setMinimumHeight(62)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        mau = self.MAU[self.muc.muc_do]
        d = duong_vat(r, 8, "br")
        p.fillPath(d, Q(mau, 18))
        p.setPen(QPen(Q(mau, 90), 1))
        p.drawPath(d)
        p.fillRect(QRectF(r.left(), r.top(), 4, r.height()), Q(mau))
        if self.muc.muc_do == "khan":
            ve_soc(p, QRectF(r.right() - 64, r.top() + 1, 60, 6), Q(mau, 150), 7, 2)
        ve_chip(p, QRectF(16, 10, 78, 18), self.NHAN[self.muc.muc_do], mau, self.muc.muc_do == "khan")
        p.setPen(Q(Mau.CHU))
        p.setFont(phong(co=14.5, dam=QFont.Weight.DemiBold))
        p.drawText(QRectF(104, 6, r.width() - 112, 24), Qt.AlignmentFlag.AlignVCenter,
                   p.fontMetrics().elidedText(self.muc.tieu_de, Qt.TextElideMode.ElideRight, int(r.width() - 112)))
        p.setPen(Q(Mau.CHU_PHU))
        p.setFont(phong(co=13))
        p.drawText(QRectF(16, 32, r.width() - 24, 22), Qt.AlignmentFlag.AlignVCenter,
                   p.fontMetrics().elidedText(self.muc.chi_tiet, Qt.TextElideMode.ElideRight, int(r.width() - 24)))


class TheCheDoTuan(QWidget):
    """Ô chế độ tuần trên bảng chỉ huy."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(118)
        self.cd: dict | None = None
        self.ngay: date | None = None
        self.trang_thai: list[tuple[str, str]] = []

    def dat(self, cd, ngay, trang_thai):
        self.cd, self.ngay, self.trang_thai = cd, ngay, trang_thai
        self.update()

    def paintEvent(self, _):
        if not self.cd:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        d = duong_vat(r, 10, "tl br")
        p.fillPath(d, Q(Mau.NEN_SAU))
        p.setPen(QPen(Q(Mau.VIEN), 1))
        p.drawPath(d)
        p.setFont(phong(PHONG_TIEU_DE, 11, QFont.Weight.Bold, gian=1.2))
        p.setPen(Q(Mau.VANG))
        kg = self.cd["khung_gio"]
        k = {"bat_dau": kg[0]["bat_dau"], "ket_thuc": kg[-1]["ket_thuc"]} if kg else {"bat_dau": "", "ket_thuc": ""}
        p.drawText(QRectF(16, 10, r.width() - 32, 18), Qt.AlignmentFlag.AlignVCenter,
                   f"{hoa(dm.THU[self.cd['thu'] or 0])} · {self.ngay:%d.%m} · {k['bat_dau']}–{k['ket_thuc']}")
        p.setFont(phong(PHONG_TIEU_DE, 16, QFont.Weight.DemiBold))
        p.setPen(Q(Mau.CHU))
        p.drawText(QRectF(16, 30, r.width() - 32, 28), Qt.AlignmentFlag.AlignVCenter, hoa(self.cd["ten"]))
        x = 16.0
        buoc = min(64.0, (r.width() - 32) / max(1, len(self.trang_thai)))
        from chedongaytuan.giao_dien.chu_de import KY_HIEU_TRANG_THAI, MAU_TRANG_THAI
        for ky_hieu, tt in self.trang_thai:
            p.setFont(phong(PHONG_TIEU_DE, 10, QFont.Weight.DemiBold))
            p.setPen(Q(Mau.CHU_MO))
            p.drawText(QRectF(x, 66, buoc - 4, 14), Qt.AlignmentFlag.AlignLeft,
                       p.fontMetrics().elidedText(ky_hieu, Qt.TextElideMode.ElideRight, int(buoc - 4)))
            ve_chip(p, QRectF(x, 82, buoc - 6, 22), KY_HIEU_TRANG_THAI[tt], MAU_TRANG_THAI[tt], tt == "hoan_thanh")
            x += buoc


class ManHinhTongQuan(ManHinh):
    MA = "TRANG CHỦ"
    TIEU_DE = "Tổng quan đại đội"
    MO_TA = "Tình hình quân số và kết quả thực hiện chế độ của đơn vị trong ngày hôm nay"

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        self.bay_gio_co_dinh: datetime | None = None
        nut = NutLenh("Làm mới", "phu", "⟳")
        nut.clicked.connect(self.lam_moi)
        self.tieu_de.hanh_dong.addWidget(nut)

        hang_so = QHBoxLayout()
        hang_so.setSpacing(16)
        self.the_tong = TheChiSo("Quân số", "Toàn đại đội", Mau.CHU)
        self.the_co_mat = TheChiSo("Có mặt", "Đang ở đơn vị", Mau.REU)
        self.the_vang = TheChiSo("Vắng mặt", "Phép, ốm, công tác...", Mau.CAM)
        self.the_che_do = TheChiSo("Chế độ hoàn thành", "Tính đến giờ này", Mau.VANG, "%")
        for t in (self.the_tong, self.the_co_mat, self.the_vang, self.the_che_do):
            hang_so.addWidget(t)
        self.bo.addLayout(hang_so)

        luoi = QGridLayout()
        luoi.setHorizontalSpacing(16)
        luoi.setVerticalSpacing(16)
        self.khung_tg = KhungVat("Thời gian biểu hôm nay", nhan_manh=True)
        self.dong_tg = DongThoiGian()
        self.khung_tg.noi_dung.addWidget(self.dong_tg)
        self.chu_thich = nhan("", phong(co=12.5), Mau.CHU_MO)
        self.khung_tg.thanh_tieu_de.addWidget(self.chu_thich)
        luoi.addWidget(self.khung_tg, 0, 0, 1, 2)

        self.khung_dv = KhungVat("Quân số theo đơn vị")
        self.dong_dv: list[DongDonVi] = []
        luoi.addWidget(self.khung_dv, 1, 0)

        self.khung_nhac = KhungVat("Nhắc việc")
        self.so_nhac = nhan("", phong_nhan(10.5), Mau.CHU_MO)
        self.khung_nhac.thanh_tieu_de.addWidget(self.so_nhac)
        self.vung_nhac = QVBoxLayout()
        self.vung_nhac.setSpacing(8)
        self.khung_nhac.noi_dung.addLayout(self.vung_nhac)
        self.khung_nhac.noi_dung.addStretch(1)
        luoi.addWidget(self.khung_nhac, 1, 1)

        self.khung_tuan = KhungVat("Chế độ tuần này")
        hang_tuan = QHBoxLayout()
        hang_tuan.setSpacing(12)
        self.the_tuan = [TheCheDoTuan() for _ in range(3)]
        for t in self.the_tuan:
            hang_tuan.addWidget(t)
        self.khung_tuan.noi_dung.addLayout(hang_tuan)
        luoi.addWidget(self.khung_tuan, 2, 0, 1, 2)
        luoi.setColumnStretch(0, 3)
        luoi.setColumnStretch(1, 2)
        self.bo.addLayout(luoi)
        self.bo.addStretch(1)

    def lam_moi(self):
        bay_gio = self.bay_gio_co_dinh or datetime.now()
        hom_nay = bay_gio.date()
        kho = self.kho
        quan_nhan = kho.danh_sach_quan_nhan()
        vang = kho.danh_sach_vang()
        tong, theo = tinh_quan_so(quan_nhan, vang, hom_nay)
        don_vi = kho.don_vi_con()

        ly_do = ", ".join(f"{dm.LY_DO_VANG[m]} {n}" for m, n in tong.theo_ly_do.most_common(3))
        self.the_tong.dat(tong.tong, f"{len(don_vi)} đơn vị · cập nhật {bay_gio:%H:%M}")
        self.the_co_mat.dat(tong.co_mat, f"Tỷ lệ {tong.ti_le:.1%}", tong.ti_le)
        self.the_vang.dat(tong.vang, ly_do or "Không có quân nhân vắng")

        che_do_ngay = kho.danh_sach_che_do("ngay")
        ket_qua = kho.ket_qua_ngay(hom_nay)
        tong_hop = {}
        tat_ca = []
        for cd in che_do_ngay:
            if not cd.get("dai_doi_thuc_hien", 1):
                tong_hop[cd["id"]] = None
                continue
            tt = [ket_qua.get((cd["id"], dv["id"]), {}).get("trang_thai", "chua_cap_nhat") for dv in don_vi]
            tat_ca += tt
            ht, dg = ti_le_hoan_thanh(tt)
            tong_hop[cd["id"]] = (ht, dg, len(don_vi))
        ht, dg = ti_le_hoan_thanh(tat_ca)
        self.the_che_do.dat(100 * ht / dg if dg else 0, f"{ht}/{dg} lượt đã đánh giá hoàn thành", ht / dg if dg else 0)
        self.dong_tg.dat(che_do_ngay, tong_hop, bay_gio)
        self.chu_thich.setText(f"Ngày {hom_nay:%d.%m.%Y}  ·  cột phải: số đơn vị đã hoàn thành / tổng số đơn vị")

        # quân số theo đơn vị
        while len(self.dong_dv) < len(don_vi):
            d = DongDonVi()
            self.dong_dv.append(d)
            self.khung_dv.noi_dung.addWidget(d)
        for d, dv in zip(self.dong_dv, don_vi):
            qs = theo.get(dv["id"])
            chi_tiet = ", ".join(f"{dm.LY_DO_VANG[m].lower()} {n}" for m, n in qs.theo_ly_do.items()) if qs else ""
            d.dat(dv["ky_hieu"], dv["ten"], qs.co_mat if qs else 0, qs.tong if qs else 0,
                  f"vắng {qs.vang}: {chi_tiet}" if qs and qs.vang else "đủ quân số")

        # nhắc việc
        while self.vung_nhac.count():
            w = self.vung_nhac.takeAt(0).widget()
            if w:
                w.deleteLater()
        nhac = lap_nhac_viec(bay_gio, che_do_ngay, don_vi, ket_qua, vang, quan_nhan,
                             da_chot_quan_so=kho.lay_chot(hom_nay) is not None)
        for m in nhac[:5]:
            self.vung_nhac.addWidget(TheNhac(m))
        if not nhac:
            self.vung_nhac.addWidget(nhan("Không có việc cần nhắc. Đơn vị đang chấp hành tốt.", phong(co=14), Mau.REU))
        self.so_nhac.setText(f"{len(nhac)} MỤC")

        # chế độ tuần
        dau_tuan = hom_nay - timedelta(days=hom_nay.weekday())
        kq_tuan = kho.ket_qua(dau_tuan, dau_tuan + timedelta(days=6))
        for the, cd in zip(self.the_tuan, kho.danh_sach_che_do("tuan")):
            ngay = dau_tuan + timedelta(days=cd["thu"] or 0)
            tt = [(dv["ky_hieu"], kq_tuan.get((ngay.isoformat(), cd["id"], dv["id"]), {}).get("trang_thai", "chua_cap_nhat"))
                  for dv in don_vi]
            the.dat(cd, ngay, tt)
