"""Các mẫu báo cáo của đại đội gửi cấp trên.

Mỗi mẫu lập ra một ``VanBanBaoCao`` (xem ``mo_hinh.py``) từ dữ liệu trong ``Kho``. Số liệu quân số của một ngày
lấy từ **bản chốt** nếu ngày đó đã chốt, nếu chưa thì tính theo danh sách vắng mặt hiện tại.
"""

from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timedelta

from chedongaytuan.bao_cao.mo_hinh import (Bang, BieuDo, Doan, DongNhom, Muc, ThamSoBaoCao, VanBanBaoCao,
                                           so_vn, ti_le_vn)
from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.nghiep_vu import danh_muc as dm

LY_DO = list(dm.LY_DO_VANG)


def _ngay_trong(tu: date, den: date):
    d = tu
    while d <= den:
        yield d
        d += timedelta(days=1)


def _quan_so(kho: Kho, ngay: date) -> dict:
    """Số liệu quân số của ngày: bản chốt nếu có, nếu không thì tính theo dữ liệu hiện tại."""
    ban = kho.lay_chot(ngay)
    if ban:
        ban["da_chot"] = True
        return ban
    ban = kho.lap_ban_chot(ngay)
    ban["da_chot"] = False
    return ban


def _ti(a: int, b: int) -> float | None:
    return a / b if b else None


def _ds_ly_do(theo: dict) -> str:
    phan = [f"{dm.LY_DO_VANG[m].lower()} {theo[m]}" for m in LY_DO if theo.get(m)]
    return ", ".join(phan)


class MauBaoCao:
    ma = ""
    ten = ""
    mo_ta = ""
    ky_ho_tro: tuple[str, ...] = ("ngay", "tuan", "thang")

    def lap(self, kho: Kho, ts: ThamSoBaoCao) -> VanBanBaoCao:  # pragma: no cover - lớp trừu tượng
        raise NotImplementedError

    def _van_ban(self, kho: Kho, trich_yeu: str, ngang: bool = False) -> VanBanBaoCao:
        dd = kho.dai_doi()
        return VanBanBaoCao(self.ma, trich_yeu, kho.doc("ten_cap_tren"), dd.get("ten", ""), dd.get("ky_hieu", ""),
                            ngang=ngang)

    @staticmethod
    def _mo_dau(kho: Kho, ts: ThamSoBaoCao, noi_dung: str) -> Doan:
        dd = kho.dai_doi().get("ten", "Đại đội")
        return Doan(f"Thực hiện chế độ báo cáo theo quy định, {dd} báo cáo {noi_dung} {ts.mo_ta_ky()} như sau:")


