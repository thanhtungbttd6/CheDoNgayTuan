"""05 – Chế độ tuần: 3 chế độ trong tuần × đơn vị, cùng lịch sử 8 tuần gần nhất."""

from __future__ import annotations

from datetime import date, timedelta

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from chedongaytuan.giao_dien.chu_de import PHONG_TIEU_DE, Mau, phong, phong_nhan
from chedongaytuan.giao_dien.man_hinh.che_do_ngay import ManHinhCheDoNgay
from chedongaytuan.giao_dien.man_hinh.co_so import chieu_cao_vua, ngay_tu_o, o_bang, tao_bang
from chedongaytuan.giao_dien.thanh_phan import KhungVat, nhan
from chedongaytuan.nghiep_vu.thong_ke import ti_le_hoan_thanh


class ManHinhCheDoTuan(ManHinhCheDoNgay):
    MA = "3 CHẾ ĐỘ TRONG TUẦN"
    TIEU_DE = "Chế độ tuần"
    MO_TA = "Chào cờ, duyệt đội ngũ và thông báo chính trị (sáng thứ Hai), tổng vệ sinh doanh trại (chiều thứ Bảy) · chọn một ngày bất kỳ để xem cả tuần"
    LOAI = "tuan"

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        self.nhan_tuan = nhan("", phong_nhan(11), Mau.VANG)
        self.khung.thanh_tieu_de.insertWidget(2, self.nhan_tuan)
        self.khung_ls = KhungVat("Lịch sử 8 tuần")
        self.bang_ls = tao_bang(["Chế độ"], [0], 42)
        self.bang_ls.horizontalHeader().setMinimumSectionSize(60)
        self.khung_ls.noi_dung.addWidget(self.bang_ls)
        self.bo.insertWidget(self.bo.count() - 1, self.khung_ls)

    def dau_tuan(self) -> date:
        d = ngay_tu_o(self.o_ngay)
        return d - timedelta(days=d.weekday())

    def ngay_cua(self, cd: dict) -> date:
        return self.dau_tuan() + timedelta(days=cd["thu"] or 0)

    def lay_che_do(self):
        return self.kho.danh_sach_che_do("tuan")

    def lam_moi(self):
        super().lam_moi()
        dau = self.dau_tuan()
        self.nhan_tuan.setText(f"TUẦN {dau.isocalendar()[1]:02d} · {dau:%d.%m} – {dau + timedelta(days=6):%d.%m.%Y}")
        tuan = [dau - timedelta(weeks=i) for i in range(7, -1, -1)]
        kq = self.kho.ket_qua(tuan[0], dau + timedelta(days=6))
        self.bang_ls.setColumnCount(1 + len(tuan))
        self.bang_ls.setHorizontalHeaderLabels(["CHẾ ĐỘ"] + [f"T{t.isocalendar()[1]:02d}" for t in tuan])
        for i in range(1, 1 + len(tuan)):
            self.bang_ls.setColumnWidth(i, 76)
        self.bang_ls.setRowCount(len(self.che_do))
        for r, cd in enumerate(self.che_do):
            self.bang_ls.setItem(r, 0, o_bang(cd["ten"], Mau.CHU, phong(co=14.5, dam=QFont.Weight.DemiBold)))
            for c, t in enumerate(tuan, 1):
                ngay = t + timedelta(days=cd["thu"] or 0)
                tt = [kq.get((ngay.isoformat(), cd["id"], dv["id"]), {}).get("trang_thai", "chua_cap_nhat")
                      for dv in self.don_vi]
                ht, dg = ti_le_hoan_thanh(tt)
                if dg == 0:
                    o = o_bang("·", Mau.CHU_MO, phong(PHONG_TIEU_DE, 14))
                else:
                    o = o_bang(f"{ht}/{len(tt)}", Mau.REU if ht == len(tt) else (Mau.CAM if ht >= len(tt) / 2 else Mau.DO),
                               phong(PHONG_TIEU_DE, 14, QFont.Weight.DemiBold))
                o.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.bang_ls.setItem(r, c, o)
        chieu_cao_vua(self.bang_ls)
