"""Cài đặt: đơn vị, thông tin ký báo cáo, sao lưu và mật khẩu – mỗi lần hiện một phần."""

from __future__ import annotations

import logging
import sqlite3
from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QLineEdit

from chedongaytuan import __version__, kich_hoat
from chedongaytuan.cau_hinh import ds_sao_luu, thu_muc_du_lieu
from chedongaytuan.giao_dien import am_thanh, thong_bao
from chedongaytuan.giao_dien.chu_de import DAM, VUA, Mau, phong
from chedongaytuan.giao_dien.man_hinh.co_so import VAI_TRO_ID, ManHinh, chieu_cao_vua, o_bang, tao_bang
from chedongaytuan.giao_dien.man_hinh.xuat import luu_the_thuc, mo_file, the_thuc
from chedongaytuan.giao_dien.thanh_phan import BoChon, Nut, The, hang, nhan, truong
from chedongaytuan.nghiep_vu import danh_muc as dm

PHAI = Qt.AlignmentFlag.AlignRight


class ManHinhCaiDat(ManHinh):
    TIEU_DE = "Cài đặt"
    RONG = 820

    def __init__(self, kho, cua_so):
        super().__init__(kho, cua_so)
        self.chon_phan = BoChon(["Đơn vị", "Báo cáo", "Sao lưu", "Mật khẩu", "Phần mềm"])
        self.chon_phan.doi.connect(self.hien_phan)
        self.bo.addWidget(self.chon_phan)
        self.phan = [self._phan_don_vi(), self._phan_bao_cao(), self._phan_sao_luu(), self._phan_mat_khau(),
                     self._phan_phan_mem()]
        for t in self.phan:
            self.bo.addWidget(t)
        self.bo.addStretch(1)
        self.hien_phan(0)

    def _phan_don_vi(self) -> The:
        the = The()
        f = the.noi_dung
        self.o_ten_dd, self.o_ky_hieu_dd, self.o_cap_tren = QLineEdit(), QLineEdit(), QLineEdit()
        h = QHBoxLayout()
        h.setSpacing(14)
        h.addWidget(truong("Tên đại đội", self.o_ten_dd), 2)
        h.addWidget(truong("Ký hiệu", self.o_ky_hieu_dd), 1)
        h.addWidget(truong("Cấp trên trực tiếp", self.o_cap_tren), 2)
        f.addLayout(h)
        f.addWidget(nhan("Đơn vị trực thuộc. Bấm đúp vào tên hoặc ký hiệu để sửa.", phong(15), Mau.CHU_PHU))
        self.bang_dv = tao_bang(["Tên đơn vị", "Ký hiệu", "Loại"], [0, 150, 140])
        self.bang_dv.setEditTriggers(self.bang_dv.EditTrigger.DoubleClicked | self.bang_dv.EditTrigger.EditKeyPressed)
        f.addWidget(self.bang_dv)
        nut_td, nut_a = Nut("Thêm trung đội", "phu", "them"), Nut("Thêm tiểu đội", "phu", "them")
        nut_td.clicked.connect(lambda: self.them_don_vi("trung_doi"))
        nut_a.clicked.connect(lambda: self.them_don_vi("tieu_doi"))
        nut_luu = Nut("Lưu", "chinh")
        nut_luu.clicked.connect(self.luu_don_vi)
        duoi = hang(nut_td, nut_a)
        duoi.addWidget(nut_luu)
        f.addLayout(duoi)
        return the

    def _phan_bao_cao(self) -> The:
        the = The()
        f = the.noi_dung
        f.addWidget(nhan("Nhập một lần, in trên mọi báo cáo.", phong(15), Mau.CHU_PHU))
        self.o_chuc_vu_ky, self.o_nguoi_ky = QLineEdit(), QLineEdit()
        self.o_dia_danh, self.o_noi_nhan = QLineEdit(), QLineEdit()
        self.o_dia_danh.setPlaceholderText("Ví dụ: Hà Nội. Để trống thì ghi tay trên bản in")
        f.addWidget(truong("Chức vụ người ký", self.o_chuc_vu_ky))
        f.addWidget(truong("Cấp bậc, họ tên người ký", self.o_nguoi_ky))
        f.addWidget(truong("Địa danh", self.o_dia_danh))
        f.addWidget(truong("Nơi nhận", self.o_noi_nhan, "Nhiều nơi nhận thì cách nhau bằng dấu chấm phẩy (;)"))
        nut = Nut("Lưu", "chinh")
        nut.clicked.connect(self.luu_bao_cao)
        f.addWidget(nut, 0, PHAI)
        return the

    def _phan_sao_luu(self) -> The:
        the = The()
        self.nhan_dl = nhan("", phong(15), Mau.CHU_PHU, True)
        the.noi_dung.addWidget(self.nhan_dl)
        nut = Nut("Sao lưu ngay", "chinh", "tai_ve")
        nut.clicked.connect(self.sao_luu)
        nut_mo = Nut("Mở thư mục dữ liệu", "phu", "thu_muc")
        nut_mo.clicked.connect(lambda: mo_file(thu_muc_du_lieu()))
        duoi = hang(nut_mo)
        duoi.addWidget(nut)
        the.noi_dung.addLayout(duoi)
        return the

    def _phan_mat_khau(self) -> The:
        the = The()
        self.nhan_tk = nhan("", phong(15, DAM))
        the.noi_dung.addWidget(self.nhan_tk)
        self.o_mk_cu, self.o_mk_moi = QLineEdit(), QLineEdit()
        for o, ten in ((self.o_mk_cu, "Mật khẩu hiện tại"), (self.o_mk_moi, "Mật khẩu mới (ít nhất 6 ký tự)")):
            o.setEchoMode(QLineEdit.EchoMode.Password)
            the.noi_dung.addWidget(truong(ten, o))
        nut = Nut("Đổi mật khẩu", "chinh")
        nut.clicked.connect(self.doi_mat_khau)
        the.noi_dung.addWidget(nut, 0, PHAI)
        return the

    def _phan_phan_mem(self) -> The:
        the = The()
        f = the.noi_dung
        self.o_am_thanh = QCheckBox("Bật âm thanh")
        self.o_am_thanh.setFont(phong(15, VUA))
        self.o_am_thanh.clicked.connect(self.doi_am_thanh)
        f.addWidget(self.o_am_thanh)
        f.addWidget(nhan(f"Phiên bản {__version__}", phong(15, VUA)))
        ban_quyen = "Đã kích hoạt cho máy này." if kich_hoat.can_key() else "Bản dùng thử, chưa cần key."
        f.addWidget(nhan(f"Bản quyền: {ban_quyen}", phong(15), Mau.CHU_PHU))
        return the

    def hien_phan(self, i: int):
        for j, t in enumerate(self.phan):
            t.setVisible(i == j)

    def lam_moi(self):
        dd = self.kho.dai_doi()
        self.o_ten_dd.setText(dd.get("ten", ""))
        self.o_ky_hieu_dd.setText(dd.get("ky_hieu", ""))
        self.o_cap_tren.setText(self.kho.doc("ten_cap_tren"))
        self._nap_don_vi()
        tt = the_thuc(self.kho)
        for khoa, o in (("chuc_vu_ky", self.o_chuc_vu_ky), ("nguoi_ky", self.o_nguoi_ky),
                        ("dia_danh", self.o_dia_danh), ("noi_nhan", self.o_noi_nhan)):
            o.setText(tt[khoa])
        self.o_am_thanh.setChecked(self.kho.doc("am_thanh", "1") == "1")
        ds = ds_sao_luu()
        lan_cuoi = (datetime.fromtimestamp(ds[-1].stat().st_mtime).strftime("%H:%M ngày %d/%m/%Y")
                    if ds else "chưa sao lưu lần nào")
        self.nhan_dl.setText(
            f"Lần sao lưu gần nhất: {lan_cuoi}.\nNên sao lưu cuối mỗi tuần. Khi chuyển sang máy khác, chép cả thư mục "
            f"dữ liệu:\n{thu_muc_du_lieu()}")
        nd = self.kho.nguoi_dung or {}
        self.nhan_tk.setText(f"{nd.get('ho_ten', '')}, tên đăng nhập: {nd.get('ten_dang_nhap', '')}")

    def _nap_don_vi(self):
        ds = self.kho.don_vi_con()
        self.bang_dv.setRowCount(len(ds))
        for r, d in enumerate(ds):
            self.bang_dv.setItem(r, 0, o_bang(d["ten"], Mau.CHU, phong(15, VUA), du_lieu=d["id"]))
            self.bang_dv.setItem(r, 1, o_bang(d["ky_hieu"]))
            it = o_bang(dm.CAP_DON_VI[d["cap"]], Mau.CHU_PHU)
            it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.bang_dv.setItem(r, 2, it)
        chieu_cao_vua(self.bang_dv)

    def _ghi_don_vi(self):
        dd = self.kho.dai_doi()
        self.kho.sua_don_vi(dd["id"], self.o_ten_dd.text().strip() or dd["ten"],
                            self.o_ky_hieu_dd.text().strip() or dd["ky_hieu"])
        self.kho.ghi("ten_cap_tren", self.o_cap_tren.text().strip())
        cu = {d["id"]: d for d in self.kho.don_vi_con()}
        for r in range(self.bang_dv.rowCount()):
            o_ten = self.bang_dv.item(r, 0)
            d = cu[o_ten.data(VAI_TRO_ID)]
            self.kho.sua_don_vi(d["id"], o_ten.text().strip() or d["ten"],
                                self.bang_dv.item(r, 1).text().strip() or d["ky_hieu"])

    def luu_don_vi(self):
        self._ghi_don_vi()
        self.lam_moi()
        self.cua_so.cap_nhat_don_vi()
        self.bao("Đã lưu thông tin đơn vị")

    def them_don_vi(self, cap: str):
        self._ghi_don_vi()  # giữ phần đang sửa dở trước khi nạp lại bảng
        self.kho.them_don_vi(cap)
        self._nap_don_vi()
        self.bao(f"Đã thêm {dm.CAP_DON_VI[cap].lower()} mới, bấm đúp vào tên để sửa")

    def luu_bao_cao(self):
        luu_the_thuc(self.kho, self.o_dia_danh.text(), self.o_chuc_vu_ky.text(), self.o_nguoi_ky.text(),
                     self.o_noi_nhan.text())
        self.lam_moi()
        self.bao("Đã lưu thông tin báo cáo")

    def sao_luu(self):
        thu_muc = thu_muc_du_lieu() / "sao-luu"
        dich = thu_muc / f"sao-luu-{datetime.now():%Y%m%d-%H%M%S}.db"
        try:
            thu_muc.mkdir(exist_ok=True)
            self.kho.sao_luu(dich)
        except (OSError, sqlite3.Error) as loi:
            logging.exception("Không sao lưu được")
            dich.unlink(missing_ok=True)
            thong_bao.bao(self.window(), "loi", "Không sao lưu được", f"Kiểm tra ổ đĩa còn chỗ trống rồi thử lại. ({loi})")
            return
        self.lam_moi()
        if thong_bao.bao(self.window(), "thanh_cong", "Đã sao lưu dữ liệu",
                         f"{dich.name}\nNên chép thêm một bản ra USB để phòng máy hỏng.", ("Đóng", "Mở thư mục")) == 1:
            mo_file(thu_muc)

    def doi_am_thanh(self, bat: bool):
        self.kho.ghi("am_thanh", "1" if bat else "0")
        am_thanh.dat_bat(bat)
        am_thanh.phat("thanh_cong")

    def doi_mat_khau(self):
        nd = self.kho.nguoi_dung or {}
        if not self.kho.dang_nhap(nd.get("ten_dang_nhap", ""), self.o_mk_cu.text()):
            self.bao("Mật khẩu hiện tại không đúng", True)
            return
        if len(self.o_mk_moi.text()) < 6:
            self.bao("Mật khẩu mới cần ít nhất 6 ký tự", True)
            return
        self.kho.tao_tai_khoan(nd["ten_dang_nhap"], self.o_mk_moi.text(), nd["ho_ten"], nd["cap_bac"], nd["chuc_vu"])
        self.o_mk_cu.clear()
        self.o_mk_moi.clear()
        self.bao("Đã đổi mật khẩu")
