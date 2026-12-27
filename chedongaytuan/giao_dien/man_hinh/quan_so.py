"""Quân số (màn hình chính): số có mặt / vắng của từng đơn vị, nhận xét chế độ trong ngày, chốt ngày."""

from __future__ import annotations

from datetime import date, datetime

from PySide6.QtCore import QDate, QEvent, QTimer
from PySide6.QtWidgets import QFrame, QPlainTextEdit, QVBoxLayout

from chedongaytuan import bao_cao as bc
from chedongaytuan.giao_dien import thong_bao
from chedongaytuan.giao_dien.chu_de import DAM, VUA, Mau, phong
from chedongaytuan.giao_dien.man_hinh.co_so import ManHinh, chieu_cao_vua, ngay_tu_o, o_bang, o_ngay, tao_bang
from chedongaytuan.giao_dien.man_hinh.hop_thoai import HopDanhSachVang, HopGhiVang, HopSoChot
from chedongaytuan.giao_dien.man_hinh.xuat import tham_so, xuat_va_mo
from chedongaytuan.giao_dien.thanh_phan import BoChon, ChiSo, NhanTrangThai, Nut, The, hang, nhan
from chedongaytuan.nghiep_vu import danh_muc as dm
from chedongaytuan.nghiep_vu.thong_ke import so_lieu_chot

DANH_GIA = list(dm.DANH_GIA_CHE_DO)


def _ly_do(theo: dict) -> str:
    chuoi = ", ".join(f"{ten.lower()} {theo[ma]}" for ma, ten in dm.LY_DO_VANG.items() if theo.get(ma))
    return chuoi[:1].upper() + chuoi[1:]


