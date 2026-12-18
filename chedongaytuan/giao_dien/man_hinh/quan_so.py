"""03 – Quân số trong ngày: bảng tổng hợp theo đơn vị, danh sách vắng mặt, ghi vắng mặt."""

from __future__ import annotations

from datetime import date, timedelta

from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QCheckBox, QComboBox, QGridLayout, QHBoxLayout, QLineEdit, QVBoxLayout)

from chedongaytuan.giao_dien.chu_de import PHONG_TIEU_DE, Mau, phong, phong_nhan
from chedongaytuan.giao_dien.man_hinh.co_so import ManHinh, chieu_cao_vua, ngay_tu_o, o_bang, o_ngay, tao_bang
from chedongaytuan.giao_dien.thanh_phan import KhungVat, NutLenh, nhan, truong
from chedongaytuan.nghiep_vu import danh_muc as dm
from chedongaytuan.nghiep_vu.thong_ke import tinh_quan_so


class ManHinhQuanSo(ManHinh):
    MA = "03 // ĐIỂM QUÂN SỐ"
    TIEU_DE = "Quân số trong ngày"
    MO_TA = "Tổng hợp có mặt, vắng mặt của ban chỉ huy và các trung đội; ghi nhận quân nhân vắng"

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        nut_lui = NutLenh("◂", "phu", nho=True)
        nut_toi = NutLenh("▸", "phu", nho=True)
        self.o_ngay = o_ngay()
        nut_lui.clicked.connect(lambda: self.o_ngay.setDate(self.o_ngay.date().addDays(-1)))
        nut_toi.clicked.connect(lambda: self.o_ngay.setDate(self.o_ngay.date().addDays(1)))
        self.o_ngay.dateChanged.connect(lambda _: self.lam_moi())
        for w in (nut_lui, self.o_ngay, nut_toi):
            self.tieu_de.hanh_dong.addWidget(w)

        self.khung_tong = KhungVat("Báo cáo quân số", "QS-BC", nhan_manh=True)
        self.ly_do = list(dm.LY_DO_VANG)
        self.bang = tao_bang(["Đơn vị", "Tổng", "Có mặt", "Vắng", *[dm.LY_DO_VANG[m] for m in self.ly_do], "Tỷ lệ"],
                             [0, 80, 90, 80, *[96] * len(self.ly_do), 90], 44)
        self.khung_tong.noi_dung.addWidget(self.bang)
        self.bo.addWidget(self.khung_tong)

        hang = QHBoxLayout()
        hang.setSpacing(16)
        self.khung_vang = KhungVat("Danh sách vắng mặt", "QS-VM")
        self.dem_vang = nhan("", phong_nhan(10.5), Mau.CHU_PHU)
        self.khung_vang.thanh_tieu_de.addWidget(self.dem_vang)
        self.bang_vang = tao_bang(["Họ và tên", "Đơn vị", "Lý do", "Từ ngày", "Đến ngày", "Ghi chú"],
                                  [0, 80, 130, 100, 110, 160], 38)
        self.khung_vang.noi_dung.addWidget(self.bang_vang)
        nut = QHBoxLayout()
        nut.addStretch(1)
        nut_ve = NutLenh("Đánh dấu đã về", "phu", "↩", nho=True)
        nut_ve.clicked.connect(self.da_ve)
        nut_xoa = NutLenh("Xoá", "nguy", nho=True)
        nut_xoa.clicked.connect(self.xoa)
        nut.addWidget(nut_ve)
        nut.addWidget(nut_xoa)
        self.khung_vang.noi_dung.addLayout(nut)
        hang.addWidget(self.khung_vang, 1)

        self.khung_ghi = KhungVat("Ghi vắng mặt", "QS-GV")
        self.khung_ghi.setFixedWidth(380)
        f = self.khung_ghi.noi_dung
        self.o_qn = QComboBox()
        self.o_qn.setEditable(True)
        self.o_qn.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.o_ly_do = QComboBox()
        for ma, ten in dm.LY_DO_VANG.items():
            self.o_ly_do.addItem(ten, ma)
        self.o_tu = o_ngay()
        self.o_den = o_ngay()
        self.o_chua_ro = QCheckBox("Chưa rõ ngày về")
        self.o_chua_ro.toggled.connect(lambda b: self.o_den.setEnabled(not b))
        self.o_ghi_chu = QLineEdit()
        f.addWidget(truong("Quân nhân", self.o_qn))
        f.addWidget(truong("Lý do", self.o_ly_do))
        luoi = QGridLayout()
        luoi.setHorizontalSpacing(12)
        luoi.addWidget(truong("Từ ngày", self.o_tu), 0, 0)
        luoi.addWidget(truong("Đến ngày", self.o_den), 0, 1)
        f.addLayout(luoi)
        f.addWidget(self.o_chua_ro)
        f.addWidget(truong("Ghi chú", self.o_ghi_chu))
        f.addStretch(1)
        nut_ghi = NutLenh("Ghi vắng mặt", "chinh", "+")
        nut_ghi.clicked.connect(self.ghi)
        f.addWidget(nut_ghi, 0, Qt.AlignmentFlag.AlignRight)
        hang.addWidget(self.khung_ghi, 0, Qt.AlignmentFlag.AlignTop)
        self.bo.addLayout(hang)
        self.bo.addStretch(1)

    def lam_moi(self):
        ngay = ngay_tu_o(self.o_ngay)
        quan_nhan = self.kho.danh_sach_quan_nhan()
        tong, theo = tinh_quan_so(quan_nhan, self.kho.danh_sach_vang(), ngay)
        don_vi = self.kho.don_vi_con()
        self.bang.setRowCount(len(don_vi) + 1)
        so = phong(PHONG_TIEU_DE, 15, QFont.Weight.DemiBold)
        so_dam = phong(PHONG_TIEU_DE, 16, QFont.Weight.Bold)

        def dien(r, ten, qs, dam=False):
            f = so_dam if dam else so
            self.bang.setItem(r, 0, o_bang(ten, Mau.VANG if dam else Mau.CHU,
                                           phong(PHONG_TIEU_DE, 14, QFont.Weight.Bold if dam else QFont.Weight.DemiBold)))
            self.bang.setItem(r, 1, o_bang(qs.tong if qs else 0, Mau.CHU, f))
            self.bang.setItem(r, 2, o_bang(qs.co_mat if qs else 0, Mau.REU, f))
            self.bang.setItem(r, 3, o_bang(qs.vang if qs else 0, Mau.CAM if qs and qs.vang else Mau.CHU_MO, f))
            for i, m in enumerate(self.ly_do):
                n = qs.theo_ly_do[m] if qs else 0
                self.bang.setItem(r, 4 + i, o_bang(n or "·", Mau.CHU if n else Mau.CHU_MO, f))
            ti_le = qs.ti_le if qs else 0
            self.bang.setItem(r, 4 + len(self.ly_do), o_bang(
                f"{ti_le:.1%}", Mau.REU if ti_le >= 0.9 else (Mau.CAM if ti_le >= 0.8 else Mau.DO), f))

        for r, dv in enumerate(don_vi):
            dien(r, dv["ten"], theo.get(dv["id"]))
        dien(len(don_vi), hoa_ten(self.kho.dai_doi().get("ten", "")) + " – CỘNG", tong, True)
        chieu_cao_vua(self.bang)

        vang = self.kho.danh_sach_vang(ngay)
        self.bang_vang.setRowCount(len(vang))
        for r, v in enumerate(vang):
            self.bang_vang.setItem(r, 0, o_bang(f"{v['cap_bac']} {v['ho_ten']}", Mau.CHU,
                                                phong(co=14, dam=QFont.Weight.DemiBold), du_lieu=v["id"]))
            self.bang_vang.setItem(r, 1, o_bang(v["ky_hieu_don_vi"], Mau.VANG, phong(PHONG_TIEU_DE, 13, QFont.Weight.DemiBold)))
            self.bang_vang.setItem(r, 2, o_bang(dm.nhan(dm.LY_DO_VANG, v["ly_do"]), Mau.CHU_PHU))
            self.bang_vang.setItem(r, 3, o_bang(date.fromisoformat(v["tu_ngay"]).strftime("%d.%m.%Y"), Mau.CHU_PHU,
                                                phong(PHONG_TIEU_DE, 13)))
            den = v["den_ngay"]
            self.bang_vang.setItem(r, 4, o_bang(date.fromisoformat(den).strftime("%d.%m.%Y") if den else "CHƯA RÕ",
                                                Mau.CHU_PHU if den else Mau.DO, phong(PHONG_TIEU_DE, 13)))
            self.bang_vang.setItem(r, 5, o_bang(v["ghi_chu"] or "", Mau.CHU_MO))
        self.dem_vang.setText(f"{len(vang)} TRƯỜNG HỢP · {ngay:%d.%m.%Y}")
        self.bang_vang.setFixedHeight(self.bang_vang.horizontalHeader().height() + 38 * max(5, len(vang)) + 4)

        self.o_qn.clear()
        for q in quan_nhan:
            self.o_qn.addItem(f"{q['ho_ten']} · {q['ky_hieu_don_vi']}", q["id"])
        self.o_qn.setCurrentIndex(-1)
        self.o_tu.setDate(QDate(ngay))
        self.o_den.setDate(QDate(ngay + timedelta(days=1)))

    def _vang_chon(self) -> int | None:
        r = self.bang_vang.currentRow()
        return self.bang_vang.item(r, 0).data(Qt.ItemDataRole.UserRole + 1) if r >= 0 else None

    def da_ve(self):
        vid = self._vang_chon()
        if vid is None:
            self.bao("Chọn một quân nhân trong danh sách vắng", Mau.CAM)
            return
        self.kho.ket_thuc_vang(vid, ngay_tu_o(self.o_ngay) - timedelta(days=1))
        self.lam_moi()
        self.bao("Đã cập nhật: quân nhân có mặt từ ngày đang xem")

    def xoa(self):
        vid = self._vang_chon()
        if vid is None:
            self.bao("Chọn một dòng để xoá", Mau.CAM)
            return
        self.kho.xoa_vang(vid)
        self.lam_moi()
        self.bao("Đã xoá bản ghi vắng mặt", Mau.CAM)

    def ghi(self):
        qn_id = self.o_qn.currentData()
        if qn_id is None:
            self.bao("Chọn quân nhân vắng mặt", Mau.DO)
            return
        tu = ngay_tu_o(self.o_tu)
        den = None if self.o_chua_ro.isChecked() else ngay_tu_o(self.o_den)
        if den and den < tu:
            self.bao("Ngày về không được trước ngày đi", Mau.DO)
            return
        self.kho.them_vang(qn_id, self.o_ly_do.currentData(), tu, den, self.o_ghi_chu.text().strip())
        self.o_ghi_chu.clear()
        self.lam_moi()
        self.bao("Đã ghi vắng mặt")


def hoa_ten(s: str) -> str:
    return s.upper()
