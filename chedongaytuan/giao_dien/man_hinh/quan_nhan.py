"""02 – Hồ sơ quân nhân: danh sách theo đơn vị, tìm kiếm, sửa / thêm hồ sơ."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDateEdit, QGridLayout, QHBoxLayout, QLineEdit,
                               QPlainTextEdit, QVBoxLayout, QWidget)

from chedongaytuan.giao_dien.chu_de import PHONG_TIEU_DE, Mau, phong, phong_nhan
from chedongaytuan.giao_dien.man_hinh.co_so import ManHinh, chieu_cao_vua, o_bang, tao_bang
from chedongaytuan.giao_dien.thanh_phan import BoChon, KhungVat, NutLenh, hoa, nhan, truong
from chedongaytuan.nghiep_vu import danh_muc as dm


def _o_ngay_tuy_chon() -> QDateEdit:
    o = QDateEdit()
    o.setCalendarPopup(True)
    o.setDisplayFormat("dd.MM.yyyy")
    o.setSpecialValueText("—")
    o.setMinimumDate(QDate(1950, 1, 1))
    o.setDate(o.minimumDate())
    return o


class ManHinhQuanNhan(ManHinh):
    MA = "02 // HỒ SƠ"
    TIEU_DE = "Quân nhân"
    MO_TA = "Hồ sơ quân nhân toàn đại đội – đại đội nhập và quản lý thay cho các trung đội"

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        self.dang_sua: int | None = None
        nut_them = NutLenh("Thêm quân nhân", "chinh", "+")
        nut_them.clicked.connect(self.them_moi)
        self.tieu_de.hanh_dong.addWidget(nut_them)

        loc = QHBoxLayout()
        loc.setSpacing(14)
        self.bo_loc = BoChon(["Tất cả"])
        self.bo_loc.doi.connect(lambda _: self.nap_bang())
        self.o_tim = QLineEdit()
        self.o_tim.setPlaceholderText("Tìm theo họ tên, chức vụ…")
        self.o_tim.setFixedWidth(300)
        self.o_tim.textChanged.connect(lambda _: self.nap_bang())
        self.dem = nhan("", phong_nhan(11), Mau.CHU_PHU)
        loc.addWidget(self.bo_loc)
        loc.addWidget(self.o_tim)
        loc.addStretch(1)
        loc.addWidget(self.dem)
        self.bo.addLayout(loc)

        hang = QHBoxLayout()
        hang.setSpacing(16)
        self.khung_ds = KhungVat("Danh sách", "QN-DS")
        self.bang = tao_bang(["Họ và tên", "Cấp bậc", "Chức vụ", "Đơn vị", "Năm sinh", "Nhập ngũ", "Đảng viên"],
                             [230, 130, 0, 90, 90, 100, 96], 38)
        self.bang.itemSelectionChanged.connect(self.chon_hang)
        self.khung_ds.noi_dung.addWidget(self.bang)
        hang.addWidget(self.khung_ds, 1)

        self.khung_hs = KhungVat("Hồ sơ", "QN-HS", nhan_manh=True)
        self.khung_hs.setFixedWidth(400)
        self.nhan_ma = nhan("", phong_nhan(10.5), Mau.VANG)
        self.khung_hs.thanh_tieu_de.addWidget(self.nhan_ma)
        f = self.khung_hs.noi_dung
        self.o_ho_ten = QLineEdit()
        self.o_cap_bac = QComboBox()
        self.o_cap_bac.addItems(dm.CAP_BAC)
        self.o_chuc_vu = QLineEdit()
        self.o_doi_tuong = QComboBox()
        for ma, ten in dm.DOI_TUONG.items():
            self.o_doi_tuong.addItem(ten, ma)
        self.o_don_vi = QComboBox()
        self.o_ngay_sinh = _o_ngay_tuy_chon()
        self.o_nhap_ngu = _o_ngay_tuy_chon()
        self.o_que = QLineEdit()
        self.o_dang = QCheckBox("Đảng viên")
        self.o_trang_thai = QComboBox()
        for ma, ten in dm.TRANG_THAI_QUAN_NHAN.items():
            self.o_trang_thai.addItem(ten, ma)
        self.o_ghi_chu = QPlainTextEdit()
        self.o_ghi_chu.setFixedHeight(64)

        f.addWidget(truong("Họ và tên", self.o_ho_ten))
        luoi = QGridLayout()
        luoi.setHorizontalSpacing(12)
        luoi.setVerticalSpacing(12)
        luoi.addWidget(truong("Cấp bậc", self.o_cap_bac), 0, 0)
        luoi.addWidget(truong("Chức vụ", self.o_chuc_vu), 0, 1)
        luoi.addWidget(truong("Đơn vị", self.o_don_vi), 1, 0)
        luoi.addWidget(truong("Đối tượng", self.o_doi_tuong), 1, 1)
        luoi.addWidget(truong("Ngày sinh", self.o_ngay_sinh), 2, 0)
        luoi.addWidget(truong("Ngày nhập ngũ", self.o_nhap_ngu), 2, 1)
        luoi.addWidget(truong("Quê quán", self.o_que), 3, 0)
        luoi.addWidget(truong("Trạng thái", self.o_trang_thai), 3, 1)
        f.addLayout(luoi)
        f.addWidget(self.o_dang)
        f.addWidget(truong("Ghi chú", self.o_ghi_chu))
        f.addStretch(1)
        nut = QHBoxLayout()
        self.nut_huy = NutLenh("Nhập lại", "ma")
        self.nut_huy.clicked.connect(lambda: self.hien(self.kho.lay_quan_nhan(self.dang_sua) if self.dang_sua else None))
        self.nut_luu = NutLenh("Lưu hồ sơ", "chinh", "✓")
        self.nut_luu.clicked.connect(self.luu)
        nut.addStretch(1)
        nut.addWidget(self.nut_huy)
        nut.addWidget(self.nut_luu)
        f.addLayout(nut)
        hang.addWidget(self.khung_hs, 0, Qt.AlignmentFlag.AlignTop)
        self.bo.addLayout(hang, 1)
        self._don_vi: list[dict] = []

    def lam_moi(self):
        self._don_vi = self.kho.don_vi_con()
        self.bo_loc.dat_muc(["Tất cả"] + [d["ky_hieu"] for d in self._don_vi])
        self.o_don_vi.clear()
        for d in self._don_vi:
            self.o_don_vi.addItem(d["ten"], d["id"])
        self.nap_bang()
        if self.bang.rowCount():
            self.bang.selectRow(0)
        else:
            self.them_moi()

    def nap_bang(self):
        don_vi_id = self._don_vi[self.bo_loc.chon - 1]["id"] if self.bo_loc.chon > 0 and self._don_vi else None
        ds = self.kho.danh_sach_quan_nhan(don_vi_id, self.o_tim.text().strip())
        self.bang.setRowCount(len(ds))
        dam = phong(co=14, dam=QFont.Weight.DemiBold)
        so = phong(PHONG_TIEU_DE, 13)
        for r, q in enumerate(ds):
            self.bang.setItem(r, 0, o_bang(q["ho_ten"], Mau.CHU, dam, du_lieu=q["id"]))
            self.bang.setItem(r, 1, o_bang(q["cap_bac"], Mau.CHU_PHU))
            self.bang.setItem(r, 2, o_bang(q["chuc_vu"], Mau.CHU_PHU))
            self.bang.setItem(r, 3, o_bang(q["ky_hieu_don_vi"], Mau.VANG, phong(PHONG_TIEU_DE, 13, QFont.Weight.DemiBold)))
            self.bang.setItem(r, 4, o_bang(q["ngay_sinh"][:4] if q["ngay_sinh"] else "—",
                                           Mau.CHU_PHU if q["ngay_sinh"] else Mau.DO, so))
            self.bang.setItem(r, 5, o_bang(date.fromisoformat(q["ngay_nhap_ngu"]).strftime("%m.%Y") if q["ngay_nhap_ngu"] else "—",
                                           Mau.CHU_PHU if q["ngay_nhap_ngu"] else Mau.DO, so))
            self.bang.setItem(r, 6, o_bang("★" if q["dang_vien"] else "", Mau.DO))
        self.dem.setText(f"{len(ds)} QUÂN NHÂN")

    def chon_hang(self):
        hang = self.bang.currentRow()
        if hang < 0:
            return
        qn_id = self.bang.item(hang, 0).data(Qt.ItemDataRole.UserRole + 1)
        self.hien(self.kho.lay_quan_nhan(qn_id))

    def them_moi(self):
        self.bang.clearSelection()
        self.hien(None)
        self.o_ho_ten.setFocus()

    def hien(self, q: dict | None):
        self.dang_sua = q["id"] if q else None
        self.khung_hs.dat_tieu_de("Sửa hồ sơ" if q else "Thêm quân nhân")
        self.nhan_ma.setText(f"QN-{q['id']:04d}" if q else "MỚI")
        q = q or {}
        self.o_ho_ten.setText(q.get("ho_ten", ""))
        self.o_cap_bac.setCurrentText(q.get("cap_bac", "Binh nhì"))
        self.o_chuc_vu.setText(q.get("chuc_vu", "Chiến sĩ"))
        self.o_doi_tuong.setCurrentIndex(max(0, self.o_doi_tuong.findData(q.get("doi_tuong", "hsq_bs"))))
        i = self.o_don_vi.findData(q.get("don_vi_id"))
        self.o_don_vi.setCurrentIndex(i if i >= 0 else min(1, self.o_don_vi.count() - 1))
        for o, k in ((self.o_ngay_sinh, "ngay_sinh"), (self.o_nhap_ngu, "ngay_nhap_ngu")):
            o.setDate(QDate(date.fromisoformat(q[k])) if q.get(k) else o.minimumDate())
        self.o_que.setText(q.get("que_quan") or "")
        self.o_dang.setChecked(bool(q.get("dang_vien")))
        self.o_trang_thai.setCurrentIndex(max(0, self.o_trang_thai.findData(q.get("trang_thai", "dang_cong_tac"))))
        self.o_ghi_chu.setPlainText(q.get("ghi_chu") or "")

    def luu(self):
        ho_ten = self.o_ho_ten.text().strip()
        if not ho_ten:
            self.o_ho_ten.setProperty("loi", True)
            self.o_ho_ten.style().polish(self.o_ho_ten)
            self.bao("Chưa nhập họ và tên", Mau.DO)
            return
        self.o_ho_ten.setProperty("loi", False)
        self.o_ho_ten.style().polish(self.o_ho_ten)

        def ngay(o: QDateEdit):
            return None if o.date() == o.minimumDate() else o.date().toPython().isoformat()

        qn_id = self.kho.luu_quan_nhan({
            "id": self.dang_sua, "ho_ten": ho_ten, "cap_bac": self.o_cap_bac.currentText(),
            "chuc_vu": self.o_chuc_vu.text().strip(), "doi_tuong": self.o_doi_tuong.currentData(),
            "don_vi_id": self.o_don_vi.currentData(), "ngay_sinh": ngay(self.o_ngay_sinh),
            "ngay_nhap_ngu": ngay(self.o_nhap_ngu), "que_quan": self.o_que.text().strip() or None,
            "dang_vien": int(self.o_dang.isChecked()), "trang_thai": self.o_trang_thai.currentData(),
            "ghi_chu": self.o_ghi_chu.toPlainText().strip() or None,
        })
        self.nap_bang()
        self.dang_sua = qn_id
        self.bao(f"Đã lưu hồ sơ {ho_ten}")