class ManHinhQuanSo(ManHinh):
    TIEU_DE = "Quân số"

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        self.ngay = date.today()
        self.o_ngay = o_ngay()
        self.o_ngay.dateChanged.connect(lambda _: self._doi_ngay())
        nut_lui, nut_toi = Nut("", "mo", "trai"), Nut("", "mo", "phai")
        nut_lui.setToolTip("Ngày trước")
        nut_toi.setToolTip("Ngày sau")
        nut_lui.clicked.connect(lambda: self.o_ngay.setDate(self.o_ngay.date().addDays(-1)))
        nut_toi.clicked.connect(lambda: self.o_ngay.setDate(self.o_ngay.date().addDays(1)))
        nut_so = Nut("Các ngày đã chốt", "mo", "lich_su")
        nut_so.clicked.connect(self.mo_so_chot)
        nut_bc = Nut("Xuất báo cáo", "phu", "tai_ve")
        nut_bc.clicked.connect(self.xuat_bao_cao)
        for w in (nut_lui, self.o_ngay, nut_toi, nut_so, nut_bc):
            self.dau_trang.addWidget(w)

        # ---- quân số
        the = The()
        self.so = {"tong": ChiSo("Tổng quân số"), "co_mat": ChiSo("Có mặt", Mau.XANH), "vang": ChiSo("Vắng", Mau.CAM)}
        nut_ghi = Nut("Ghi người vắng", "phu", "them")
        nut_ghi.clicked.connect(self.mo_ghi_vang)
        self.nut_ds = Nut("Danh sách vắng", "phu", "danh_sach")
        self.nut_ds.clicked.connect(self.mo_danh_sach_vang)
        dau = hang(*self.so.values(), gian=36)
        dau.addLayout(hang(nut_ghi, self.nut_ds))
        the.noi_dung.addLayout(dau)
        self.bang = tao_bang(["Đơn vị", "Tổng", "Có mặt", "Vắng", "Lý do vắng"], [220, 80, 95, 80, 0], 40)
        self.bang.setSelectionMode(self.bang.SelectionMode.NoSelection)
        the.noi_dung.addWidget(self.bang)
        self.bo.addWidget(the)
        self.bo.addStretch(1)

        # ---- khung nhận xét chế độ, luôn nằm dưới cùng
        self.khung_nx = QFrame()
        self.khung_nx.setObjectName("soan")
        nx = QVBoxLayout(self.khung_nx)
        nx.setContentsMargins(20, 14, 14, 14)
        nx.setSpacing(8)
        self.nhan_chot = nhan("", phong(14), Mau.CHU_PHU)
        self.tt_chot = NhanTrangThai()
        tren = hang(nhan("Chế độ trong ngày", phong(16, DAM)))
        tren.addWidget(self.nhan_chot)
        tren.addWidget(self.tt_chot)
        nx.addLayout(tren)
        self.o_nhan_xet = QPlainTextEdit()
        self.o_nhan_xet.setFont(phong(16))
        self.o_nhan_xet.setFixedHeight(54)
        self.o_nhan_xet.setTabChangesFocus(True)
        self.o_nhan_xet.setPlaceholderText("Nhận xét chung về chế độ trong ngày…")
        self.o_nhan_xet.installEventFilter(self)
        nx.addWidget(self.o_nhan_xet)
        self.chon_danh_gia = BoChon(list(dm.DANH_GIA_CHE_DO.values()))
        self.chon_danh_gia.doi.connect(lambda _: self._luu_nhan_xet())
        self.nhan_da_luu = nhan("", phong(14), Mau.CHU_PHU)
        self.nut_chot = Nut("Chốt ngày", "chinh", "dau")
        self.nut_chot.clicked.connect(self.chot)
        duoi = hang(self.chon_danh_gia, self.nhan_da_luu)
        duoi.addWidget(self.nut_chot)
        nx.addLayout(duoi)
        self.chan_trang.addWidget(self.khung_nx)
        self._hen_luu = QTimer(self, singleShot=True, interval=700)
        self._hen_luu.timeout.connect(self._luu_nhan_xet)
        self.o_nhan_xet.textChanged.connect(self._hen_luu.start)

    def eventFilter(self, o, e):
        if o is self.o_nhan_xet and e.type() in (QEvent.Type.FocusIn, QEvent.Type.FocusOut):
            self.khung_nx.setProperty("dangGo", e.type() == QEvent.Type.FocusIn)
            self.khung_nx.style().polish(self.khung_nx)
        return super().eventFilter(o, e)

    # ------------------------------------------------------------------ nạp
    def _doi_ngay(self):
        self.luu_dang_go()  # chữ đang gõ thuộc về ngày cũ
        self.ngay = ngay_tu_o(self.o_ngay)
        self.lam_moi()

    def lam_moi(self):
        self.luu_dang_go()
        ngay = self.ngay
        self.nhan_tieu_de.setText("Hôm nay" if ngay == date.today() else dm.THU[ngay.weekday()])
        hien_tai = self.kho.lap_ban_chot(ngay)
        da_chot = self.kho.lay_chot(ngay)
        ban = da_chot or hien_tai
        for ma, o in self.so.items():
            o.dat(ban[ma])
        self.nut_ds.setText(f"Danh sách vắng ({len(hien_tai['danh_sach_vang'])})")
        self.bang.setRowCount(len(ban["don_vi"]) + 1)
        for r, d in enumerate([*ban["don_vi"], {**ban, "ten": "Cộng đại đội"}]):
            cong = r == len(ban["don_vi"])
            chu = phong(15, DAM if cong else VUA)
            self.bang.setItem(r, 0, o_bang(d["ten"], Mau.CHU, chu))
            self.bang.setItem(r, 1, o_bang(d["tong"], Mau.CHU, chu))
            self.bang.setItem(r, 2, o_bang(d["co_mat"], Mau.XANH, chu))
            self.bang.setItem(r, 3, o_bang(d["vang"], Mau.CAM if d["vang"] else Mau.CHU_MO, chu))
            o = o_bang(_ly_do(d["theo_ly_do"]), Mau.CHU_PHU)
            o.setToolTip(o.text())
            self.bang.setItem(r, 4, o)
        chieu_cao_vua(self.bang)

        nx = self.kho.lay_nhan_xet(ngay)
        self.chon_danh_gia.dat_chon(DANH_GIA.index(nx["danh_gia"]) if nx and nx["danh_gia"] else -1)
        self.o_nhan_xet.blockSignals(True)
        self.o_nhan_xet.setPlainText(nx["noi_dung"] if nx else "")
        self.o_nhan_xet.blockSignals(False)
        self._hien_chot(da_chot, hien_tai)
        self.nhan_da_luu.setText(self._loi_luu(nx is not None))

    def _hien_chot(self, da_chot: dict | None, hien_tai: dict):
        tuong_lai = self.ngay > date.today()
        for o in (self.chon_danh_gia, self.o_nhan_xet, self.nut_chot):
            o.setEnabled(not tuong_lai)
        if not da_chot:
            self.tt_chot.dat("Chưa chốt", False)
            self.nhan_chot.setText("Ngày chưa tới, chưa chốt được" if tuong_lai else "")
            self.nut_chot.setText("Chốt ngày")
        else:
            self.tt_chot.dat("Đã chốt", True)
            lech = so_lieu_chot(da_chot) != so_lieu_chot(hien_tai)
            self.nhan_chot.setText("Danh sách vắng đã thay đổi sau khi chốt. Bấm Chốt lại để cập nhật." if lech
                                   else f"Lúc {datetime.fromisoformat(da_chot['chot_luc']):%H:%M ngày %d/%m/%Y}")
            self.nut_chot.setText("Chốt lại")

    # ------------------------------------------------------------------ nhận xét chế độ
    def luu_dang_go(self):
        if self._hen_luu.isActive():
            self._luu_nhan_xet()

    def _loi_luu(self, da_luu: bool) -> str:
        loi = ["Đã lưu"] if da_luu else []
        if self.chon_danh_gia.chon < 0 and self.chon_danh_gia.isEnabled():
            loi.append("Chọn Tốt hoặc Có tồn tại")
        return ". ".join(loi)

    def _luu_nhan_xet(self):
        """Tự lưu khi chọn đánh giá hoặc ngừng gõ. Chưa chọn Tốt / Có tồn tại vẫn lưu nội dung."""
        self._hen_luu.stop()
        noi_dung = self.o_nhan_xet.toPlainText().strip()
        chon = self.chon_danh_gia.chon
        self.kho.luu_nhan_xet(self.ngay, DANH_GIA[chon] if chon >= 0 else "", noi_dung)
        self.nhan_da_luu.setText(self._loi_luu(chon >= 0 or bool(noi_dung)))

    # ------------------------------------------------------------------ thao tác
    def chot(self):
        self.luu_dang_go()
        if self.ngay > date.today():
            self.bao("Chưa thể chốt ngày chưa tới", True)
            return
        if self.chon_danh_gia.chon < 0:
            thong_bao.bao(self.window(), "canh_bao", "Chưa đánh giá chế độ",
                          "Chọn Tốt hoặc Có tồn tại ở khung Chế độ trong ngày rồi mới chốt.")
            return
        if DANH_GIA[self.chon_danh_gia.chon] == "co_ton_tai" and not self.o_nhan_xet.toPlainText().strip():
            thong_bao.bao(self.window(), "canh_bao", "Chưa ghi nội dung tồn tại",
                          "Đã chọn Có tồn tại. Hãy ghi rõ nội dung vào ô nhận xét rồi mới chốt.")
            self.o_nhan_xet.setFocus()
            return
        hien_tai = self.kho.lap_ban_chot(self.ngay)
        if not hien_tai["tong"]:
            thong_bao.bao(self.window(), "canh_bao", "Chưa có quân nhân nào",
                          "Vào mục Quân nhân, thêm danh sách của đại đội rồi mới chốt.")
            return
        cu = self.kho.lay_chot(self.ngay)
        if cu and so_lieu_chot(cu) != so_lieu_chot(hien_tai) and not thong_bao.hoi(
                self.window(), "Chốt lại ngày này?",
                f"Số đã chốt: có mặt {cu['co_mat']}/{cu['tong']}, vắng {cu['vang']}.\n"
                f"Số hiện tại: có mặt {hien_tai['co_mat']}/{hien_tai['tong']}, vắng {hien_tai['vang']}.\n"
                "Chốt lại sẽ thay số đã chốt.", "Chốt lại", "Giữ số cũ", "canh_bao"):
            return
        ban = self.kho.chot_quan_so(self.ngay)
        self.lam_moi()
        if thong_bao.bao(self.window(), "chot", f"Đã chốt ngày {self.ngay:%d/%m/%Y}",
                         f"Có mặt {ban['co_mat']}/{ban['tong']}, vắng {ban['vang']}.", ("Đóng", "Xuất báo cáo")) == 1:
            self.xuat_bao_cao()

    def xuat_bao_cao(self):
        self.luu_dang_go()
        xuat_va_mo(self, bc.BaoCaoQuanSo(), tham_so(self.kho, ky="ngay", ngay=self.ngay), "docx")

    def mo_ghi_vang(self):
        if HopGhiVang(self.window(), self.kho, self.ngay).exec():
            self.lam_moi()
            self.bao("Đã ghi người vắng")

    def mo_danh_sach_vang(self):
        hop = HopDanhSachVang(self.window(), self.kho, self.ngay)
        hop.da_doi.connect(self.lam_moi)
        hop.exec()

    def mo_so_chot(self):
        hop = HopSoChot(self.window(), self.kho)
        if hop.exec() and hop.ngay_chon:
            self.o_ngay.setDate(QDate(hop.ngay_chon))
