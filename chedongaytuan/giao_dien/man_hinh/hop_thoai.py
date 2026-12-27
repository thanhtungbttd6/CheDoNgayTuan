"""Các hộp thoại mở từ màn hình Quân số: ghi người vắng, danh sách vắng, sổ đã chốt."""

from __future__ import annotations

from datetime import date, timedelta

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QCheckBox, QComboBox, QCompleter, QHBoxLayout, QLineEdit, QVBoxLayout)

from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.giao_dien import am_thanh, thong_bao
from chedongaytuan.giao_dien.chu_de import DAM, VUA, Mau, phong, phong_tieu_de
from chedongaytuan.giao_dien.man_hinh.co_so import VAI_TRO_ID, ngay_tu_o, o_bang, o_ngay, tao_bang
from chedongaytuan.giao_dien.thanh_phan import Nut, nhan, truong
from chedongaytuan.nghiep_vu import danh_muc as dm


def ngay_vn(iso: str) -> str:
    return date.fromisoformat(iso).strftime("%d/%m/%Y")


class HopThoai(thong_bao.HopCoNen):
    """Khung chung: tiêu đề, nội dung, hàng nút dưới cùng (có sẵn nút đóng)."""

    def __init__(self, cha, tieu_de: str, rong: int, nut_dong: str = "Đóng"):
        super().__init__(cha)
        self.setWindowTitle(tieu_de)
        self.setMinimumWidth(rong)
        bo = QVBoxLayout(self)
        bo.setContentsMargins(28, 24, 28, 24)
        bo.setSpacing(16)
        bo.addWidget(nhan(tieu_de, phong_tieu_de(27)))
        self.noi_dung = QVBoxLayout()
        self.noi_dung.setSpacing(14)
        bo.addLayout(self.noi_dung, 1)
        self.hang_nut = QHBoxLayout()
        self.hang_nut.setSpacing(12)
        self.hang_nut.addStretch(1)
        dong = Nut(nut_dong, "phu")
        dong.clicked.connect(self.reject)
        self.hang_nut.addWidget(dong)
        bo.addLayout(self.hang_nut)

    def bao_loi(self, van_ban: str) -> None:
        """Ghi lỗi ngay trong hộp thoại (nhãn ``loi``) kèm tiếng báo."""
        self.loi.setText(van_ban)
        am_thanh.phat("loi")