# ================================================================================================ 01 quân số
class BaoCaoQuanSo(MauBaoCao):
    ma = "BC-01"
    ten = "Báo cáo quân số"
    mo_ta = ("Quân số theo đơn vị và lý do vắng, danh sách vắng mặt, nhận xét chế độ (kỳ ngày); diễn biến quân số từng ngày "
             "và biểu đồ tỷ lệ có mặt (kỳ tuần, tháng). Lấy số liệu đã chốt nếu có.")

    def lap(self, kho, ts):
        return self._ngay(kho, ts) if ts.ky == "ngay" else self._ky(kho, ts)

    # ---- kỳ ngày
    def _ngay(self, kho, ts):
        ngay = ts.ngay
        qs = _quan_so(kho, ngay)
        vb = self._van_ban(kho, f"Quân số ngày {ngay:%d/%m/%Y}", ngang=True)
        quan_nhan = {q["id"]: q for q in kho.danh_sach_quan_nhan()}
        theo_dt = Counter(q["doi_tuong"] for q in quan_nhan.values())
        vang_dt = Counter(quan_nhan[v["quan_nhan_id"]]["doi_tuong"] for v in qs["danh_sach_vang"]
                          if v["quan_nhan_id"] in quan_nhan)
        ti = _ti(qs["co_mat"], qs["tong"])
        vb.khoi += [
            self._mo_dau(kho, ts, "tình hình quân số"),
            Muc("I. TÌNH HÌNH QUÂN SỐ"),
            Doan(f"1. Tổng quân số: **{qs['tong']}** đồng chí ("
                 + ", ".join(f"{dm.DOI_TUONG_VIET_TAT[m]}: {theo_dt[m]}" for m in dm.DOI_TUONG if theo_dt[m]) + ")."),
            Doan(f"2. Có mặt: **{qs['co_mat']}** đồng chí, đạt **{ti_le_vn(ti)}** ("
                 + ", ".join(f"{dm.DOI_TUONG_VIET_TAT[m]}: {theo_dt[m] - vang_dt[m]}" for m in dm.DOI_TUONG
                             if theo_dt[m]) + ")."),
            Doan(f"3. Vắng mặt: **{qs['vang']}** đồng chí"
                 + (f", trong đó: {_ds_ly_do(qs['theo_ly_do'])}." if qs["vang"] else ".")),
        ]
        hang = []
        for i, d in enumerate(qs["don_vi"], 1):
            hang.append([i, f"{d['ten']} ({d['ky_hieu']})", d["tong"], d["co_mat"], d["vang"],
                         *[d["theo_ly_do"].get(m, 0) or "" for m in LY_DO], _ti(d["co_mat"], d["tong"])])
        tong = ["", "Cộng", qs["tong"], qs["co_mat"], qs["vang"],
                *[qs["theo_ly_do"].get(m, 0) or "" for m in LY_DO], ti]
        vb.khoi.append(Bang(
            ["TT", "Đơn vị", "Quân số", "Có mặt", "Cộng", *[dm.LY_DO_VANG[m] for m in LY_DO], "Tỷ lệ có mặt"],
            hang, ["stt", "chu", "so", "so", "so", *["so"] * len(LY_DO), "ti_le"], tong,
            nhom_cot=[("", 1), ("", 1), ("", 1), ("", 1), ("Vắng mặt", 1 + len(LY_DO)), ("", 1)],
            do_rong=[4, 26, 8, 8, 7, *[8] * len(LY_DO), 9],
            chu_thich=(f"Số liệu đã chốt lúc {datetime.fromisoformat(qs['chot_luc']):%H:%M ngày %d/%m/%Y}."
                       if qs["da_chot"] else "Số liệu tính theo danh sách vắng mặt hiện tại (chưa chốt quân số).")))

        vb.khoi.append(Muc("II. DANH SÁCH QUÂN NHÂN VẮNG MẶT"))
        don_vi = {d["don_vi_id"]: d for d in qs["don_vi"]}
        if qs["danh_sach_vang"]:
            hang_v = []
            for i, v in enumerate(qs["danh_sach_vang"], 1):
                dv = don_vi.get(v["don_vi_id"], {}).get("ky_hieu", "")
                den = date.fromisoformat(v["den_ngay"]).strftime("%d/%m/%Y") if v["den_ngay"] else "Chưa rõ"
                hang_v.append([i, v["ho_ten"], v["cap_bac"], v["chuc_vu"], dm.ky_hieu_day_du(dv, v.get("tieu_doi")),
                               dm.LY_DO_VANG.get(v["ly_do"], v["ly_do"]),
                               date.fromisoformat(v["tu_ngay"]).strftime("%d/%m/%Y"), den, v.get("ghi_chu") or ""])
            vb.khoi.append(Bang(["TT", "Họ và tên", "Cấp bậc", "Chức vụ", "Đơn vị", "Lý do", "Từ ngày", "Đến ngày",
                                 "Ghi chú"], hang_v,
                                ["stt", "chu", "chu", "so", "so", "chu", "ngay", "ngay", "chu"],
                                do_rong=[4, 24, 11, 8, 9, 13, 11, 11, 15]))
        else:
            vb.khoi.append(Doan("Không có quân nhân vắng mặt."))
        vb.khoi.append(Muc("III. DUY TRÌ CHẾ ĐỘ TRONG NGÀY"))
        nx = kho.lay_nhan_xet(ngay)
        if nx:
            vb.khoi.append(Doan(f"Đánh giá chung: **{dm.ten_danh_gia(nx).lower()}**."))
            if nx["noi_dung"]:
                vb.khoi.append(Doan(f"Nhận xét: {nx['noi_dung']}"))
        else:
            vb.khoi.append(Doan("Chưa ghi nhận xét."))
        return vb

    # ---- kỳ tuần, tháng
    def _ky(self, kho, ts):
        tu, den = ts.khoang()
        vb = self._van_ban(kho, f"Quân số {ts.mo_ta_ky()}", ngang=True)
        hang, nhan, ti_ds = [], [], []
        hom_nay = date.today()
        so_chot = 0
        for i, d in enumerate(_ngay_trong(tu, min(den, max(hom_nay, tu))), 1):
            qs = _quan_so(kho, d)
            so_chot += qs["da_chot"]
            t = _ti(qs["co_mat"], qs["tong"])
            hang.append([i, f"{dm.THU[d.weekday()]} {d:%d/%m}", qs["tong"], qs["co_mat"], qs["vang"],
                         *[qs["theo_ly_do"].get(m, 0) or "" for m in LY_DO], t,
                         "Đã chốt" if qs["da_chot"] else "Chưa chốt"])
            nhan.append(f"{d:%d/%m}")
            ti_ds.append(t or 0)
        co_mat = [h[3] for h in hang]
        tb = sum(co_mat) / len(co_mat) if co_mat else 0
        i_max = max(range(len(hang)), key=lambda i: ti_ds[i]) if hang else 0
        i_min = min(range(len(hang)), key=lambda i: ti_ds[i]) if hang else 0
        vb.khoi += [
            self._mo_dau(kho, ts, "tình hình quân số"),
            Muc("I. TỔNG HỢP CHUNG"),
            Doan(f"1. Số ngày báo cáo: **{len(hang)}** ngày, trong đó đã chốt quân số **{so_chot}** ngày."),
            Doan(f"2. Quân số có mặt bình quân: **{so_vn(tb)}** đồng chí/ngày, tỷ lệ bình quân **{ti_le_vn(sum(ti_ds) / len(ti_ds) if ti_ds else None)}**."),
        ]
        if hang:
            vb.khoi.append(Doan(f"3. Ngày có mặt cao nhất: {hang[i_max][1]} ({ti_le_vn(ti_ds[i_max])}); "
                                f"thấp nhất: {hang[i_min][1]} ({ti_le_vn(ti_ds[i_min])})."))
        vb.khoi += [
            Muc("II. DIỄN BIẾN QUÂN SỐ TỪNG NGÀY"),
            Bang(["TT", "Ngày", "Quân số", "Có mặt", "Cộng", *[dm.LY_DO_VANG[m] for m in LY_DO], "Tỷ lệ có mặt",
                  "Tình trạng"], hang, ["stt", "chu", "so", "so", "so", *["so"] * len(LY_DO), "ti_le", "chu"],
                 nhom_cot=[("", 1), ("", 1), ("", 1), ("", 1), ("Vắng mặt", 1 + len(LY_DO)), ("", 1), ("", 1)],
                 do_rong=[4, 13, 8, 8, 7, *[8] * len(LY_DO), 9, 10]),
            BieuDo("Tỷ lệ có mặt theo ngày", nhan, ti_ds, "%", "Tỷ lệ có mặt"),
        ]
        # các trường hợp vắng trong kỳ
        vb.khoi.append(Muc("III. CÁC TRƯỜNG HỢP VẮNG MẶT TRONG KỲ"))
        ds = [v for v in kho.danh_sach_vang()
              if v["tu_ngay"] <= den.isoformat() and (not v["den_ngay"] or v["den_ngay"] >= tu.isoformat())]
        if ds:
            theo = Counter(v["ly_do"] for v in ds)
            vb.khoi.append(Doan(f"Tổng số **{len(ds)}** lượt vắng mặt: {_ds_ly_do(theo)}."))
            vb.khoi.append(Bang(["TT", "Họ và tên", "Cấp bậc", "Đơn vị", "Lý do", "Từ ngày", "Đến ngày", "Ghi chú"],
                                [[i, v["ho_ten"], v["cap_bac"], dm.ky_hieu_day_du(v["ky_hieu_don_vi"], v.get("tieu_doi")),
                                  dm.LY_DO_VANG.get(v["ly_do"], v["ly_do"]),
                                  date.fromisoformat(v["tu_ngay"]).strftime("%d/%m/%Y"),
                                  date.fromisoformat(v["den_ngay"]).strftime("%d/%m/%Y") if v["den_ngay"] else "Chưa rõ",
                                  v.get("ghi_chu") or ""] for i, v in enumerate(ds, 1)],
                                ["stt", "chu", "chu", "so", "chu", "ngay", "ngay", "chu"],
                                do_rong=[4, 24, 11, 9, 13, 11, 11, 17]))
        else:
            vb.khoi.append(Doan("Không có trường hợp vắng mặt."))
        return vb


