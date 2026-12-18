"""Báo cáo gửi cấp trên. Mỗi mẫu báo cáo lập ra một ``BangBaoCao`` trung gian,
sau đó được kết xuất ra Excel (``excel.py``) hoặc Word (``word.py``).

Các mẫu dưới đây là biểu mẫu TẠM THỜI. Khi có biểu mẫu thống nhất, thêm lớp ``MauBaoCao`` mới
(hoặc bộ điền vào file mẫu .xlsx / .docx) và đăng ký vào ``DANH_SACH``.
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass, field
from datetime import date, timedelta

from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.nghiep_vu import danh_muc as dm
from chedongaytuan.nghiep_vu.thong_ke import ti_le_hoan_thanh, tinh_quan_so

KY = {"ngay": "Ngày", "tuan": "Tuần", "thang": "Tháng"}


@dataclass
class ThamSoBaoCao:
    ky: str = "ngay"  # ngay | tuan | thang
    ngay: date = field(default_factory=date.today)
    nguoi_lap: str = ""
    chuc_vu_ky: str = "ĐẠI ĐỘI TRƯỞNG"
    nguoi_ky: str = ""

    def khoang(self) -> tuple[date, date]:
        if self.ky == "tuan":
            dau = self.ngay - timedelta(days=self.ngay.weekday())
            return dau, dau + timedelta(days=6)
        if self.ky == "thang":
            return self.ngay.replace(day=1), self.ngay.replace(day=monthrange(self.ngay.year, self.ngay.month)[1])
        return self.ngay, self.ngay

    def mo_ta_ky(self) -> str:
        tu, den = self.khoang()
        if self.ky == "ngay":
            return f"Ngày {tu:%d/%m/%Y}"
        if self.ky == "tuan":
            return f"Tuần {tu.isocalendar()[1]} (từ {tu:%d/%m} đến {den:%d/%m/%Y})"
        return f"Tháng {tu:%m/%Y}"


@dataclass
class BangBaoCao:
    tieu_de: str
    phu_de: str
    cot: list[str]
    hang: list[list]
    hang_tong: list | None = None
    ghi_chu: list[str] = field(default_factory=list)
    don_vi: str = ""
    cap_tren: str = ""


def _ngay_trong(tu: date, den: date):
    d = tu
    while d <= den:
        yield d
        d += timedelta(days=1)


class MauBaoCao:
    ma = ""
    ten = ""
    mo_ta = ""
    ky_ho_tro: tuple[str, ...] = ("ngay", "tuan", "thang")

    def lap(self, kho: Kho, ts: ThamSoBaoCao) -> BangBaoCao:  # pragma: no cover - lớp trừu tượng
        raise NotImplementedError

    def _bang(self, kho: Kho, ts: ThamSoBaoCao, tieu_de: str, cot, hang, hang_tong=None, ghi_chu=None) -> BangBaoCao:
        dd = kho.dai_doi()
        return BangBaoCao(tieu_de, ts.mo_ta_ky(), list(cot), hang, hang_tong, ghi_chu or [],
                          dd.get("ten", ""), kho.doc("ten_cap_tren"))


class BaoCaoQuanSo(MauBaoCao):
    ma = "BC-01"
    ten = "Báo cáo quân số"
    mo_ta = "Tổng quân số, có mặt, vắng mặt theo lý do – theo đơn vị (kỳ ngày) hoặc theo ngày (kỳ tuần, tháng)."

    def lap(self, kho, ts):
        tu, den = ts.khoang()
        quan_nhan = kho.danh_sach_quan_nhan()
        vang = kho.danh_sach_vang()
        ly_do = list(dm.LY_DO_VANG)
        cot_ly_do = [dm.LY_DO_VANG[m] for m in ly_do]
        if ts.ky == "ngay":
            tong, theo = tinh_quan_so(quan_nhan, vang, tu)
            hang = []
            for dv in kho.don_vi_con():
                qs = theo.get(dv["id"])
                if qs is None:
                    hang.append([dv["ten"], 0, 0, 0, *[0] * len(ly_do), ""])
                    continue
                hang.append([dv["ten"], qs.tong, qs.co_mat, qs.vang, *[qs.theo_ly_do[m] for m in ly_do],
                             f"{qs.ti_le:.1%}"])
            hang_tong = ["Cộng", tong.tong, tong.co_mat, tong.vang, *[tong.theo_ly_do[m] for m in ly_do],
                         f"{tong.ti_le:.1%}"]
            cot = ["Đơn vị", "Tổng", "Có mặt", "Vắng", *cot_ly_do, "Tỷ lệ có mặt"]
            ghi_chu = [f"{v['ho_ten']} ({dm.ky_hieu_day_du(v['ky_hieu_don_vi'], v.get('tieu_doi'))}) – {dm.nhan(dm.LY_DO_VANG, v['ly_do'])}"
                       for v in kho.danh_sach_vang(tu)]
            return self._bang(kho, ts, "BÁO CÁO QUÂN SỐ", cot, hang, hang_tong,
                              ["Danh sách vắng mặt: " + ("; ".join(ghi_chu) if ghi_chu else "không")])
        hang = []
        for d in _ngay_trong(tu, den):
            tong, _ = tinh_quan_so(quan_nhan, vang, d)
            hang.append([f"{dm.THU[d.weekday()]} {d:%d/%m}", tong.tong, tong.co_mat, tong.vang,
                         *[tong.theo_ly_do[m] for m in ly_do], f"{tong.ti_le:.1%}"])
        cot = ["Ngày", "Tổng", "Có mặt", "Vắng", *cot_ly_do, "Tỷ lệ có mặt"]
        return self._bang(kho, ts, "BÁO CÁO QUÂN SỐ", cot, hang)


class BaoCaoCheDoNgay(MauBaoCao):
    ma = "BC-02"
    ten = "Kết quả thực hiện chế độ ngày"
    mo_ta = "11 chế độ trong ngày: trạng thái từng trung đội (kỳ ngày) hoặc số lần hoàn thành / đã đánh giá (kỳ tuần, tháng)."

    def lap(self, kho, ts):
        tu, den = ts.khoang()
        don_vi = kho.don_vi_con()
        ket_qua = kho.ket_qua(tu, den)
        hang = []
        khac_phuc: list[str] = []
        khong_th: list[str] = []
        for i, cd in enumerate(kho.danh_sach_che_do("ngay"), 1):
            gio = "; ".join(f"{k['bat_dau']}–{k['ket_thuc']}" for k in cd["khung_gio"])
            if not cd["dai_doi_thuc_hien"]:
                hang.append([i, cd["ten"] + " (*)", gio, *["–"] * len(don_vi), "–"])
                khong_th.append(f"(*) {cd['ten']}: {cd['chu_thich'] or 'đại đội không thực hiện'}")
                continue
            o = []
            tat_ca: list[str] = []
            for dv in don_vi:
                tt = [ket_qua.get((d.isoformat(), cd["id"], dv["id"]), {}).get("trang_thai", "chua_cap_nhat")
                      for d in _ngay_trong(tu, den)]
                tat_ca += tt
                if ts.ky == "ngay":
                    o.append(dm.TRANG_THAI_THUC_HIEN[tt[0]])
                else:
                    ht, dg = ti_le_hoan_thanh(tt)
                    o.append(f"{ht}/{dg}")
                for d in _ngay_trong(tu, den):
                    kq = ket_qua.get((d.isoformat(), cd["id"], dv["id"]))
                    if kq and kq.get("noi_dung_khac_phuc"):
                        khac_phuc.append(f"{d:%d/%m} – {cd['ten']} – {dv['ten']}: {kq['noi_dung_khac_phuc']}")
            ht, dg = ti_le_hoan_thanh(tat_ca)
            hang.append([i, cd["ten"], gio, *o, f"{ht / dg:.0%}" if dg else "–"])
        cot = ["TT", "Chế độ", "Thời gian", *[dv["ten"] for dv in don_vi], "Tỷ lệ HT"]
        return self._bang(kho, ts, "KẾT QUẢ THỰC HIỆN CHẾ ĐỘ TRONG NGÀY", cot, hang,
                          ghi_chu=khong_th + ["Nội dung cần khắc phục: " + ("; ".join(khac_phuc[:30]) if khac_phuc else "không")])


class BaoCaoCheDoTuan(MauBaoCao):
    ma = "BC-03"
    ten = "Kết quả thực hiện chế độ tuần"
    mo_ta = "3 chế độ trong tuần: kết quả của từng đơn vị trong các tuần thuộc kỳ báo cáo."
    ky_ho_tro = ("tuan", "thang")

    def lap(self, kho, ts):
        tu, den = ts.khoang()
        don_vi = kho.don_vi_con()
        ket_qua = kho.ket_qua(tu - timedelta(days=6), den + timedelta(days=6))
        hang = []
        dau = tu - timedelta(days=tu.weekday())
        while dau <= den:
            for cd in kho.danh_sach_che_do("tuan"):
                ngay = dau + timedelta(days=cd["thu"] or 0)
                o = [dm.TRANG_THAI_THUC_HIEN[ket_qua.get((ngay.isoformat(), cd["id"], dv["id"]), {})
                                             .get("trang_thai", "chua_cap_nhat")] for dv in don_vi]
                hang.append([f"Tuần {dau.isocalendar()[1]}", cd["ten"], f"{dm.THU[ngay.weekday()]} {ngay:%d/%m}", *o])
            dau += timedelta(days=7)
        cot = ["Tuần", "Chế độ", "Ngày thực hiện", *[dv["ten"] for dv in don_vi]]
        return self._bang(kho, ts, "KẾT QUẢ THỰC HIỆN CHẾ ĐỘ TRONG TUẦN", cot, hang)


class DanhSachQuanNhan(MauBaoCao):
    ma = "BC-04"
    ten = "Danh sách quân nhân"
    mo_ta = "Danh sách trích ngang quân nhân đang công tác, sắp theo đơn vị."
    ky_ho_tro = ("ngay",)

    def lap(self, kho, ts):
        def ngay(s):
            return date.fromisoformat(s).strftime("%d/%m/%Y") if s else ""
        hang = [[i, q["ho_ten"], q["cap_bac"], q["chuc_vu"], q["ten_don_vi"], ngay(q["ngay_sinh"]),
                 ngay(q["ngay_nhap_ngu"]), q["que_quan"] or "", "x" if q["dang_vien"] else ""]
                for i, q in enumerate(kho.danh_sach_quan_nhan(), 1)]
        cot = ["TT", "Họ và tên", "Cấp bậc", "Chức vụ", "Đơn vị", "Ngày sinh", "Nhập ngũ", "Quê quán", "Đảng viên"]
        return self._bang(kho, ts, "DANH SÁCH QUÂN NHÂN", cot, hang)


DANH_SACH: list[MauBaoCao] = [BaoCaoQuanSo(), BaoCaoCheDoNgay(), BaoCaoCheDoTuan(), DanhSachQuanNhan()]