class HopGhiVang(HopThoai):
    def __init__(self, cha, kho: Kho, ngay: date):
        super().__init__(cha, "Ghi người vắng", 620, "Bỏ qua")
        self.kho = kho
        self.o_qn = QComboBox()
        self.o_qn.setEditable(True)
        self.o_qn.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        for q in kho.danh_sach_quan_nhan():
            self.o_qn.addItem(f"{q['ho_ten']} · {dm.ky_hieu_day_du(q['ky_hieu_don_vi'], q['tieu_doi'])}", q["id"])
        self.o_qn.setCurrentIndex(-1)
        self.o_qn.lineEdit().setPlaceholderText("Gõ tên để tìm")
        goi_y = self.o_qn.completer()
        goi_y.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        goi_y.setFilterMode(Qt.MatchFlag.MatchContains)
        self.o_ly_do = QComboBox()
        for ma, ten in dm.LY_DO_VANG.items():
            self.o_ly_do.addItem(ten, ma)
        self.o_tu = o_ngay(ngay)
        self.o_den = o_ngay(ngay + timedelta(days=1))
        self.o_chua_ro = QCheckBox("Chưa rõ ngày về")
        self.o_chua_ro.toggled.connect(lambda b: self.o_den.setEnabled(not b))
        self.o_ghi_chu = QLineEdit()
        self.noi_dung.addWidget(truong("Họ và tên", self.o_qn))
        self.noi_dung.addWidget(truong("Lý do", self.o_ly_do))
        hang = QHBoxLayout()
        hang.setSpacing(16)
        hang.addWidget(truong("Vắng từ ngày", self.o_tu))
        hang.addWidget(truong("Đến hết ngày", self.o_den))
        hang.addWidget(self.o_chua_ro, 0, Qt.AlignmentFlag.AlignBottom)
        hang.addStretch(1)
        self.noi_dung.addLayout(hang)
        self.noi_dung.addWidget(truong("Ghi chú (nếu có)", self.o_ghi_chu))
        self.loi = nhan("", phong(15), Mau.CAM)
        self.noi_dung.addWidget(self.loi)
        nut = Nut("Lưu", "chinh")
        nut.setDefault(True)
        nut.clicked.connect(self.luu)
        self.hang_nut.addWidget(nut)

    def _quan_nhan_id(self) -> int | None:
        """Chỉ nhận khi chữ trong ô khớp đúng một dòng danh sách, tránh ghi nhầm người đã chọn trước đó."""
        chu, i = self.o_qn.currentText().strip(), self.o_qn.currentIndex()
        if i < 0 or self.o_qn.itemText(i) != chu:
            i = self.o_qn.findText(chu, Qt.MatchFlag.MatchFixedString) if chu else -1
        return self.o_qn.itemData(i) if i >= 0 else None

    def luu(self):
        qn_id = self._quan_nhan_id()
        if qn_id is None:
            self.bao_loi("Chọn một quân nhân trong danh sách")
            return
        tu = ngay_tu_o(self.o_tu)
        den = None if self.o_chua_ro.isChecked() else ngay_tu_o(self.o_den)
        if den and den < tu:
            self.bao_loi("Ngày về không được trước ngày đi")
            return
        trung = self.kho.vang_trung(qn_id, tu, den)
        if trung:
            ten = self.o_qn.currentText().split(" · ")[0]
            den_cu = f"đến {ngay_vn(trung['den_ngay'])}" if trung["den_ngay"] else "chưa rõ ngày về"
            if not thong_bao.hoi(self, "Người này đã được ghi vắng",
                                 f"{ten} đã ghi {dm.nhan(dm.LY_DO_VANG, trung['ly_do']).lower()} từ "
                                 f"{ngay_vn(trung['tu_ngay'])}, {den_cu}. Vẫn ghi thêm lần này?",
                                 "Vẫn ghi", "Xem lại", "canh_bao"):
                return
        self.kho.them_vang(qn_id, self.o_ly_do.currentData(), tu, den, self.o_ghi_chu.text().strip())
        self.accept()


class HopDanhSachVang(HopThoai):
    da_doi = Signal()

    def __init__(self, cha, kho: Kho, ngay: date):
        super().__init__(cha, f"Danh sách vắng ngày {ngay:%d/%m/%Y}", 980)
        self.kho, self.ngay = kho, ngay
        self.bang = tao_bang(["Họ và tên", "Đơn vị", "Lý do", "Từ ngày", "Đến ngày", "Ghi chú"],
                             [0, 110, 140, 120, 120, 180])
        self.bang.setMinimumHeight(420)
        self.noi_dung.addWidget(self.bang)
        self.loi = nhan("Chọn một dòng rồi bấm nút bên dưới.", phong(15), Mau.CHU_PHU)
        self.noi_dung.addWidget(self.loi)
        nut_ve = Nut("Đã về đơn vị", "chinh")
        nut_ve.clicked.connect(self.da_ve)
        nut_xoa = Nut("Xoá vì ghi nhầm", "phu")
        nut_xoa.clicked.connect(self.hoi_xoa)
        for i, nut in enumerate((nut_ve, nut_xoa)):
            self.hang_nut.insertWidget(i, nut)
        self.nap()

    def nap(self):
        ds = self.kho.danh_sach_vang(self.ngay)
        self.bang.setRowCount(len(ds))
        for r, v in enumerate(ds):
            self.bang.setItem(r, 0, o_bang(f"{v['cap_bac']} {v['ho_ten']}", Mau.CHU, phong(15, VUA), du_lieu=v["id"]))
            self.bang.setItem(r, 1, o_bang(dm.ky_hieu_day_du(v["ky_hieu_don_vi"], v["tieu_doi"]), Mau.CHU, phong(15, VUA)))
            self.bang.setItem(r, 2, o_bang(dm.nhan(dm.LY_DO_VANG, v["ly_do"])))
            self.bang.setItem(r, 3, o_bang(ngay_vn(v["tu_ngay"])))
            den = v["den_ngay"]
            self.bang.setItem(r, 4, o_bang(ngay_vn(den) if den else "Chưa rõ", Mau.CHU if den else Mau.CAM))
            self.bang.setItem(r, 5, o_bang(v["ghi_chu"] or "", Mau.CHU_PHU))
        self.bang.setCurrentCell(-1, -1)

    def _chon(self) -> int | None:
        r = self.bang.currentRow()
        if r < 0:
            self.bao_loi("Chưa chọn quân nhân nào trong danh sách.")
            return None
        return self.bang.item(r, 0).data(VAI_TRO_ID)

    def _xong(self, loi_nhan: str, tieng: str = "thanh_cong"):
        self.nap()
        self.loi.setText(loi_nhan)
        am_thanh.phat(tieng)
        self.da_doi.emit()

    def da_ve(self):
        vid = self._chon()
        if vid is not None:
            self.kho.ket_thuc_vang(vid, self.ngay - timedelta(days=1))
            self._xong(f"Đã ghi: có mặt từ ngày {self.ngay:%d/%m/%Y}.")

    def hoi_xoa(self):
        vid = self._chon()
        if vid is None:
            return
        ten = self.bang.item(self.bang.currentRow(), 0).text()
        if thong_bao.hoi(self, "Xoá lần vắng mặt", f"Xoá lần vắng mặt này của {ten}? Chỉ xoá khi ghi nhầm.",
                         "Xoá", "Không xoá", "xoa"):
            self.xoa(vid)

    def xoa(self, vid: int):
        self.kho.xoa_vang(vid)
        self._xong("Đã xoá.", "xoa")