# ================================================================================================ 02 tổng hợp
class BaoCaoTongHop(MauBaoCao):
    ma = "BC-02"
    ten = "Báo cáo tổng hợp tuần / tháng"
    mo_ta = "Quân số và duy trì chế độ trong tuần, tháng: tổng hợp và kết quả từng ngày."
    ky_ho_tro = ("tuan", "thang")

    def lap(self, kho, ts):
        tu, den = ts.khoang()
        vb = self._van_ban(kho, f"Kết quả duy trì quân số và chế độ {ts.mo_ta_ky()}")
        quan_nhan = kho.danh_sach_quan_nhan()
        theo_dt = Counter(q["doi_tuong"] for q in quan_nhan)
        dd = kho.dai_doi().get("ten", "Đại đội")
        ngay_ds = list(_ngay_trong(tu, min(den, max(date.today(), tu))))
        qs = [_quan_so(kho, d) for d in ngay_ds]
        ti_qs = [_ti(q["co_mat"], q["tong"]) or 0 for q in qs]
        tb = sum(ti_qs) / len(ti_qs)
        vang_ly_do: Counter = Counter()
        for q in qs:
            vang_ly_do.update(q["theo_ly_do"])
        nhan_xet = kho.ds_nhan_xet(ngay_ds[0], ngay_ds[-1])
        dem = Counter(nx["danh_gia"] for nx in nhan_xet.values())
        chua_danh_gia = len(ngay_ds) - dem["tot"] - dem["co_ton_tai"]

        hang = []
        for d, q, t in zip(ngay_ds, qs, ti_qs):
            nx = nhan_xet.get(d.isoformat())
            hang.append([f"{dm.THU[d.weekday()]} {d:%d/%m}", q["tong"], q["co_mat"], q["vang"], t,
                         dm.ten_danh_gia(nx), nx["noi_dung"] if nx else ""])
        vb.khoi += [
            Doan(f"Thực hiện chế độ báo cáo theo quy định, {dd} báo cáo kết quả duy trì quân số và thực hiện "
                 f"chế độ {ts.mo_ta_ky()} như sau:"),
            Muc("I. QUÂN SỐ"),
            Doan(f"Tổng quân số **{len(quan_nhan)}** đồng chí ("
                 + ", ".join(f"{dm.DOI_TUONG_VIET_TAT[m]}: {theo_dt[m]}" for m in dm.DOI_TUONG if theo_dt[m]) + ")."),
            Doan(f"Tỷ lệ có mặt bình quân **{ti_le_vn(tb)}**; tổng số lượt vắng theo ngày: "
                 + (_ds_ly_do(vang_ly_do) or "không có") + f". Số ngày đã chốt quân số: "
                 f"{sum(q['da_chot'] for q in qs)}/{len(qs)} ngày."),
            BieuDo("Tỷ lệ có mặt theo ngày", [f"{d:%d/%m}" for d in ngay_ds], ti_qs, "%", "Có mặt"),
            Muc("II. DUY TRÌ CHẾ ĐỘ"),
            Doan(f"Trong {len(ngay_ds)} ngày: **{dem['tot']}** ngày tốt, **{dem['co_ton_tai']}** ngày có tồn tại, "
                 f"{chua_danh_gia} ngày chưa đánh giá."),
            Muc("III. KẾT QUẢ TỪNG NGÀY"),
            Bang(["Ngày", "Quân số", "Có mặt", "Vắng", "Tỷ lệ có mặt", "Chế độ", "Nhận xét"], hang,
                 ["chu", "so", "so", "so", "ti_le", "chu", "chu"], do_rong=[17, 9, 9, 8, 11, 13, 33]),
        ]
        return vb


