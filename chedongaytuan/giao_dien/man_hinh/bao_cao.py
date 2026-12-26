"""Báo cáo: chọn mẫu, kỳ báo cáo, xem trước dạng trang giấy rồi xuất Word / Excel."""

from __future__ import annotations

import re

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QTextBrowser, QWidget

from chedongaytuan import bao_cao as bc
from chedongaytuan.bao_cao.html import xuat_html
from chedongaytuan.giao_dien.chu_de import Mau, phong
from chedongaytuan.giao_dien.man_hinh.co_so import ManHinh, ngay_tu_o, o_ngay
from chedongaytuan.giao_dien.man_hinh.xuat import tham_so, xuat_file
from chedongaytuan.giao_dien.thanh_phan import BoChon, Nut, The, hang, nhan, truong


class TrangGiay(QWidget):
    """Bản xem trước: một trang giấy trắng đúng tỷ lệ A4 (dọc / ngang), co theo bề rộng chỗ trống."""

    MM = 96 / 25.4  # điểm ảnh trên một milimét ở tỷ lệ 1:1

    def __init__(self, parent=None):
        super().__init__(parent)
        bo = QHBoxLayout(self)
        bo.setContentsMargins(14, 14, 14, 14)
        self.giay = QTextBrowser()
        self.giay.setObjectName("trangGiay")
        self.giay.setOpenLinks(False)
        self.giay.setStyleSheet("QTextBrowser#trangGiay { background: #FFFFFF; color: #000000; border: none; }")
        bo.addStretch(1)
        bo.addWidget(self.giay)
        bo.addStretch(1)
        self.vb: bc.VanBanBaoCao | None = None
        self.ts: bc.ThamSoBaoCao | None = None

    def dat(self, vb: bc.VanBanBaoCao, ts: bc.ThamSoBaoCao) -> None:
        self.vb, self.ts = vb, ts
        self._ve()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._ve()

    def _ve(self) -> None:
        if self.vb is None:
            return
        rong_mm, le_mm = (297, 20) if self.vb.ngang else (210, 22)
        ty = min(1.0, max(0.45, (self.width() - 28) / (rong_mm * self.MM)))
        self.giay.setFixedWidth(round(rong_mm * self.MM * ty))
        self.giay.document().setDocumentMargin(le_mm * self.MM * ty)
        html = re.sub(r"(\d+(?:\.\d+)?)pt\b", lambda m: f"{float(m.group(1)) * ty:.1f}pt",
                      xuat_html(self.vb, self.ts))
        cuon = self.giay.verticalScrollBar().value()
        self.giay.setHtml(html)
        self.giay.verticalScrollBar().setValue(cuon)

    def van_ban(self) -> str:
        return self.giay.toPlainText()


class ManHinhBaoCao(ManHinh):
    TIEU_DE = "Báo cáo"
    TEN_MAU = {"BC-01": "Quân số", "BC-02": "Tổng hợp tuần / tháng", "BC-03": "Trích ngang quân nhân",
               "BC-04": "Cơ cấu quân nhân"}

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        self.nut_excel = Nut("Xuất Excel", "phu", "tai_ve")
        self.nut_word = Nut("Xuất Word", "chinh", "tai_ve")
        self.nut_excel.clicked.connect(lambda: self.xuat("xlsx"))
        self.nut_word.clicked.connect(lambda: self.xuat("docx"))
        self.dau_trang.addWidget(self.nut_excel)
        self.dau_trang.addWidget(self.nut_word)

        self.chon_mau = BoChon([self.TEN_MAU.get(m.ma, m.ten) for m in bc.DANH_SACH])
        self.chon_mau.doi.connect(self.doi_mau)
        self.bo.addWidget(self.chon_mau)

        self.chon_ky = BoChon([bc.KY[k] for k in bc.KY])
        self.chon_ky.doi.connect(lambda _: self.xem_truoc())
        self.o_ngay = o_ngay()
        self.o_ngay_ky = o_ngay()
        self.o_so = QLineEdit()
        self.o_so.setPlaceholderText("Để trống để ghi tay")
        self.o_so.setFixedWidth(220)
        self._hen_gio = QTimer(self, singleShot=True, interval=450)
        self._hen_gio.timeout.connect(self.xem_truoc)
        self.o_so.textEdited.connect(lambda _: self._hen_gio.start())
        for o in (self.o_ngay, self.o_ngay_ky):
            o.dateChanged.connect(lambda _: self.xem_truoc())
        self.truong_ky = truong("Kỳ báo cáo", self.chon_ky)
        self.bo.addLayout(hang(self.truong_ky, truong("Ngày báo cáo", self.o_ngay), truong("Số văn bản", self.o_so),
                               truong("Ngày ký", self.o_ngay_ky), gian=16))
        self.the_xt = The()
        self.the_xt.noi_dung.setContentsMargins(8, 8, 8, 8)
        self.trang = TrangGiay()
        self.the_xt.noi_dung.addWidget(self.trang, 1)
        self.the_xt.setMinimumHeight(420)
        self.bo.addWidget(self.the_xt, 1)
        self.bo.addWidget(nhan("Người ký, nơi nhận và địa danh sửa ở mục Cài đặt.", phong(14), Mau.CHU_PHU))
        self._hien_ky()

    @property
    def mau(self) -> bc.MauBaoCao:
        return bc.DANH_SACH[self.chon_mau.chon]

    def _hien_ky(self):
        """Chỉ cho chọn các kỳ mà mẫu đang xem hỗ trợ; mẫu chỉ có một kỳ thì ẩn ô chọn."""
        self.chon_ky.dat_muc([bc.KY[k] for k in self.mau.ky_ho_tro])
        self.truong_ky.setVisible(len(self.mau.ky_ho_tro) > 1)

    def lam_moi(self):
        self.xem_truoc()

    def doi_mau(self, _i: int):
        self.chon_ky.dat_chon(0)
        self._hien_ky()
        self.xem_truoc()

    def tham_so(self) -> bc.ThamSoBaoCao:
        return tham_so(self.kho, ky=self.mau.ky_ho_tro[self.chon_ky.chon], ngay=ngay_tu_o(self.o_ngay),
                       so_van_ban=self.o_so.text().strip(), ngay_ky=ngay_tu_o(self.o_ngay_ky))

    def xem_truoc(self):
        ts = self.tham_so()
        self.trang.dat(self.mau.lap(self.kho, ts), ts)

    def xuat(self, dinh_dang: str):
        duong = xuat_file(self.kho, self.mau, self.tham_so(), dinh_dang)
        self.bao(f"Đã xuất {duong.name}")
