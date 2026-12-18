"""07 – Danh mục: thông tin đơn vị, các trung đội, thời gian biểu chế độ, sao lưu dữ liệu, tài khoản."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QCheckBox, QComboBox, QGridLayout, QHBoxLayout, QLineEdit, QPlainTextEdit, QVBoxLayout, QWidget

from chedongaytuan.cau_hinh import thu_muc_du_lieu
from chedongaytuan.giao_dien.chu_de import PHONG_TIEU_DE, Mau, phong, phong_nhan
from chedongaytuan.giao_dien.man_hinh.co_so import ManHinh, chieu_cao_vua, o_bang, tao_bang
from chedongaytuan.giao_dien.thanh_phan import BoChon, KhungVat, NutLenh, hoa, nhan, truong
from chedongaytuan.nghiep_vu import danh_muc as dm
from chedongaytuan.nghiep_vu.che_do_mac_dinh import MUA
from chedongaytuan.nghiep_vu.thong_ke import doc_khung_gio

class ManHinhDanhMuc(ManHinh):
    MA = "CÀI ĐẶT"
    TIEU_DE = "Danh mục"
    MO_TA = "Tên đơn vị, các đơn vị trực thuộc, thời gian biểu mùa nóng / mùa lạnh, sao lưu dữ liệu và mật khẩu"

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        hang = QHBoxLayout()
        hang.setSpacing(16)

        # ---- đơn vị
        self.khung_dv = KhungVat("Đơn vị")
        f = self.khung_dv.noi_dung
        self.o_ten_dd = QLineEdit()
        self.o_ky_hieu_dd = QLineEdit()
        self.o_cap_tren = QLineEdit()
        luoi = QGridLayout()
        luoi.setHorizontalSpacing(12)
        luoi.setVerticalSpacing(12)
        luoi.addWidget(truong("Tên đại đội", self.o_ten_dd), 0, 0)
        luoi.addWidget(truong("Ký hiệu", self.o_ky_hieu_dd), 0, 1)
        luoi.addWidget(truong("Cấp trên trực tiếp", self.o_cap_tren), 1, 0, 1, 2)
        luoi.setColumnStretch(0, 3)
        luoi.setColumnStretch(1, 1)
        f.addLayout(luoi)
        f.addWidget(nhan("CÁC ĐƠN VỊ TRỰC THUỘC  ·  BẤM ĐÚP ĐỂ SỬA", phong_nhan(10.5), Mau.CHU_PHU))
        self.bang_dv = tao_bang(["Ký hiệu", "Tên đơn vị", "Loại"], [120, 0, 110], 38)
        self.bang_dv.setEditTriggers(self.bang_dv.EditTrigger.DoubleClicked | self.bang_dv.EditTrigger.EditKeyPressed)
        f.addWidget(self.bang_dv)
        nut = QHBoxLayout()
        nut_td = NutLenh("Thêm trung đội", "phu", "+", nho=True)
        nut_td.clicked.connect(lambda: self.them_don_vi("trung_doi"))
        nut_a = NutLenh("Thêm tiểu đội", "phu", "+", nho=True)
        nut_a.clicked.connect(lambda: self.them_don_vi("tieu_doi"))
        nut_luu = NutLenh("Lưu đơn vị", "chinh", "✓", nho=True)
        nut_luu.clicked.connect(self.luu_don_vi)
        nut.addWidget(nut_td)
        nut.addWidget(nut_a)
        nut.addStretch(1)
        nut.addWidget(nut_luu)
        f.addLayout(nut)
        hang.addWidget(self.khung_dv, 1)

        # ---- dữ liệu & tài khoản
        cot = QVBoxLayout()
        cot.setSpacing(16)
        self.khung_dl = KhungVat("Dữ liệu")
        self.nhan_dl = nhan("", phong(co=13), Mau.CHU_PHU, True)
        self.khung_dl.noi_dung.addWidget(self.nhan_dl)
        nut_sl = NutLenh("Sao lưu ngay", "phu", "⤓", nho=True)
        nut_sl.clicked.connect(self.sao_luu)
        self.khung_dl.noi_dung.addWidget(nut_sl, 0, Qt.AlignmentFlag.AlignLeft)
        cot.addWidget(self.khung_dl)
        self.khung_tk = KhungVat("Tài khoản")
        self.o_mk_cu = QLineEdit()
        self.o_mk_moi = QLineEdit()
        for o in (self.o_mk_cu, self.o_mk_moi):
            o.setEchoMode(QLineEdit.EchoMode.Password)
        self.nhan_tk = nhan("", phong(co=14, dam=QFont.Weight.DemiBold), Mau.CHU)
        self.khung_tk.noi_dung.addWidget(self.nhan_tk)
        hang_mk = QHBoxLayout()
        hang_mk.addWidget(truong("Mật khẩu hiện tại", self.o_mk_cu))
        hang_mk.addWidget(truong("Mật khẩu mới", self.o_mk_moi))
        self.khung_tk.noi_dung.addLayout(hang_mk)
        nut_mk = NutLenh("Đổi mật khẩu", "phu", nho=True)
        nut_mk.clicked.connect(self.doi_mat_khau)
        self.khung_tk.noi_dung.addWidget(nut_mk, 0, Qt.AlignmentFlag.AlignRight)
        cot.addWidget(self.khung_tk)
        cot.addStretch(1)
        hang.addLayout(cot, 1)
        self.bo.addLayout(hang)

        # ---- thời gian biểu
        self.khung_tg = KhungVat("Thời gian biểu chế độ", nhan_manh=True)
        self.khung_tg.thanh_tieu_de.addWidget(nhan("ĐANG ÁP DỤNG", phong_nhan(10), Mau.CHU_MO))
        self.chon_mua = BoChon(list(MUA.values()))
        self.chon_mua.setToolTip("Chọn mùa để cả phần mềm dùng thời gian biểu của mùa đó")
        self.chon_mua.doi.connect(self.doi_mua)
        self.khung_tg.thanh_tieu_de.addWidget(self.chon_mua)
        self.khung_tg.thanh_tieu_de.addSpacing(18)
        self.loc_loai = BoChon(["Chế độ ngày", "Chế độ tuần"])
        self.loc_loai.doi.connect(lambda _: self.nap_che_do())
        self.khung_tg.thanh_tieu_de.addWidget(self.loc_loai)
        than = QHBoxLayout()
        than.setSpacing(16)
        self.bang_cd = tao_bang(["#", "Chế độ", "Thứ", "Mùa nóng", "Mùa lạnh"], [48, 250, 96, 0, 0], 40)
        self.bang_cd.itemSelectionChanged.connect(self.chon_che_do)
        than.addWidget(self.bang_cd, 1)
        sua = QVBoxLayout()
        sua.setSpacing(12)
        self.o_ten_cd = QLineEdit()
        self.o_thu = QComboBox()
        self.o_thu.addItems(dm.THU)
        self.o_khung: dict[str, QPlainTextEdit] = {}
        for mua in MUA:
            o = QPlainTextEdit()
            o.setFixedHeight(96)
            o.setPlaceholderText("05:40–06:00 Ăn sáng\n11:00–11:30 Ăn trưa")
            self.o_khung[mua] = o
        self.o_thuc_hien = QCheckBox("Đại đội thực hiện chế độ này")
        self.o_chu_thich = QLineEdit()
        self.o_chu_thich.setPlaceholderText("Ví dụ: do đơn vị cấp trên tổ chức")
        self.o_thuc_hien.toggled.connect(lambda b: self.truong_chu_thich.setVisible(not b))
        self.o_mo_ta = QPlainTextEdit()
        self.o_mo_ta.setFixedHeight(70)
        sua.addWidget(truong("Tên chế độ", self.o_ten_cd))
        self.truong_thu = truong("Thứ trong tuần", self.o_thu)
        sua.addWidget(self.truong_thu)
        hai_mua = QHBoxLayout()
        hai_mua.setSpacing(12)
        for mua, ten in MUA.items():
            hai_mua.addWidget(truong(f"Khung giờ {ten.lower()}", self.o_khung[mua]))
        sua.addLayout(hai_mua)
        sua.addWidget(nhan("Mỗi dòng một khung giờ, ghi chú phía sau. Ví dụ: 11:30–13:45 Nghỉ trưa; "
                           "21:30–05:00 Tắt đèn đi ngủ.", phong(co=12.5), Mau.CHU_MO, True))
        sua.addWidget(self.o_thuc_hien)
        self.truong_chu_thich = truong("Chú thích (vì sao không thực hiện)", self.o_chu_thich)
        sua.addWidget(self.truong_chu_thich)
        sua.addWidget(truong("Mô tả / nội dung kiểm tra", self.o_mo_ta))
        nut_cd = NutLenh("Lưu chế độ", "chinh", "✓", nho=True)
        nut_cd.clicked.connect(self.luu_che_do)
        sua.addWidget(nut_cd, 0, Qt.AlignmentFlag.AlignRight)
        sua.addStretch(1)
        khoi_sua = QWidget()
        khoi_sua.setFixedWidth(420)
        khoi_sua.setLayout(sua)
        sua.setContentsMargins(0, 0, 0, 0)
        than.addWidget(khoi_sua, 0, Qt.AlignmentFlag.AlignTop)
        self.khung_tg.noi_dung.addLayout(than)
        self.bo.addWidget(self.khung_tg)
        self.bo.addStretch(1)
        self._che_do: list[dict] = []
        self._don_vi: list[dict] = []

    def lam_moi(self):
        dd = self.kho.dai_doi()
        self.o_ten_dd.setText(dd.get("ten", ""))
        self.o_ky_hieu_dd.setText(dd.get("ky_hieu", ""))
        self.o_cap_tren.setText(self.kho.doc("ten_cap_tren"))
        self._don_vi = self.kho.don_vi_con()
        self.bang_dv.setRowCount(len(self._don_vi))
        for r, d in enumerate(self._don_vi):
            self.bang_dv.setItem(r, 0, o_bang(d["ky_hieu"], Mau.VANG, phong(PHONG_TIEU_DE, 14, QFont.Weight.DemiBold),
                                              du_lieu=d["id"]))
            self.bang_dv.setItem(r, 1, o_bang(d["ten"], Mau.CHU))
            it = o_bang(dm.CAP_DON_VI[d["cap"]], Mau.CHU_MO)
            it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.bang_dv.setItem(r, 2, it)
        chieu_cao_vua(self.bang_dv)
        sao_luu = sorted((thu_muc_du_lieu() / "sao-luu").glob("*.db")) if (thu_muc_du_lieu() / "sao-luu").exists() else []
        lan_cuoi = (datetime.fromtimestamp(sao_luu[-1].stat().st_mtime).strftime("%H:%M ngày %d/%m/%Y")
                    if sao_luu else "chưa sao lưu lần nào")
        self.nhan_dl.setText(
            f"Toàn bộ dữ liệu của đơn vị nằm trong thư mục:\n{thu_muc_du_lieu()}\n\n"
            f"Nên sao lưu cuối mỗi tuần. Khi chuyển sang máy khác, chép cả thư mục này.\n"
            f"Lần sao lưu gần nhất: {lan_cuoi}.")
        nd = self.kho.nguoi_dung or {}
        self.nhan_tk.setText(f"{nd.get('ho_ten', '')} · tên đăng nhập: {nd.get('ten_dang_nhap', '')}")
        self.nap_che_do()

    def doi_mua(self, i: int):
        mua = list(MUA)[i]
        if mua == self.kho.mua_hien_tai():
            return
        self.kho.dat_mua(mua)
        self.cua_so.cap_nhat_thanh_tren()
        self.bao(f"Đã chuyển sang thời gian biểu {MUA[mua].lower()}")

    def nap_che_do(self):
        self.chon_mua.chon = list(MUA).index(self.kho.mua_hien_tai())
        self.chon_mua.update()
        loai = "ngay" if self.loc_loai.chon == 0 else "tuan"
        self._che_do = self.kho.danh_sach_che_do(loai, mua="tat_ca")
        self.truong_thu.setVisible(loai == "tuan")
        self.bang_cd.setRowCount(len(self._che_do))
        dang = self.kho.mua_hien_tai()
        for r, cd in enumerate(self._che_do):
            thuc_hien = bool(cd["dai_doi_thuc_hien"])
            self.bang_cd.setItem(r, 0, o_bang(f"{r + 1:02d}", Mau.CHU_MO, phong(PHONG_TIEU_DE, 13, QFont.Weight.Bold)))
            o_ten = o_bang(cd["ten"] + ("" if thuc_hien else "  ·  không thực hiện"),
                           Mau.CHU if thuc_hien else Mau.CHU_MO, phong(co=14.5, dam=QFont.Weight.DemiBold))
            o_ten.setToolTip(cd["chu_thich"] if not thuc_hien else cd["mo_ta"])
            self.bang_cd.setItem(r, 1, o_ten)
            self.bang_cd.setItem(r, 2, o_bang(dm.THU[cd["thu"]] if cd["thu"] is not None else "Hằng ngày", Mau.CHU_PHU))
            for c, mua in enumerate(MUA, start=3):
                o = o_bang(self._chuoi_khung(cd, mua, "   ", ghi_chu=False), Mau.CHU if mua == dang else Mau.CHU_MO,
                           phong(PHONG_TIEU_DE, 12.5))
                o.setToolTip(self._chuoi_khung(cd, mua, "\n", ghi_chu=True))
                self.bang_cd.setItem(r, c, o)
        for c, mua in enumerate(MUA, start=3):
            self.bang_cd.horizontalHeaderItem(c).setText(hoa(MUA[mua]) + ("  ●" if mua == dang else ""))
        chieu_cao_vua(self.bang_cd)
        if self._che_do:
            self.bang_cd.selectRow(0)

    @staticmethod
    def _chuoi_khung(cd, mua: str, noi: str = "\n", ghi_chu: bool = True) -> str:
        return noi.join(f"{k['bat_dau']}–{k['ket_thuc']}" + (f" {k['ghi_chu']}" if ghi_chu and k["ghi_chu"] else "")
                        for k in cd["khung_gio"] if k["mua"] in (mua, "chung"))

    def chon_che_do(self):
        r = self.bang_cd.currentRow()
        if r < 0 or r >= len(self._che_do):
            return
        cd = self._che_do[r]
        self.o_ten_cd.setText(cd["ten"])
        self.o_thu.setCurrentIndex(cd["thu"] or 0)
        for mua, o in self.o_khung.items():
            o.setPlainText(self._chuoi_khung(cd, mua))
        self.o_thuc_hien.setChecked(bool(cd["dai_doi_thuc_hien"]))
        self.truong_chu_thich.setVisible(not cd["dai_doi_thuc_hien"])
        self.o_chu_thich.setText(cd["chu_thich"])
        self.o_chu_thich.setCursorPosition(0)
        self.o_mo_ta.setPlainText(cd["mo_ta"])

    def luu_che_do(self):
        r = self.bang_cd.currentRow()
        if r < 0:
            return
        cd = self._che_do[r]
        khung = {}
        for mua, o in self.o_khung.items():
            try:
                khung[mua] = doc_khung_gio(o.toPlainText())
            except ValueError as loi:
                self.bao(f"{MUA[mua]}: {loi}", Mau.DO)
                return
        self.kho.sua_che_do(cd["id"], self.o_ten_cd.text().strip() or cd["ten"], self.o_mo_ta.toPlainText().strip(),
                            self.o_thu.currentIndex() if cd["loai"] == "tuan" else None, khung,
                            self.o_thuc_hien.isChecked(), self.o_chu_thich.text().strip())
        self.nap_che_do()
        self.bang_cd.selectRow(r)
        self.cua_so.cap_nhat_thanh_tren()
        self.bao(f"Đã lưu thời gian biểu: {cd['ten']}")

    def luu_don_vi(self):
        dd = self.kho.dai_doi()
        self.kho.sua_don_vi(dd["id"], self.o_ten_dd.text().strip() or dd["ten"], self.o_ky_hieu_dd.text().strip() or dd["ky_hieu"])
        self.kho.ghi("ten_cap_tren", self.o_cap_tren.text().strip())
        for r in range(self.bang_dv.rowCount()):
            dv_id = self.bang_dv.item(r, 0).data(Qt.ItemDataRole.UserRole + 1)
            self.kho.sua_don_vi(dv_id, self.bang_dv.item(r, 1).text().strip(), self.bang_dv.item(r, 0).text().strip())
        self.lam_moi()
        self.bao("Đã lưu thông tin đơn vị")

    def them_don_vi(self, cap: str):
        self.kho.them_don_vi(cap)
        self.lam_moi()
        self.bao(f"Đã thêm {dm.CAP_DON_VI[cap].lower()} mới – bấm đúp vào tên để sửa")

    def sao_luu(self):
        thu_muc = thu_muc_du_lieu() / "sao-luu"
        thu_muc.mkdir(exist_ok=True)
        dich = thu_muc / f"sao-luu-{datetime.now():%Y%m%d-%H%M%S}.db"
        self.kho.sao_luu(dich)
        self.bao(f"Đã sao lưu: {dich.name}")

    def doi_mat_khau(self):
        nd = self.kho.nguoi_dung or {}
        if not self.kho.dang_nhap(nd.get("ten_dang_nhap", ""), self.o_mk_cu.text()):
            self.bao("Mật khẩu hiện tại không đúng", Mau.DO)
            return
        if len(self.o_mk_moi.text()) < 6:
            self.bao("Mật khẩu mới cần ít nhất 6 ký tự", Mau.DO)
            return
        self.kho.tao_tai_khoan(nd["ten_dang_nhap"], self.o_mk_moi.text(), nd["ho_ten"], nd["cap_bac"], nd["chuc_vu"])
        self.o_mk_cu.clear()
        self.o_mk_moi.clear()
        self.bao("Đã đổi mật khẩu")