# ================================================================================================ 03 danh sách
class DanhSachQuanNhan(MauBaoCao):
    ma = "BC-03"
    ten = "Danh sách trích ngang quân nhân"
    mo_ta = "Danh sách quân nhân đang công tác, chia nhóm theo đơn vị: cấp bậc, chức vụ, ngày sinh, nhập ngũ, quê quán."
    ky_ho_tro = ("ngay",)

    def lap(self, kho, ts):
        def ngay(s):
            return date.fromisoformat(s).strftime("%d/%m/%Y") if s else ""
        vb = self._van_ban(kho, f"Danh sách trích ngang quân nhân (tính đến ngày {ts.ngay:%d/%m/%Y})", ngang=True)
        ds = kho.danh_sach_quan_nhan()
        hang = []
        stt = 0
        for dv in kho.don_vi_con():
            cua = [q for q in ds if q["don_vi_id"] == dv["id"]]
            if not cua:
                continue
            hang.append(DongNhom(f"{dv['ten']} ({dv['ky_hieu']}) – {len(cua)} đồng chí"))
            for q in cua:
                stt += 1
                hang.append([stt, q["ho_ten"], q["cap_bac"], q["chuc_vu"],
                             dm.ky_hieu_day_du(q["ky_hieu_don_vi"], q["tieu_doi"]),
                             dm.DOI_TUONG_VIET_TAT.get(q["doi_tuong"], ""), ngay(q["ngay_sinh"]),
                             ngay(q["ngay_nhap_ngu"])[3:], q["que_quan"] or "", "x" if q["dang_vien"] else ""])
        vb.khoi += [
            Doan(f"Tổng số: **{len(ds)}** đồng chí.", thut_dau=False),
            Bang(["TT", "Họ và tên", "Cấp bậc", "Chức vụ", "Đơn vị", "Đối tượng", "Ngày sinh", "Nhập ngũ",
                  "Quê quán", "Đảng viên"], hang,
                 ["stt", "chu", "chu", "so", "so", "so", "ngay", "ngay", "chu", "so"],
                 do_rong=[4, 22, 11, 7, 9, 8, 11, 9, 13, 7]),
        ]
        return vb


