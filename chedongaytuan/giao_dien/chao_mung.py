"""Lời chào sau khi đăng nhập: quân số hôm nay và việc cần nhắc; lần đầu dùng thì hướng dẫn ba bước."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QHBoxLayout, QWidget

from chedongaytuan.cau_hinh import ds_sao_luu
from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.giao_dien.chu_de import DAM, Mau, phong, phong_tieu_de
from chedongaytuan.giao_dien.thanh_phan import ChiSo, Logo, Nut, nhan, ve_bieu_tuong
from chedongaytuan.giao_dien.thong_bao import GIUA, HopThe
from chedongaytuan.nghiep_vu import danh_muc as dm
from chedongaytuan.nghiep_vu.nhac_viec import nhac_viec

BA_BUOC = ["Vào Cài đặt, xem lại tên các đơn vị trực thuộc.", "Vào Quân nhân, thêm danh sách của đại đội.",
           "Mỗi ngày: ghi người vắng, nhận xét chế độ rồi bấm Chốt ngày."]


class _Hinh(QWidget):
    """Biểu tượng nhỏ, hoặc số thứ tự trong hình tròn vàng nhạt."""

    def __init__(self, hinh: str = "", mau: str = Mau.CHU, so: int = 0):
        super().__init__()
        self.setFixedSize(28, 28)
        self._hinh, self._mau, self._so = hinh, mau, so

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self._hinh:
            ve_bieu_tuong(p, self._hinh, QRectF(3, 3, 22, 22), self._mau)
            return
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(Mau.q(Mau.VANG_NHAT))
        p.drawEllipse(self.rect())
        p.setPen(Mau.q(Mau.CHU))
        p.setFont(phong(14, DAM))
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, str(self._so))


class HopChaoMung(HopThe):
    AM_THANH = "chao_mung"

    def __init__(self, cha: QWidget, kho: Kho, hom_nay: date | None = None):
        super().__init__(cha, "Chào mừng", 560)
        hom_nay = hom_nay or date.today()
        ban = kho.lap_ban_chot(hom_nay)
        self.lan_dau = not kho.danh_sach_quan_nhan()
        ten = (kho.nguoi_dung or {}).get("ho_ten", "")
        self.than.addWidget(Logo(64), 0, GIUA)
        self.than.addSpacing(4)
        self._giua(f"Chào mừng đồng chí\n{ten}", phong_tieu_de(28), Mau.CHU)
        self._giua("Phần mềm đã sẵn sàng. Ba bước để bắt đầu:" if self.lan_dau else
                   f"{dm.THU[hom_nay.weekday()]}, ngày {hom_nay:%d/%m/%Y}", phong(16), Mau.CHU_PHU)
        self.than.addSpacing(8)
        if self.lan_dau:
            self.viec = BA_BUOC
            for i, viec in enumerate(BA_BUOC, 1):
                self._dong(_Hinh(so=i), viec)
        else:
            so = QHBoxLayout()
            so.setSpacing(44)
            so.addStretch(1)
            for ten_so, khoa, mau in (("Tổng quân số", "tong", Mau.CHU), ("Có mặt", "co_mat", Mau.XANH),
                                      ("Vắng", "vang", Mau.CAM)):
                o = ChiSo(ten_so, mau)
                o.dat(ban[khoa])
                so.addWidget(o)
            so.addStretch(1)
            self.than.addLayout(so)
            self.than.addSpacing(8)
            het_han = [v["ho_ten"] for v in kho.danh_sach_vang(hom_nay) if v["den_ngay"] == hom_nay.isoformat()]
            sao_luu = ds_sao_luu()
            self.viec = nhac_viec(hom_nay, {date.fromisoformat(c["ngay"]) for c in kho.danh_sach_chot()}, het_han,
                                  date.fromtimestamp(sao_luu[-1].stat().st_mtime) if sao_luu else None)
            for viec in self.viec:
                self._dong(_Hinh("canh_bao", Mau.CAM), viec)
            if not self.viec:
                self._dong(_Hinh("dau", Mau.XANH), "Mọi việc hôm nay đã xong.")
        self.than.addSpacing(14)
        nut = Nut("Bắt đầu" if self.lan_dau else "Vào làm việc", "chinh")
        nut.setMinimumHeight(48)
        nut.setDefault(True)
        nut.clicked.connect(self.accept)
        self.than.addWidget(nut)

    def _giua(self, chu: str, font, mau: str):
        lb = nhan(chu, font, mau, True)
        lb.setTextFormat(Qt.TextFormat.PlainText)
        lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.than.addWidget(lb)

    def _dong(self, hinh: QWidget, chu: str):
        h = QHBoxLayout()
        h.setSpacing(12)
        h.addWidget(hinh, 0, Qt.AlignmentFlag.AlignTop)
        lb = nhan(chu, phong(16), Mau.CHU, True)
        lb.setTextFormat(Qt.TextFormat.PlainText)
        h.addWidget(lb, 1)
        self.than.addLayout(h)
