"""04 – Chế độ ngày: ma trận 11 chế độ × đơn vị, bấm ô để đổi kết quả, khung chi tiết để ghi khắc phục."""

from __future__ import annotations

from datetime import date, datetime

from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QPlainTextEdit, QSpinBox, QWidget

from chedongaytuan.giao_dien.chu_de import KY_HIEU_TRANG_THAI, MAU_TRANG_THAI, PHONG_TIEU_DE, Mau, phong, phong_nhan
from chedongaytuan.giao_dien.man_hinh.co_so import ManHinh, chieu_cao_vua, ngay_tu_o, o_bang, o_ngay, tao_bang
from chedongaytuan.giao_dien.thanh_phan import (BoChon, ChipTrangThai, KhungVat, NutLenh, UyQuyenTrangThai, hoa, nhan,
                                                truong)
from chedongaytuan.nghiep_vu import danh_muc as dm
from chedongaytuan.nghiep_vu.che_do_mac_dinh import MUA
from chedongaytuan.nghiep_vu.thong_ke import khung_dang_dien_ra, ti_le_hoan_thanh

THU_NGAN = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]


def chu_thich() -> QWidget:
    w = QWidget()
    bo = QHBoxLayout(w)
    bo.setContentsMargins(0, 0, 0, 0)
    bo.setSpacing(6)
    for ma in dm.VONG_TRANG_THAI:
        bo.addWidget(ChipTrangThai(KY_HIEU_TRANG_THAI[ma], MAU_TRANG_THAI[ma], ma == "hoan_thanh"))
        bo.addWidget(nhan(dm.TRANG_THAI_THUC_HIEN[ma], phong(co=13), Mau.CHU_PHU))
        bo.addSpacing(10)
    return w


