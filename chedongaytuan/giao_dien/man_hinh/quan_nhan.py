"""Quân nhân: danh sách theo đơn vị, tìm kiếm; bấm một dòng để mở hồ sơ."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import QCheckBox, QComboBox, QDateEdit, QGridLayout, QLineEdit

from chedongaytuan.giao_dien.chu_de import VUA, Mau, phong
from chedongaytuan.giao_dien.man_hinh.co_so import VAI_TRO_ID, ManHinh, o_bang, tao_bang
from chedongaytuan.giao_dien.man_hinh.hop_thoai import HopThoai
from chedongaytuan.giao_dien.thanh_phan import BoChon, Nut, The, nhan, truong
from chedongaytuan.nghiep_vu import danh_muc as dm


def _o_ngay_tuy_chon(iso: str | None) -> QDateEdit:
    """Ô ngày có thể để trống: ngày nhỏ nhất nghĩa là chưa nhập."""
    o = QDateEdit()
    o.setCalendarPopup(True)
    o.setDisplayFormat("dd/MM/yyyy")
    o.setSpecialValueText("Chưa nhập")
    o.setMinimumDate(QDate(1950, 1, 1))
    o.setDate(QDate(date.fromisoformat(iso)) if iso else o.minimumDate())
    return o


def _iso(o: QDateEdit) -> str | None:
    return None if o.date() == o.minimumDate() else o.date().toPython().isoformat()


def _o_chon(bang: dict[str, str], ma: str) -> QComboBox:
    o = QComboBox()
    for k, ten in bang.items():
        o.addItem(ten, k)
    o.setCurrentIndex(max(0, o.findData(ma)))
    return o


class HopHoSo(HopThoai):
    def __init__(self, cha, kho, q: dict | None = None):
        super().__init__(cha, "Hồ sơ quân nhân" if q else "Thêm quân nhân", 680, "Bỏ qua")
        self.kho = kho
        self.q = q = q or {}
        self.o_ho_ten = QLineEdit(q.get("ho_ten", ""))
        self.o_cap_bac = QComboBox()
        self.o_cap_bac.addItems(dm.CAP_BAC)
        self.o_cap_bac.setCurrentText(q.get("cap_bac", "Binh nhì"))
        self.o_chuc_vu = QComboBox()
        self.o_chuc_vu.setEditable(True)
        for ma, ten in dm.CHUC_VU.items():
            self.o_chuc_vu.addItem(f"{ma} – {ten}", ma)
        cv = q.get("chuc_vu", "cs")
        i = self.o_chuc_vu.findData(cv)
        if i >= 0:
            self.o_chuc_vu.setCurrentIndex(i)
        else:
            self.o_chuc_vu.setEditText(cv)
        don_vi = kho.don_vi_con()
        self.o_don_vi = _o_chon({d["id"]: d["ten"] for d in don_vi}, q.get("don_vi_id"))
        self.o_tieu_doi = QComboBox()
        self.o_tieu_doi.setEditable(True)
        self.o_tieu_doi.addItems(dm.TIEU_DOI)
        self.o_tieu_doi.setCurrentText(q.get("tieu_doi") or "")
        self.o_doi_tuong = _o_chon(dm.DOI_TUONG, q.get("doi_tuong", "hsq_bs"))
        self.o_trang_thai = _o_chon(dm.TRANG_THAI_QUAN_NHAN, q.get("trang_thai", "dang_cong_tac"))
        self.o_ngay_sinh = _o_ngay_tuy_chon(q.get("ngay_sinh"))
        self.o_nhap_ngu = _o_ngay_tuy_chon(q.get("ngay_nhap_ngu"))
        self.o_que = QLineEdit(q.get("que_quan") or "")
        self.o_dang = QCheckBox("Đảng viên")
        self.o_dang.setChecked(bool(q.get("dang_vien")))
        self.o_ghi_chu = QLineEdit(q.get("ghi_chu") or "")

        luoi = QGridLayout()
        luoi.setHorizontalSpacing(16)
        luoi.setVerticalSpacing(12)
        luoi.addWidget(truong("Họ và tên", self.o_ho_ten), 0, 0, 1, 2)
        for n, (ten, o) in enumerate([
                ("Cấp bậc", self.o_cap_bac), ("Chức vụ", self.o_chuc_vu), ("Đơn vị", self.o_don_vi),
                ("Tiểu đội (nếu có)", self.o_tieu_doi), ("Đối tượng", self.o_doi_tuong),
                ("Trạng thái", self.o_trang_thai), ("Ngày sinh", self.o_ngay_sinh), ("Ngày nhập ngũ", self.o_nhap_ngu),
                ("Quê quán", self.o_que), ("Ghi chú", self.o_ghi_chu)]):
            luoi.addWidget(truong(ten, o), 1 + n // 2, n % 2)
        luoi.setColumnStretch(0, 1)
        luoi.setColumnStretch(1, 1)
        self.noi_dung.addLayout(luoi)
        self.noi_dung.addWidget(self.o_dang)
        self.loi = nhan("", phong(15), Mau.DO)
        self.noi_dung.addWidget(self.loi)
        nut = Nut("Lưu", "chinh")
        nut.setDefault(True)
        nut.clicked.connect(self.luu)
        self.hang_nut.addWidget(nut)

    def _chuc_vu(self) -> str:
        """Chức vụ lưu bằng chữ viết tắt; nếu gõ tự do thì lưu đúng chữ đã gõ."""
        chu = self.o_chuc_vu.currentText().strip()
        i = self.o_chuc_vu.findText(chu)
        return self.o_chuc_vu.itemData(i) if i >= 0 and self.o_chuc_vu.itemData(i) else chu.split(" – ")[0].strip()

    def luu(self):
        ho_ten = self.o_ho_ten.text().strip()
        if not ho_ten:
            self.loi.setText("Chưa nhập họ và tên")
            self.o_ho_ten.setFocus()
            return
        self.kho.luu_quan_nhan({
            "id": self.q.get("id"), "ho_ten": ho_ten, "cap_bac": self.o_cap_bac.currentText(),
            "chuc_vu": self._chuc_vu(), "doi_tuong": self.o_doi_tuong.currentData(),
            "don_vi_id": self.o_don_vi.currentData(), "tieu_doi": self.o_tieu_doi.currentText().strip() or None,
            "ngay_sinh": _iso(self.o_ngay_sinh), "ngay_nhap_ngu": _iso(self.o_nhap_ngu),
            "que_quan": self.o_que.text().strip() or None, "dang_vien": int(self.o_dang.isChecked()),
            "trang_thai": self.o_trang_thai.currentData(), "ghi_chu": self.o_ghi_chu.text().strip() or None,
        })
        self.accept()


class ManHinhQuanNhan(ManHinh):
    TIEU_DE = "Quân nhân"

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        self.o_tim = QLineEdit()
        self.o_tim.setPlaceholderText("Tìm theo họ tên, chức vụ")
        self.o_tim.setFixedWidth(280)
        self.o_tim.textChanged.connect(lambda _: self.nap_bang())
        nut_them = Nut("Thêm quân nhân", "chinh", "them")
        nut_them.clicked.connect(lambda: self.mo_ho_so(None))
        self.dau_trang.addWidget(self.o_tim)
        self.dau_trang.addWidget(nut_them)
        self.bo_loc = BoChon(["Tất cả"])
        self.bo_loc.doi.connect(lambda _: self.nap_bang())
        self.bo.addWidget(self.bo_loc)
        the = The()
        self.dem = nhan("", phong(15), Mau.CHU_PHU)
        the.noi_dung.addWidget(self.dem)
        self.bang = tao_bang(["Họ và tên", "Cấp bậc", "Chức vụ", "Đơn vị", "Đối tượng", "Năm sinh", "Nhập ngũ"],
                             [0, 130, 115, 130, 120, 115, 120], 42, sap_xep=True)
        self.bang.sortByColumn(3, Qt.SortOrder.AscendingOrder)
        self.bang.cellClicked.connect(lambda r, _c: self.mo_ho_so(self.bang.item(r, 0).data(VAI_TRO_ID)))
        self.bang.setCursor(Qt.CursorShape.PointingHandCursor)
        self.bang.setMinimumHeight(360)
        the.noi_dung.addWidget(self.bang)
        self.bo.addWidget(the, 1)
        self._don_vi: list[dict] = []

    def lam_moi(self):
        self._don_vi = self.kho.don_vi_con()
        self.bo_loc.dat_muc(["Tất cả"] + [d["ky_hieu"] for d in self._don_vi])
        self.nap_bang()

    def nap_bang(self):
        don_vi_id = self._don_vi[self.bo_loc.chon - 1]["id"] if self.bo_loc.chon > 0 else None
        ds = self.kho.danh_sach_quan_nhan(don_vi_id, self.o_tim.text().strip())
        self.dem.setText(f"{len(ds)} quân nhân. Bấm vào một dòng để xem hoặc sửa hồ sơ.")
        self.bang.setSortingEnabled(False)
        self.bang.setRowCount(len(ds))
        thu_tu_cb = {x: i for i, x in enumerate(dm.CAP_BAC)}
        thu_tu_cv = {x: i for i, x in enumerate(dm.CHUC_VU)}
        thu_tu_dt = {x: i for i, x in enumerate(dm.DOI_TUONG)}
        for r, q in enumerate(ds):
            # khoá phụ: đơn vị → chức vụ → id, để các dòng bằng nhau vẫn theo thứ tự biên chế
            phu = f"{q['thu_tu_don_vi']:03d}|{q['tieu_doi'] or '':4}|{thu_tu_cv.get(q['chuc_vu'], 99):02d}|{q['id']:06d}"
            ten = q["ho_ten"].split()
            sinh, nhap = q["ngay_sinh"], q["ngay_nhap_ngu"]
            cot = [
                (q["ho_ten"], f"{ten[-1] if ten else ''}|{q['ho_ten']}|{phu}"),
                (q["cap_bac"], f"{99 - thu_tu_cb.get(q['cap_bac'], 0):02d}|{phu}"),
                (q["chuc_vu"], f"{thu_tu_cv.get(q['chuc_vu'], 99):02d}|{phu}"),
                (dm.ky_hieu_day_du(q["ky_hieu_don_vi"], q["tieu_doi"]), phu),
                (dm.DOI_TUONG_VIET_TAT.get(q["doi_tuong"], ""), f"{thu_tu_dt.get(q['doi_tuong'], 9)}|{phu}"),
                (sinh[:4] if sinh else "–", f"{sinh or '0000'}|{phu}"),
                (f"{nhap[5:7]}/{nhap[:4]}" if nhap else "–", f"{nhap or '0000'}|{phu}"),
            ]
            for c, (chu, khoa) in enumerate(cot):
                self.bang.setItem(r, c, o_bang(chu, Mau.CHU if c in (0, 3) else Mau.CHU_PHU,
                                               phong(15, VUA) if c == 0 else None, du_lieu=q["id"], khoa_sap_xep=khoa))
            self.bang.item(r, 2).setToolTip(dm.CHUC_VU.get(q["chuc_vu"], q["chuc_vu"]))
            self.bang.item(r, 3).setToolTip(
                (f"Tiểu đội {q['tieu_doi'][1:]}, " if q["tieu_doi"] else "") + q["ten_don_vi"])
        self.bang.setSortingEnabled(True)

    def mo_ho_so(self, qn_id: int | None):
        hop = HopHoSo(self.window(), self.kho, self.kho.lay_quan_nhan(qn_id) if qn_id else None)
        if hop.exec():
            self.nap_bang()
            self.bao(f"Đã lưu hồ sơ {hop.o_ho_ten.text().strip()}")
        self.bang.clearSelection()