# ================================================================================================ 04 cơ cấu
class ThongKeCoCau(MauBaoCao):
    ma = "BC-04"
    ten = "Thống kê cơ cấu, chất lượng quân nhân"
    mo_ta = "Quân nhân theo đơn vị: đối tượng (SQ, QNCN, HSQ-BS), đảng viên, cấp bậc; biểu đồ cơ cấu cấp bậc."
    ky_ho_tro = ("ngay",)

    def lap(self, kho, ts):
        vb = self._van_ban(kho, f"Thống kê cơ cấu, chất lượng quân nhân (tính đến ngày {ts.ngay:%d/%m/%Y})", ngang=True)
        ds = kho.danh_sach_quan_nhan()
        don_vi = kho.don_vi_con()
        dt = [m for m in dm.DOI_TUONG if any(q["doi_tuong"] == m for q in ds)]
        hang = []
        for i, dv in enumerate(don_vi, 1):
            cua = [q for q in ds if q["don_vi_id"] == dv["id"]]
            dang = sum(q["dang_vien"] for q in cua)
            hang.append([i, f"{dv['ten']} ({dv['ky_hieu']})", len(cua),
                         *[sum(q["doi_tuong"] == m for q in cua) or "" for m in dt], dang or "", _ti(dang, len(cua))])
        dang = sum(q["dang_vien"] for q in ds)
        tong = ["", "Cộng", len(ds), *[sum(q["doi_tuong"] == m for q in ds) for m in dt], dang, _ti(dang, len(ds))]
        cb = [c for c in dm.CAP_BAC if any(q["cap_bac"] == c for q in ds)]
        dem_cb = Counter(q["cap_bac"] for q in ds)
        hang_cb = [[i, c, *[sum(1 for q in ds if q["cap_bac"] == c and q["don_vi_id"] == dv["id"]) or ""
                            for dv in don_vi], dem_cb[c]] for i, c in enumerate(reversed(cb), 1)]
        vb.khoi += [
            Muc("I. CƠ CẤU THEO ĐỐI TƯỢNG VÀ ĐẢNG VIÊN"),
            Bang(["TT", "Đơn vị", "Tổng số", *[dm.DOI_TUONG_VIET_TAT[m] for m in dt], "Số lượng", "Tỷ lệ"], hang,
                 ["stt", "chu", "so", *["so"] * len(dt), "so", "phan_tram"], tong,
                 nhom_cot=[("", 1), ("", 1), ("", 1), ("Đối tượng", len(dt)), ("Đảng viên", 2)],
                 do_rong=[5, 34, 10, *[10] * len(dt), 10, 10]),
            Muc("II. CƠ CẤU THEO CẤP BẬC"),
            Bang(["TT", "Cấp bậc", *[dv["ky_hieu"] for dv in don_vi], "Cộng"], hang_cb,
                 ["stt", "chu", *["so"] * len(don_vi), "so"], do_rong=[5, 20, *[9] * len(don_vi), 9]),
            BieuDo("Số quân nhân theo cấp bậc", list(reversed(cb)), [dem_cb[c] for c in reversed(cb)], "người",
                   "Số quân nhân"),
        ]
        return vb


DANH_SACH: list[MauBaoCao] = [BaoCaoQuanSo(), BaoCaoTongHop(), DanhSachQuanNhan(), ThongKeCoCau()]