class ManHinhCheDoNgay(ManHinh):
    MA = "11 CHẾ ĐỘ TRONG NGÀY"
    TIEU_DE = "Chế độ ngày"
    MO_TA = "Bấm vào một ô để đánh dấu kết quả; ghi quân số tham gia và nội dung cần khắc phục ở khung bên phải"
    LOAI = "ngay"

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        self.bay_gio_co_dinh: datetime | None = None
        self._tao_dieu_khien_ngay()
        hang = QHBoxLayout()
        hang.setSpacing(16)
        self.khung = KhungVat("Kết quả thực hiện", nhan_manh=True)
        self.bang = tao_bang(["#", "Chế độ", "Thời gian"], [48, 0, 170], 46)
        self.bang.setItemDelegate(UyQuyenTrangThai(self.bang))
        self.bang.setSelectionBehavior(self.bang.SelectionBehavior.SelectItems)
        self.bang.cellClicked.connect(self.bam_o)
        self.bang.currentCellChanged.connect(lambda r, c, *_: self.chon_o(r, c))
        self.khung.noi_dung.addWidget(self.bang)
        self.tong_ket = nhan("", phong(co=14), Mau.CHU_PHU)
        self.khung.noi_dung.addWidget(self.tong_ket)
        self.khung.noi_dung.addWidget(chu_thich(), 0, Qt.AlignmentFlag.AlignLeft)
        hang.addWidget(self.khung, 1)

        self.khung_ct = KhungVat("Chi tiết")
        self.khung_ct.setFixedWidth(330)
        f = self.khung_ct.noi_dung
        self.nhan_cd = nhan("", phong(PHONG_TIEU_DE, 19, QFont.Weight.DemiBold), Mau.CHU, True)
        self.nhan_dv = nhan("", phong_nhan(11), Mau.VANG)
        self.nhan_gio = nhan("", phong(co=13.5), Mau.CHU_PHU, True)
        f.addWidget(self.nhan_dv)
        f.addWidget(self.nhan_cd)
        f.addWidget(self.nhan_gio)
        self.chon_tt = BoChon(["HT", "CHT", "KTH"])
        f.addWidget(truong("Kết quả", self.chon_tt, "HT: hoàn thành · CHT: chưa hoàn thành · KTH: không thực hiện"))
        self.o_qs = QSpinBox()
        self.o_qs.setRange(0, 999)
        self.o_qs.setFont(phong(PHONG_TIEU_DE, 15))
        self.o_kp = QPlainTextEdit()
        self.o_kp.setPlaceholderText("Ví dụ: nội vụ chưa đúng quy định, 2 đồng chí dậy muộn…")
        self.o_kp.setFixedHeight(96)
        f.addWidget(truong("Quân số tham gia", self.o_qs))
        f.addWidget(truong("Nội dung cần khắc phục", self.o_kp))
        self.nhan_cap_nhat = nhan("", phong(co=12.5), Mau.CHU_MO, True)
        f.addWidget(self.nhan_cap_nhat)
        f.addStretch(1)
        nut = NutLenh("Lưu kết quả", "chinh", "✓")
        nut.clicked.connect(self.luu_chi_tiet)
        f.addWidget(nut, 0, Qt.AlignmentFlag.AlignRight)
        hang.addWidget(self.khung_ct, 0, Qt.AlignmentFlag.AlignTop)
        self.bo.addLayout(hang)
        self.bo.addStretch(1)
        self.che_do: list[dict] = []
        self.don_vi: list[dict] = []
        self.ket_qua: dict = {}

    # ------------------------------------------------------------------ điều khiển ngày
    def _tao_dieu_khien_ngay(self):
        nut_lui = NutLenh("◂", "phu", nho=True)
        nut_toi = NutLenh("▸", "phu", nho=True)
        nut_nay = NutLenh("Hôm nay", "ma", nho=True)
        self.o_ngay = o_ngay()
        buoc = 7 if self.LOAI == "tuan" else 1
        nut_lui.clicked.connect(lambda: self.o_ngay.setDate(self.o_ngay.date().addDays(-buoc)))
        nut_toi.clicked.connect(lambda: self.o_ngay.setDate(self.o_ngay.date().addDays(buoc)))
        nut_nay.clicked.connect(lambda: self.o_ngay.setDate(QDate(date.today())))
        self.o_ngay.dateChanged.connect(lambda _: self.lam_moi())
        for w in (nut_nay, nut_lui, self.o_ngay, nut_toi):
            self.tieu_de.hanh_dong.addWidget(w)

    def ngay_cua(self, cd: dict) -> date:
        return ngay_tu_o(self.o_ngay)

    def lay_che_do(self) -> list[dict]:
        return self.kho.danh_sach_che_do("ngay")

    # ------------------------------------------------------------------ nạp
    def lam_moi(self):
        self.che_do = self.lay_che_do()
        self.don_vi = self.kho.don_vi_con()
        ngay = ngay_tu_o(self.o_ngay)
        self.ket_qua = self.kho.ket_qua(min(self.ngay_cua(c) for c in self.che_do) if self.che_do else ngay,
                                        max(self.ngay_cua(c) for c in self.che_do) if self.che_do else ngay)
        cot = ["#", "Chế độ", "Thời gian" if self.LOAI == "ngay" else "Ngày · giờ"] + [d["ky_hieu"] for d in self.don_vi] + ["Tỷ lệ"]
        self.bang.setColumnCount(len(cot))
        self.bang.setHorizontalHeaderLabels(
            [c.upper() for c in cot[:3]] + [d["ky_hieu"] for d in self.don_vi] + ["TỶ LỆ"])
        for i in range(3, 3 + len(self.don_vi)):
            self.bang.setColumnWidth(i, 76)
            self.bang.horizontalHeaderItem(i).setToolTip(self.don_vi[i - 3]["ten"])
        self.bang.setColumnWidth(2, 120 if self.LOAI == "ngay" else 130)
        self.bang.setColumnWidth(len(cot) - 1, 64)
        self.bang.setColumnWidth(0, 50)
        self.bang.setRowCount(len(self.che_do))
        bay_gio = self.bay_gio_co_dinh or datetime.now()
        tat_ca = []
        for r, cd in enumerate(self.che_do):
            dang = self.LOAI == "ngay" and ngay == bay_gio.date() and any(
                khung_dang_dien_ra(k["bat_dau"], k["ket_thuc"], bay_gio.time()) for k in cd["khung_gio"])
            self.bang.setItem(r, 0, o_bang(f"{r + 1:02d}", Mau.VANG if dang else Mau.CHU_MO,
                                           phong(PHONG_TIEU_DE, 13, QFont.Weight.Bold)))
            thuc_hien = bool(cd.get("dai_doi_thuc_hien", 1))
            o_ten = o_bang(("▶  " if dang and thuc_hien else "") + cd["ten"] + ("" if thuc_hien else "  ·  không thực hiện"),
                           Mau.VANG if dang and thuc_hien else (Mau.CHU if thuc_hien else Mau.CHU_MO),
                           phong(co=15, dam=QFont.Weight.DemiBold))
            o_ten.setToolTip(cd["ten"] + ("" if thuc_hien else f"\n{cd.get('chu_thich') or 'Đại đội không thực hiện'}"))
            self.bang.setItem(r, 1, o_ten)
            gio = "  ".join(f"{k['bat_dau']}–{k['ket_thuc']}" for k in cd["khung_gio"])
            if self.LOAI == "tuan":
                gio = f"{THU_NGAN[cd['thu'] or 0]} {self.ngay_cua(cd):%d.%m} · {cd['khung_gio'][0]['bat_dau'] if cd['khung_gio'] else ''}"
            elif len(cd["khung_gio"]) > 1:
                k0 = cd["khung_gio"][0]
                gio = f"{k0['bat_dau']}–{k0['ket_thuc']}  +{len(cd['khung_gio']) - 1}"
            o = o_bang(gio, Mau.CHU_PHU, phong(PHONG_TIEU_DE, 12.5))
            o.setToolTip(f"{MUA[self.kho.mua_hien_tai()]}\n" + (f"{dm.THU[cd['thu'] or 0]} {self.ngay_cua(cd):%d/%m/%Y}\n" if self.LOAI == "tuan" else "") + "\n".join(f"{k['bat_dau']}–{k['ket_thuc']}  {k['ghi_chu']}" for k in cd["khung_gio"]))
            self.bang.setItem(r, 2, o)
            tt_hang = []
            if not thuc_hien:
                for c in range(len(self.don_vi)):
                    it = o_bang("")
                    it.setData(Qt.ItemDataRole.UserRole, "khong_ap_dung")
                    it.setToolTip(cd.get("chu_thich") or "Đại đội không thực hiện")
                    self.bang.setItem(r, 3 + c, it)
                self.bang.setItem(r, 3 + len(self.don_vi), o_bang("—", Mau.CHU_MO, phong(PHONG_TIEU_DE, 14)))
                continue
            for c, dv in enumerate(self.don_vi):
                tt = self.ket_qua.get((self.ngay_cua(cd).isoformat(), cd["id"], dv["id"]), {}).get("trang_thai", "chua_cap_nhat")
                tt_hang.append(tt)
                it = o_bang("")
                it.setData(Qt.ItemDataRole.UserRole, tt)
                self.bang.setItem(r, 3 + c, it)
            tat_ca += tt_hang
            ht, dg = ti_le_hoan_thanh(tt_hang)
            self.bang.setItem(r, 3 + len(self.don_vi), o_bang(
                f"{ht}/{len(tt_hang)}", Mau.REU if ht == len(tt_hang) else (Mau.CHU_PHU if dg else Mau.CHU_MO),
                phong(PHONG_TIEU_DE, 14, QFont.Weight.DemiBold)))
        chieu_cao_vua(self.bang)
        ht, dg = ti_le_hoan_thanh(tat_ca)
        chua = len(tat_ca) - dg
        self.tong_ket.setText(
            f"<b style='color:{Mau.REU}'>{ht}</b> hoàn thành  ·  <b style='color:{Mau.CAM}'>{dg - ht}</b> chưa đạt  ·  "
            f"<b style='color:{Mau.CHU_MO}'>{chua}</b> ô chưa cập nhật  ·  tỷ lệ "
            f"<b style='color:{Mau.VANG}'>{(ht / dg if dg else 0):.0%}</b>")
        r, c = max(0, self.bang.currentRow()), max(3, self.bang.currentColumn())
        if r < len(self.che_do) and not self.che_do[r].get("dai_doi_thuc_hien", 1):
            r = next((i for i, cd in enumerate(self.che_do) if cd.get("dai_doi_thuc_hien", 1)), r)
        if self.che_do and self.don_vi:
            self.bang.setCurrentCell(r, c)
            self.chon_o(r, c)

    # ------------------------------------------------------------------ thao tác
    def _o(self, r: int, c: int):
        if r < 0 or not (3 <= c < 3 + len(self.don_vi)):
            return None
        cd, dv = self.che_do[r], self.don_vi[c - 3]
        if not cd.get("dai_doi_thuc_hien", 1):
            return None
        kq = self.ket_qua.get((self.ngay_cua(cd).isoformat(), cd["id"], dv["id"]), {})
        return cd, dv, kq

    def bam_o(self, r: int, c: int):
        o = self._o(r, c)
        if not o:
            return
        cd, dv, kq = o
        tt = kq.get("trang_thai", "chua_cap_nhat")
        moi = dm.VONG_TRANG_THAI[(dm.VONG_TRANG_THAI.index(tt) + 1) % len(dm.VONG_TRANG_THAI)]
        self.kho.luu_ket_qua(self.ngay_cua(cd), cd["id"], dv["id"], moi, kq.get("quan_so_tham_gia"),
                             kq.get("noi_dung_khac_phuc"), kq.get("ghi_chu"))
        self.lam_moi()
        self.bang.setCurrentCell(r, c)

    def chon_o(self, r: int, c: int):
        if 0 <= r < len(self.che_do) and not self.che_do[r].get("dai_doi_thuc_hien", 1):
            cd = self.che_do[r]
            self.nhan_dv.setText("ĐẠI ĐỘI KHÔNG THỰC HIỆN")
            self.nhan_cd.setText(hoa(cd["ten"]))
            self.nhan_gio.setText(f"{cd.get('chu_thich') or ''}\n{cd['mo_ta']}".strip())
            self.nhan_cap_nhat.setText("Không ghi kết quả cho chế độ này")
            return
        o = self._o(r, c)
        if not o:
            return
        cd, dv, kq = o
        self.nhan_dv.setText(f"{dv['ky_hieu']}  ·  {hoa(dv['ten'])}")
        self.nhan_cd.setText(hoa(cd["ten"]))
        self.nhan_gio.setText("\n".join(f"{k['bat_dau']}–{k['ket_thuc']}" + (f"  {k['ghi_chu']}" if k["ghi_chu"] else "")
                                         for k in cd["khung_gio"]) + f"\n\n{cd['mo_ta']}")
        tt = kq.get("trang_thai", "chua_cap_nhat")
        self.chon_tt.chon = {"hoan_thanh": 0, "chua_hoan_thanh": 1, "khong_thuc_hien": 2}.get(tt, 0)
        self.chon_tt.update()
        self.o_qs.setValue(kq.get("quan_so_tham_gia") or 0)
        self.o_kp.setPlainText(kq.get("noi_dung_khac_phuc") or "")
        self.nhan_cap_nhat.setText(f"Cập nhật: {kq['nguoi_cap_nhat'] or '—'} · {kq['cap_nhat_luc'][11:16]} "
                                   f"{date.fromisoformat(kq['cap_nhat_luc'][:10]):%d.%m}" if kq.get("cap_nhat_luc")
                                   else "Chưa có kết quả")

    def luu_chi_tiet(self):
        o = self._o(self.bang.currentRow(), self.bang.currentColumn())
        if not o:
            self.bao("Chọn một ô kết quả trong bảng", Mau.CAM)
            return
        cd, dv, kq = o
        tt = ["hoan_thanh", "chua_hoan_thanh", "khong_thuc_hien"][self.chon_tt.chon]
        r, c = self.bang.currentRow(), self.bang.currentColumn()
        self.kho.luu_ket_qua(self.ngay_cua(cd), cd["id"], dv["id"], tt, self.o_qs.value() or None,
                             self.o_kp.toPlainText().strip() or None, kq.get("ghi_chu"))
        self.lam_moi()
        self.bang.setCurrentCell(r, c)
        self.bao(f"Đã lưu: {cd['ten']} · {dv['ky_hieu']}")
