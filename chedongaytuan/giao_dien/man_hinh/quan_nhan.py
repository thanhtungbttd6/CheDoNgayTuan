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
    MA = "QUẢN LÝ HỒ SƠ"
    TIEU_DE = "Quân nhân"
    MO_TA = "Xem, tìm kiếm và cập nhật hồ sơ quân nhân của toàn đại đội · bấm tiêu đề cột để sắp xếp"

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        self.dang_sua: int | None = None
        nut_them = NutLenh("Thêm quân nhân", "chinh", "+")
        nut_them.clicked.connect(self.them_moi)
        self.tieu_de.hanh_dong.addWidget(nut_them)

        loc = QHBoxLayout()
        loc.setSpacing(14)
        self.bo_loc = BoChon(["Tất cả"], in_hoa=False)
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
        self.khung_ds = KhungVat("Danh sách")
        self.bang = tao_bang(["Họ và tên", "Cấp bậc", "Chức vụ", "Đơn vị", "Đối tượng", "Năm sinh", "Nhập ngũ"],
                             [0, 118, 92, 110, 106, 102, 106], 38, sap_xep=True)
        self.bang.horizontalHeader().setMinimumSectionSize(72)
        self.bang.setMinimumWidth(560)
        self.bang.sortByColumn(3, Qt.SortOrder.AscendingOrder)
        self.bang.itemSelectionChanged.connect(self.chon_hang)
        self.khung_ds.noi_dung.addWidget(self.bang)
        hang.addWidget(self.khung_ds, 1)

        self.khung_hs = KhungVat("Hồ sơ", nhan_manh=True)
        self.khung_hs.setFixedWidth(380)
        self.nhan_ma = nhan("", phong(co=13), Mau.VANG)
        self.khung_hs.thanh_tieu_de.addWidget(self.nhan_ma)
        f = self.khung_hs.noi_dung
        self.o_ho_ten = QLineEdit()
        self.o_cap_bac = QComboBox()
        self.o_cap_bac.addItems(dm.CAP_BAC)
        self.o_chuc_vu = QComboBox()
        self.o_chuc_vu.setEditable(True)
        for ma, ten in dm.CHUC_VU.items():
            self.o_chuc_vu.addItem(f"{ma}  –  {ten}", ma)
        self.o_tieu_doi = QComboBox()
        self.o_tieu_doi.setEditable(True)
        self.o_tieu_doi.addItems(dm.TIEU_DOI)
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
        luoi.addWidget(truong("Tiểu đội (nếu có)", self.o_tieu_doi), 1, 1)
        luoi.addWidget(truong("Đối tượng", self.o_doi_tuong), 2, 0)
        luoi.addWidget(truong("Trạng thái", self.o_trang_thai), 2, 1)
        luoi.addWidget(truong("Ngày sinh", self.o_ngay_sinh), 3, 0)
        luoi.addWidget(truong("Ngày nhập ngũ", self.o_nhap_ngu), 3, 1)
        luoi.addWidget(truong("Quê quán", self.o_que), 4, 0, 1, 2)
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
        if not self.bang.rowCount():
            self.them_moi()
        elif not self.bang.selectedItems():
            self.bang.selectRow(0)

    def nap_bang(self):
        don_vi_id = self._don_vi[self.bo_loc.chon - 1]["id"] if self.bo_loc.chon > 0 and self._don_vi else None
        ds = self.kho.danh_sach_quan_nhan(don_vi_id, self.o_tim.text().strip())
        cot_sap, chieu = self.bang.horizontalHeader().sortIndicatorSection(), self.bang.horizontalHeader().sortIndicatorOrder()
        self.bang.blockSignals(True)
        self.bang.setSortingEnabled(False)
        self.bang.setRowCount(len(ds))
        dam = phong(co=14, dam=QFont.Weight.DemiBold)
        so = phong(PHONG_TIEU_DE, 13)
        thu_tu_cb = {cb: i for i, cb in enumerate(dm.CAP_BAC)}
        thu_tu_cv = {cv: i for i, cv in enumerate(dm.CHUC_VU)}
        thu_tu_dt = {dt: i for i, dt in enumerate(dm.DOI_TUONG)}
        for r, q in enumerate(ds):
            # khoá phụ: đơn vị → chức vụ → id, để các dòng bằng nhau vẫn theo thứ tự biên chế
            phu = f"{q['thu_tu_don_vi']:03d}|{q['tieu_doi'] or '':4}|{thu_tu_cv.get(q['chuc_vu'], 99):02d}|{q['id']:06d}"
            ten = q["ho_ten"].split()
            self.bang.setItem(r, 0, o_bang(q["ho_ten"], Mau.CHU, dam, du_lieu=q["id"],
                                           khoa_sap_xep=f"{ten[-1] if ten else ''}|{q['ho_ten']}|{phu}"))
            self.bang.setItem(r, 1, o_bang(q["cap_bac"], Mau.CHU_PHU,
                                           khoa_sap_xep=f"{99 - thu_tu_cb.get(q['cap_bac'], 0):02d}|{phu}"))
            o_cv = o_bang(q["chuc_vu"], Mau.CHU, phong(PHONG_TIEU_DE, 13.5, QFont.Weight.DemiBold),
                          khoa_sap_xep=f"{thu_tu_cv.get(q['chuc_vu'], 99):02d}|{phu}")
            o_cv.setToolTip(dm.CHUC_VU.get(q["chuc_vu"], q["chuc_vu"]))
            self.bang.setItem(r, 2, o_cv)
            don_vi = dm.ky_hieu_day_du(q["ky_hieu_don_vi"], q["tieu_doi"])
            o_dv = o_bang(don_vi, Mau.VANG, phong(PHONG_TIEU_DE, 13, QFont.Weight.DemiBold), khoa_sap_xep=phu)
            o_dv.setToolTip((f"Tiểu đội {q['tieu_doi'][1:]}, " if q["tieu_doi"] else "") + q["ten_don_vi"])
            self.bang.setItem(r, 3, o_dv)
            self.bang.setItem(r, 4, o_bang(dm.DOI_TUONG_VIET_TAT.get(q["doi_tuong"], ""), Mau.CHU_PHU, so,
                                           khoa_sap_xep=f"{thu_tu_dt.get(q['doi_tuong'], 9)}|{phu}"))
            self.bang.setItem(r, 5, o_bang(q["ngay_sinh"][:4] if q["ngay_sinh"] else "—",
                                           Mau.CHU_PHU if q["ngay_sinh"] else Mau.DO, so,
                                           khoa_sap_xep=f"{q['ngay_sinh'] or '0000'}|{phu}"))
            self.bang.setItem(r, 6, o_bang(date.fromisoformat(q["ngay_nhap_ngu"]).strftime("%m/%Y") if q["ngay_nhap_ngu"] else "—",
                                           Mau.CHU_PHU if q["ngay_nhap_ngu"] else Mau.DO, so,
                                           khoa_sap_xep=f"{q['ngay_nhap_ngu'] or '0000'}|{phu}"))
        self.bang.setSortingEnabled(True)
        self.bang.sortByColumn(cot_sap, chieu)
        self.bang.blockSignals(False)
        self.dem.setText(f"{len(ds)} QUÂN NHÂN")
        self._dong_bo_lua_chon()

    def _dong_bo_lua_chon(self):
        """Sau khi nạp lại / lọc danh sách: giữ dòng của hồ sơ đang mở; nếu hồ sơ đó không còn trong danh sách
        thì mở dòng đầu. Luôn nạp lại ô nhập để không hiện nhầm thông tin của người khác."""
        if self.dang_sua is None and not self.bang.selectedItems() and self.o_ho_ten.text():
            return  # đang nhập hồ sơ mới: không chọn đè
        hang = next((r for r in range(self.bang.rowCount())
                     if self.bang.item(r, 0).data(Qt.ItemDataRole.UserRole + 1) == self.dang_sua), -1)
        if hang < 0 and self.dang_sua is None:
            return
        if hang < 0:
            hang = 0 if self.bang.rowCount() else -1
        self.bang.blockSignals(True)
        if hang >= 0:
            self.bang.selectRow(hang)
            self.bang.scrollToItem(self.bang.item(hang, 0))
        else:
            self.bang.clearSelection()
        self.bang.blockSignals(False)
        if hang >= 0:
            self.chon_hang()
        else:
            self.hien(None)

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
        self.nhan_ma.setText("" if q else "Hồ sơ mới")
        q = q or {}
        self.o_ho_ten.setText(q.get("ho_ten", ""))
        self.o_cap_bac.setCurrentText(q.get("cap_bac", "Binh nhì"))
        cv = q.get("chuc_vu", "cs")
        i_cv = self.o_chuc_vu.findData(cv)
        if i_cv >= 0:
            self.o_chuc_vu.setCurrentIndex(i_cv)
        else:
            self.o_chuc_vu.setEditText(cv)
        self.o_tieu_doi.setCurrentText(q.get("tieu_doi") or "")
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
            "chuc_vu": self._chuc_vu(), "doi_tuong": self.o_doi_tuong.currentData(),
            "don_vi_id": self.o_don_vi.currentData(), "tieu_doi": self.o_tieu_doi.currentText().strip() or None, "ngay_sinh": ngay(self.o_ngay_sinh),
            "ngay_nhap_ngu": ngay(self.o_nhap_ngu), "que_quan": self.o_que.text().strip() or None,
            "dang_vien": int(self.o_dang.isChecked()), "trang_thai": self.o_trang_thai.currentData(),
            "ghi_chu": self.o_ghi_chu.toPlainText().strip() or None,
        })
        self.dang_sua = qn_id
        self.nap_bang()
        self.bao(f"Đã lưu hồ sơ {ho_ten}")

    def _chuc_vu(self) -> str:
        """Chức vụ lưu bằng chữ viết tắt; nếu người dùng gõ tự do thì lưu đúng chữ đã gõ."""
        van_ban = self.o_chuc_vu.currentText().strip()
        i = self.o_chuc_vu.findText(van_ban)
        if i >= 0 and self.o_chuc_vu.itemData(i):
            return self.o_chuc_vu.itemData(i)
        return van_ban.split("  –  ")[0].strip()