class HopSoChot(HopThoai):
    """Sổ các ngày đã chốt; bấm một dòng để mở lại ngày đó."""

    def __init__(self, cha, kho: Kho):
        super().__init__(cha, "Các ngày đã chốt", 920)
        self.ngay_chon: date | None = None
        self.noi_dung.addWidget(nhan("Bấm vào một ngày để xem lại.", phong(15), Mau.CHU_PHU))
        ds = kho.danh_sach_chot()
        self.bang = tao_bang(["Ngày", "Quân số", "Có mặt", "Vắng", "Chế độ", "Người chốt"], [225, 95, 90, 80, 140, 0])
        self.bang.setMinimumHeight(460)
        self.bang.setRowCount(len(ds))
        nhan_xet = kho.ds_nhan_xet(date.fromisoformat(ds[-1]["ngay"]), date.fromisoformat(ds[0]["ngay"])) if ds else {}
        for r, c in enumerate(ds):
            ngay = date.fromisoformat(c["ngay"])
            nx = nhan_xet.get(c["ngay"])
            self.bang.setItem(r, 0, o_bang(f"{dm.THU[ngay.weekday()]}, {ngay:%d/%m/%Y}", Mau.CHU, phong(15, VUA),
                                           du_lieu=c["ngay"]))
            self.bang.setItem(r, 1, o_bang(c["tong"], Mau.CHU, phong(15, VUA)))
            self.bang.setItem(r, 2, o_bang(c["co_mat"], Mau.XANH, phong(15, DAM)))
            self.bang.setItem(r, 3, o_bang(c["vang"], Mau.CAM if c["vang"] else Mau.CHU_MO, phong(15, DAM)))
            self.bang.setItem(r, 4, o_bang(dm.ten_danh_gia(nx),
                                           Mau.CAM if nx and nx["danh_gia"] == "co_ton_tai" else Mau.CHU_PHU))
            self.bang.setItem(r, 5, o_bang(c["nguoi_chot"], Mau.CHU_PHU))
        self.bang.cellClicked.connect(self.mo_ngay)
        self.noi_dung.addWidget(self.bang)

    def mo_ngay(self, r: int, _c: int = 0):
        self.ngay_chon = date.fromisoformat(self.bang.item(r, 0).data(VAI_TRO_ID))
        self.accept()
