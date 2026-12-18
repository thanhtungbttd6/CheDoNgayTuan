"""Các mẫu báo cáo của đại đội gửi cấp trên.

Mỗi mẫu lập ra một ``VanBanBaoCao`` (xem ``mo_hinh.py``) từ dữ liệu trong ``Kho``. Số liệu quân số của một ngày
lấy từ **bản chốt** nếu ngày đó đã chốt, nếu chưa thì tính theo danh sách vắng mặt hiện tại.
"""

from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timedelta

from chedongaytuan.bao_cao.mo_hinh import (KY_HIEU_TT, Bang, BieuDo, Doan, DongNhom, Muc, ThamSoBaoCao,
                                           VanBanBaoCao, so_vn, ti_le_vn)
from chedongaytuan.du_lieu.kho import Kho
from chedongaytuan.nghiep_vu import danh_muc as dm
from chedongaytuan.nghiep_vu.che_do_mac_dinh import MUA
from chedongaytuan.nghiep_vu.thong_ke import ti_le_hoan_thanh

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
    mo_ta = ("Quân số theo đơn vị và lý do vắng, danh sách quân nhân vắng mặt (kỳ ngày); diễn biến quân số từng ngày "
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
        vb.khoi += [Muc("III. ĐỀ XUẤT, KIẾN NGHỊ"), Doan("Không.")]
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


# ================================================================================================ 02 chế độ ngày
class BaoCaoCheDoNgay(MauBaoCao):
    ma = "BC-02"
    ten = "Kết quả duy trì chế độ ngày"
    mo_ta = ("11 chế độ trong ngày: kết quả từng đơn vị (kỳ ngày) hoặc tỷ lệ hoàn thành (kỳ tuần, tháng); "
             "biểu đồ theo đơn vị, tồn tại cần khắc phục.")

    def lap(self, kho, ts):
        tu, den = ts.khoang()
        don_vi = kho.don_vi_con()
        ket_qua = kho.ket_qua(tu, den)
        che_do = kho.danh_sach_che_do("ngay")
        vb = self._van_ban(kho, f"Kết quả duy trì chế độ trong ngày {ts.mo_ta_ky().removeprefix('ngày ')}" if ts.ky == "ngay" else f"Kết quả duy trì chế độ trong ngày {ts.mo_ta_ky()}", ngang=True)
        ngay_ds = list(_ngay_trong(tu, den))
        hang, khac_phuc, khong_th = [], [], []
        theo_dv: dict[int, list[str]] = {dv["id"]: [] for dv in don_vi}
        theo_cd: dict[str, tuple[int, int]] = {}
        tat_ca: list[str] = []
        for i, cd in enumerate(che_do, 1):
            gio = "; ".join(f"{k['bat_dau']}–{k['ket_thuc']}" for k in cd["khung_gio"])
            if not cd["dai_doi_thuc_hien"]:
                hang.append([i, f"{cd['ten']} (*)", gio,
                             *(["khong_ap_dung"] * len(don_vi) if ts.ky == "ngay" else [None] * len(don_vi)), None])
                khong_th.append(f"(*) {cd['ten']}: {cd['chu_thich'] or 'đại đội không thực hiện'}")
                continue
            o, cua_cd = [], []
            for dv in don_vi:
                tt = [ket_qua.get((d.isoformat(), cd["id"], dv["id"]), {}).get("trang_thai", "chua_cap_nhat")
                      for d in ngay_ds]
                cua_cd += tt
                theo_dv[dv["id"]] += tt
                if ts.ky == "ngay":
                    o.append(tt[0])
                else:
                    ht, dg = ti_le_hoan_thanh(tt)
                    o.append(_ti(ht, dg))
                for d in ngay_ds:
                    kq = ket_qua.get((d.isoformat(), cd["id"], dv["id"]))
                    if kq and kq.get("noi_dung_khac_phuc"):
                        khac_phuc.append([d.strftime("%d/%m"), cd["ten"], dv["ky_hieu"],
                                          dm.TRANG_THAI_THUC_HIEN[kq["trang_thai"]], kq["noi_dung_khac_phuc"]])
            tat_ca += cua_cd
            ht, dg = ti_le_hoan_thanh(cua_cd)
            theo_cd[cd["ten"]] = (ht, dg)
            hang.append([i, cd["ten"], gio, *o, _ti(ht, dg)])
        ht, dg = ti_le_hoan_thanh(tat_ca)
        dem = Counter(tat_ca)
        kieu_o = "trang_thai" if ts.ky == "ngay" else "ti_le"
        vb.khoi += [
            self._mo_dau(kho, ts, "kết quả duy trì 11 chế độ trong ngày"),
            Muc("I. KẾT QUẢ CHUNG"),
            Doan(f"Thời gian biểu áp dụng: **{MUA[kho.mua_hien_tai()].lower()}**. Tổng số lượt đánh giá: **{dg}**; "
                 f"hoàn thành **{dem['hoan_thanh']}**, chưa hoàn thành **{dem['chua_hoan_thanh']}**, "
                 f"không thực hiện **{dem['khong_thuc_hien']}**; chưa cập nhật {dem['chua_cap_nhat']} lượt."),
            Doan(f"Tỷ lệ hoàn thành chung: **{ti_le_vn(_ti(ht, dg))}**."),
            Muc("II. KẾT QUẢ THEO TỪNG CHẾ ĐỘ"),
            Bang(["TT", "Chế độ", "Thời gian", *[dv["ky_hieu"] for dv in don_vi], "Tỷ lệ HT"], hang,
                 ["stt", "chu", "chu", *[kieu_o] * len(don_vi), "ti_le"],
                 do_rong=[4, 22, 20, *[7] * len(don_vi), 8],
                 chu_thich=("HT: hoàn thành; CHT: chưa hoàn thành; KTH: không thực hiện; –: chưa cập nhật; "
                            "×: đại đội không thực hiện." if ts.ky == "ngay"
                            else "Số trong ô: tỷ lệ lượt hoàn thành / lượt đã đánh giá của đơn vị trong kỳ.")),
        ]
        for g in khong_th:
            vb.khoi.append(Doan(g, thut_dau=False, nghieng=True))
        # theo đơn vị
        ti_dv = []
        for dv in don_vi:
            h, g = ti_le_hoan_thanh(theo_dv[dv["id"]])
            ti_dv.append((dv, h, g, _ti(h, g)))
        vb.khoi += [
            Muc("III. KẾT QUẢ THEO ĐƠN VỊ"),
            Bang(["TT", "Đơn vị", "Lượt đánh giá", "Hoàn thành", "Chưa hoàn thành", "Không thực hiện", "Tỷ lệ HT"],
                 [[i, f"{dv['ten']} ({dv['ky_hieu']})", g, h,
                   Counter(theo_dv[dv["id"]])["chua_hoan_thanh"], Counter(theo_dv[dv["id"]])["khong_thuc_hien"], t]
                  for i, (dv, h, g, t) in enumerate(ti_dv, 1)],
                 ["stt", "chu", "so", "so", "so", "so", "ti_le"], do_rong=[4, 30, 11, 11, 12, 12, 10]),
        ]
        if any(t is not None for *_, t in ti_dv):
            vb.khoi.append(BieuDo("Tỷ lệ hoàn thành chế độ theo đơn vị", [dv["ky_hieu"] for dv, *_ in ti_dv],
                                  [t or 0 for *_, t in ti_dv], "%", "Tỷ lệ hoàn thành"))
        co_so = [x for x in ti_dv if x[3] is not None]
        if co_so:
            tot = max(co_so, key=lambda x: x[3])
            kem = min(co_so, key=lambda x: x[3])
            vb.khoi.append(Doan(f"Đơn vị duy trì tốt nhất: **{tot[0]['ten']}** ({ti_le_vn(tot[3])}); "
                                f"đơn vị cần cố gắng: **{kem[0]['ten']}** ({ti_le_vn(kem[3])})."))
        vb.khoi.append(Muc("IV. TỒN TẠI, NỘI DUNG CẦN KHẮC PHỤC"))
        if khac_phuc:
            vb.khoi.append(Bang(["Ngày", "Chế độ", "Đơn vị", "Kết quả", "Nội dung cần khắc phục"], khac_phuc[:60],
                                ["ngay", "chu", "so", "chu", "chu"], do_rong=[8, 22, 9, 14, 47]))
        else:
            vb.khoi.append(Doan("Không có."))
        return vb


# ================================================================================================ 03 chế độ tuần
class BaoCaoCheDoTuan(MauBaoCao):
    ma = "BC-03"
    ten = "Kết quả duy trì chế độ tuần"
    mo_ta = "3 chế độ trong tuần (chào cờ, thông báo chính trị, tổng vệ sinh): kết quả từng đơn vị theo tuần."
    ky_ho_tro = ("tuan", "thang")

    def lap(self, kho, ts):
        tu, den = ts.khoang()
        don_vi = kho.don_vi_con()
        ket_qua = kho.ket_qua(tu - timedelta(days=6), den + timedelta(days=6))
        vb = self._van_ban(kho, f"Kết quả duy trì chế độ trong tuần {ts.mo_ta_ky()}", ngang=True)
        hang, tat_ca = [], []
        dau = tu - timedelta(days=tu.weekday())
        so_tuan = 0
        while dau <= den:
            so_tuan += 1
            hang.append(DongNhom(f"Tuần {dau.isocalendar()[1]} (từ {dau:%d/%m} đến {dau + timedelta(days=6):%d/%m/%Y})"))
            for cd in kho.danh_sach_che_do("tuan"):
                ngay = dau + timedelta(days=cd["thu"] or 0)
                tt = [ket_qua.get((ngay.isoformat(), cd["id"], dv["id"]), {}).get("trang_thai", "chua_cap_nhat")
                      for dv in don_vi]
                tat_ca += tt
                ht, dg = ti_le_hoan_thanh(tt)
                k = cd["khung_gio"]
                gio = f"{k[0]['bat_dau']}–{k[-1]['ket_thuc']}" if k else ""
                hang.append([cd["ten"], f"{dm.THU[ngay.weekday()]} {ngay:%d/%m} · {gio}", *tt, _ti(ht, dg)])
            dau += timedelta(days=7)
        ht, dg = ti_le_hoan_thanh(tat_ca)
        vb.khoi += [
            self._mo_dau(kho, ts, "kết quả duy trì 3 chế độ trong tuần"),
            Muc("I. KẾT QUẢ CHUNG"),
            Doan(f"Số tuần trong kỳ: **{so_tuan}**. Tỷ lệ hoàn thành chung: **{ti_le_vn(_ti(ht, dg))}** "
                 f"({ht}/{dg} lượt đã đánh giá)."),
            Muc("II. KẾT QUẢ CHI TIẾT"),
            Bang(["Chế độ", "Ngày · giờ", *[dv["ky_hieu"] for dv in don_vi], "Tỷ lệ HT"], hang,
                 ["chu", "chu", *["trang_thai"] * len(don_vi), "ti_le"], do_rong=[26, 18, *[7] * len(don_vi), 9],
                 chu_thich="HT: hoàn thành; CHT: chưa hoàn thành; KTH: không thực hiện; –: chưa cập nhật."),
            Muc("III. NHẬN XÉT"),
            Doan("Các đơn vị duy trì chế độ tuần nề nếp." if dg and ht == dg else
                 "Còn đơn vị chưa hoàn thành chế độ tuần, cần chấn chỉnh, khắc phục ngay trong tuần tới."),
        ]
        return vb


# ================================================================================================ 04 tổng hợp
class BaoCaoTongHop(MauBaoCao):
    ma = "BC-04"
    ten = "Báo cáo tổng hợp tuần / tháng"
    mo_ta = ("Báo cáo kết quả duy trì quân số và chế độ trong kỳ: đặc điểm, kết quả, ưu điểm, tồn tại "
             "và phương hướng kỳ tới – dạng văn bản để trình ký.")
    ky_ho_tro = ("tuan", "thang")

    def lap(self, kho, ts):
        tu, den = ts.khoang()
        vb = self._van_ban(kho, f"Kết quả duy trì quân số và chế độ {ts.mo_ta_ky()}")
        don_vi = kho.don_vi_con()
        quan_nhan = kho.danh_sach_quan_nhan()
        theo_dt = Counter(q["doi_tuong"] for q in quan_nhan)
        dd = kho.dai_doi().get("ten", "Đại đội")
        # quân số
        ngay_ds = list(_ngay_trong(tu, min(den, max(date.today(), tu))))
        qs = [_quan_so(kho, d) for d in ngay_ds]
        ti_qs = [_ti(q["co_mat"], q["tong"]) or 0 for q in qs]
        tb = sum(ti_qs) / len(ti_qs) if ti_qs else 0
        vang_ly_do: Counter = Counter()
        for q in qs:
            vang_ly_do.update(q["theo_ly_do"])
        # chế độ ngày
        ket_qua = kho.ket_qua(tu, den)
        che_do = [c for c in kho.danh_sach_che_do("ngay") if c["dai_doi_thuc_hien"]]
        theo_dv: dict[int, list[str]] = {dv["id"]: [] for dv in don_vi}
        theo_cd: dict[str, list[str]] = {}
        for cd in che_do:
            for dv in don_vi:
                tt = [ket_qua.get((d.isoformat(), cd["id"], dv["id"]), {}).get("trang_thai", "chua_cap_nhat")
                      for d in _ngay_trong(tu, den)]
                theo_dv[dv["id"]] += tt
                theo_cd.setdefault(cd["ten"], []).extend(tt)
        tat_ca = [t for ds in theo_dv.values() for t in ds]
        ht, dg = ti_le_hoan_thanh(tat_ca)
        # chế độ tuần
        kq_tuan = kho.ket_qua(tu - timedelta(days=6), den + timedelta(days=6))
        tt_tuan = []
        dau = tu - timedelta(days=tu.weekday())
        while dau <= den:
            for cd in kho.danh_sach_che_do("tuan"):
                ngay = dau + timedelta(days=cd["thu"] or 0)
                tt_tuan += [kq_tuan.get((ngay.isoformat(), cd["id"], dv["id"]), {}).get("trang_thai", "chua_cap_nhat")
                            for dv in don_vi]
            dau += timedelta(days=7)
        ht_t, dg_t = ti_le_hoan_thanh(tt_tuan)

        ti_dv = [(dv, *ti_le_hoan_thanh(theo_dv[dv["id"]])) for dv in don_vi]
        ti_cd = sorted(((ten, *ti_le_hoan_thanh(ds)) for ten, ds in theo_cd.items()),
                       key=lambda x: (_ti(x[1], x[2]) or 1))
        tot = [dv["ten"] for dv, h, g in ti_dv if g and h / g >= 0.9]
        yeu_cd = [f"{ten} ({ti_le_vn(_ti(h, g))})" for ten, h, g in ti_cd if g and h / g < 0.9][:4]

        vb.khoi += [
            Doan(f"Thực hiện chế độ báo cáo theo quy định, {dd} báo cáo kết quả duy trì quân số và thực hiện "
                 f"chế độ ngày, tuần {ts.mo_ta_ky()} như sau:"),
            Muc("I. ĐẶC ĐIỂM TÌNH HÌNH"),
            Doan(f"{dd} gồm {len(don_vi)} đơn vị trực thuộc ("
                 + ", ".join(dv["ky_hieu"] for dv in don_vi) + f"); tổng quân số **{len(quan_nhan)}** đồng chí ("
                 + ", ".join(f"{dm.DOI_TUONG_VIET_TAT[m]}: {theo_dt[m]}" for m in dm.DOI_TUONG if theo_dt[m]) + "). "
                 f"Thời gian biểu áp dụng: {MUA[kho.mua_hien_tai()].lower()}."),
            Muc("II. KẾT QUẢ THỰC HIỆN"),
            Doan("**1. Duy trì quân số**", thut_dau=False),
            Doan(f"Tỷ lệ có mặt bình quân **{ti_le_vn(tb)}**; tổng số lượt vắng theo ngày: "
                 + (_ds_ly_do(vang_ly_do) or "không có") + f". Số ngày đã chốt quân số: "
                 f"{sum(q['da_chot'] for q in qs)}/{len(qs)} ngày."),
            BieuDo("Tỷ lệ có mặt theo ngày", [f"{d:%d/%m}" for d in ngay_ds], ti_qs, "%", "Có mặt"),
            Doan("**2. Duy trì chế độ trong ngày**", thut_dau=False),
            Doan(f"Tổng số **{dg}** lượt đánh giá, hoàn thành **{ht}** lượt, đạt **{ti_le_vn(_ti(ht, dg))}**."),
            Bang(["TT", "Đơn vị", "Lượt đánh giá", "Hoàn thành", "Tỷ lệ HT"],
                 [[i, f"{dv['ten']} ({dv['ky_hieu']})", g, h, _ti(h, g)] for i, (dv, h, g) in enumerate(ti_dv, 1)],
                 ["stt", "chu", "so", "so", "ti_le"], [ "", "Cộng", dg, ht, _ti(ht, dg)],
                 do_rong=[6, 46, 16, 16, 16]),
            BieuDo("Tỷ lệ hoàn thành chế độ ngày theo đơn vị", [dv["ky_hieu"] for dv, *_ in ti_dv],
                   [_ti(h, g) or 0 for _, h, g in ti_dv], "%", "Hoàn thành"),
            Doan("**3. Duy trì chế độ trong tuần**", thut_dau=False),
            Doan(f"Hoàn thành **{ht_t}/{dg_t}** lượt, đạt **{ti_le_vn(_ti(ht_t, dg_t))}**."),
            Muc("III. NHẬN XÉT, ĐÁNH GIÁ"),
            Doan("**1. Ưu điểm**", thut_dau=False),
            Doan("Các đơn vị duy trì nghiêm thời gian biểu, quân số ổn định; "
                 + (f"các đơn vị đạt từ 90% trở lên: {', '.join(tot)}." if tot else "từng bước đi vào nề nếp.")),
            Doan("**2. Tồn tại, hạn chế**", thut_dau=False),
            Doan(("Một số chế độ tỷ lệ hoàn thành chưa cao: " + "; ".join(yeu_cd) + ".") if yeu_cd else
                 "Không có tồn tại lớn; còn một số lượt chưa cập nhật kết quả kịp thời."),
            Muc("IV. PHƯƠNG HƯỚNG, NHIỆM VỤ KỲ TỚI"),
            Doan("1. Tiếp tục duy trì nghiêm 11 chế độ trong ngày, 3 chế độ trong tuần theo Điều lệnh quản lý bộ đội."),
            Doan("2. Quản lý chặt chẽ quân số, chốt quân số hằng ngày; giải quyết phép, tranh thủ đúng quy định."),
            Doan("3. Khắc phục ngay các tồn tại nêu trên; kiểm tra, nhắc nhở thường xuyên ở các đơn vị."),
        ]
        return vb


# ================================================================================================ 05 danh sách
class DanhSachQuanNhan(MauBaoCao):
    ma = "BC-05"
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


# ================================================================================================ 06 cơ cấu
class ThongKeCoCau(MauBaoCao):
    ma = "BC-06"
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


DANH_SACH: list[MauBaoCao] = [BaoCaoQuanSo(), BaoCaoCheDoNgay(), BaoCaoCheDoTuan(), BaoCaoTongHop(),
                              DanhSachQuanNhan(), ThongKeCoCau()]

__all__ = ["DANH_SACH", "MauBaoCao", "KY_HIEU_TT"]
