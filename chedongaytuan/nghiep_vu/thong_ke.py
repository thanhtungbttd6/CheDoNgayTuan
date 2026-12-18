"""Tính toán quân số và tổng hợp kết quả chế độ. Hàm thuần, không I/O, dễ kiểm thử."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, time, datetime
from typing import Iterable, Mapping


def vang_trong_ngay(vang: Mapping, ngay: date) -> bool:
    tu = date.fromisoformat(vang["tu_ngay"])
    den = date.fromisoformat(vang["den_ngay"]) if vang.get("den_ngay") else None
    return tu <= ngay and (den is None or den >= ngay)


@dataclass
class QuanSo:
    don_vi_id: int | None
    tong: int = 0
    vang: int = 0
    theo_ly_do: Counter = field(default_factory=Counter)

    @property
    def co_mat(self) -> int:
        return self.tong - self.vang

    @property
    def ti_le(self) -> float:
        return self.co_mat / self.tong if self.tong else 0.0


def tinh_quan_so(
    quan_nhan: Iterable[Mapping], vang_mat: Iterable[Mapping], ngay: date
) -> tuple[QuanSo, dict[int, QuanSo]]:
    """Trả về (quân số toàn đại đội, quân số theo từng đơn vị con)."""
    theo_don_vi: dict[int, QuanSo] = {}
    don_vi_cua: dict[int, int] = {}
    for qn in quan_nhan:
        if qn.get("trang_thai", "dang_cong_tac") != "dang_cong_tac":
            continue
        qs = theo_don_vi.setdefault(qn["don_vi_id"], QuanSo(qn["don_vi_id"]))
        qs.tong += 1
        don_vi_cua[qn["id"]] = qn["don_vi_id"]

    da_tinh: set[int] = set()
    for v in vang_mat:
        qn_id = v["quan_nhan_id"]
        if qn_id not in don_vi_cua or qn_id in da_tinh or not vang_trong_ngay(v, ngay):
            continue
        da_tinh.add(qn_id)
        qs = theo_don_vi[don_vi_cua[qn_id]]
        qs.vang += 1
        qs.theo_ly_do[v["ly_do"]] += 1

    tong = QuanSo(None)
    for qs in theo_don_vi.values():
        tong.tong += qs.tong
        tong.vang += qs.vang
        tong.theo_ly_do.update(qs.theo_ly_do)
    return tong, theo_don_vi


def phut(hhmm: str) -> int:
    gio, ph = hhmm.split(":")
    return int(gio) * 60 + int(ph)


def khung_dang_dien_ra(bat_dau: str, ket_thuc: str, luc: time) -> bool:
    bd, kt, bay_gio = phut(bat_dau), phut(ket_thuc), luc.hour * 60 + luc.minute
    if kt <= bd:  # qua nửa đêm, ví dụ ngủ đêm 22:00 – 05:30
        return bay_gio >= bd or bay_gio < kt
    return bd <= bay_gio < kt


def da_qua_gio(ket_thuc: str, luc: time, bat_dau: str | None = None) -> bool:
    if bat_dau is not None and phut(ket_thuc) <= phut(bat_dau):
        return False  # khung qua đêm, coi như chưa kết thúc trong ngày
    return luc.hour * 60 + luc.minute >= phut(ket_thuc)


def ti_le_hoan_thanh(trang_thai: Iterable[str]) -> tuple[int, int]:
    """(số hoàn thành, số đã đánh giá) – bỏ qua ô chưa cập nhật."""
    hoan_thanh = da_danh_gia = 0
    for tt in trang_thai:
        if tt == "chua_cap_nhat":
            continue
        da_danh_gia += 1
        hoan_thanh += tt == "hoan_thanh"
    return hoan_thanh, da_danh_gia


@dataclass(frozen=True)
class MucNhac:
    muc_do: str  # "khan" | "canh_bao" | "thong_tin"
    tieu_de: str
    chi_tiet: str


def lap_nhac_viec(
    bay_gio: datetime,
    che_do_ngay: Iterable[Mapping],
    don_vi_con: list[Mapping],
    ket_qua: Mapping[tuple[int, int], Mapping],
    vang_mat: Iterable[Mapping],
    quan_nhan: Iterable[Mapping],
    da_chot_quan_so: bool | None = None,
) -> list[MucNhac]:
    """Danh sách việc cần nhắc tại thời điểm ``bay_gio`` (chế độ quá giờ chưa cập nhật, vắng chưa rõ ngày về...)."""
    ds: list[MucNhac] = []
    luc = bay_gio.time()
    for cd in che_do_ngay:
        khung = cd["khung_gio"]
        if not khung or not cd.get("dai_doi_thuc_hien", 1):
            continue
        cuoi = khung[-1]
        if not da_qua_gio(cuoi["ket_thuc"], luc, cuoi["bat_dau"]):
            continue
        thieu = [
            dv["ky_hieu"] for dv in don_vi_con
            if ket_qua.get((cd["id"], dv["id"]), {}).get("trang_thai", "chua_cap_nhat") == "chua_cap_nhat"
        ]
        if thieu:
            ds.append(MucNhac("khan", f"{cd['ten']}: chưa cập nhật kết quả",
                              "Đã qua giờ · " + ", ".join(thieu)))
    ngay = bay_gio.date()
    chua_ro = [v for v in vang_mat if not v.get("den_ngay") and vang_trong_ngay(v, ngay)]
    if chua_ro:
        ds.append(MucNhac("canh_bao", f"{len(chua_ro)} trường hợp vắng chưa rõ ngày về",
                          "Cập nhật ngày về dự kiến ở màn hình Quân số"))
    thieu_tt = sum(1 for q in quan_nhan
                   if q.get("trang_thai") == "dang_cong_tac" and not (q.get("ngay_sinh") and q.get("ngay_nhap_ngu")))
    if thieu_tt:
        ds.append(MucNhac("thong_tin", f"{thieu_tt} hồ sơ thiếu ngày sinh / ngày nhập ngũ",
                          "Bổ sung ở màn hình Quân nhân"))
    if da_chot_quan_so is False:
        ds.append(MucNhac("canh_bao" if luc >= time(21, 0) else "thong_tin", "Chưa chốt quân số hôm nay",
                          "Kiểm tra vắng mặt rồi bấm Chốt quân số ở màn hình Quân số"))
    return ds


def lap_ban_chot(
    ngay: date,
    don_vi_con: list[Mapping],
    quan_nhan: list[Mapping],
    vang_mat: list[Mapping],
) -> dict:
    """Bản chốt quân số của một ngày: số liệu từng đơn vị và danh sách vắng, ghi lại nguyên văn để lưu trữ
    (đơn vị, quân nhân có đổi về sau thì bản chốt cũ vẫn giữ đúng như lúc chốt)."""
    tong, theo = tinh_quan_so(quan_nhan, vang_mat, ngay)
    don_vi = []
    for dv in don_vi_con:
        qs = theo.get(dv["id"]) or QuanSo(dv["id"])
        don_vi.append({"don_vi_id": dv["id"], "ten": dv["ten"], "ky_hieu": dv["ky_hieu"], "tong": qs.tong,
                       "co_mat": qs.co_mat, "vang": qs.vang, "theo_ly_do": dict(qs.theo_ly_do)})
    con = {q["id"]: q for q in quan_nhan if q.get("trang_thai", "dang_cong_tac") == "dang_cong_tac"}
    da_ghi: set[int] = set()
    vang = []
    for v in vang_mat:
        q = con.get(v["quan_nhan_id"])
        if q is None or v["quan_nhan_id"] in da_ghi or not vang_trong_ngay(v, ngay):
            continue
        da_ghi.add(v["quan_nhan_id"])
        vang.append({"quan_nhan_id": q["id"], "ho_ten": q["ho_ten"], "cap_bac": q.get("cap_bac", ""),
                     "chuc_vu": q.get("chuc_vu", ""), "don_vi_id": q["don_vi_id"], "tieu_doi": q.get("tieu_doi"),
                     "ly_do": v["ly_do"], "tu_ngay": v["tu_ngay"], "den_ngay": v.get("den_ngay"),
                     "ghi_chu": v.get("ghi_chu") or ""})
    return {"ngay": ngay.isoformat(), "tong": tong.tong, "co_mat": tong.co_mat, "vang": tong.vang,
            "theo_ly_do": dict(tong.theo_ly_do), "don_vi": don_vi, "danh_sach_vang": vang}


def so_lieu_chot(ban: Mapping) -> tuple:
    """Phần số liệu dùng để so bản chốt với số hiện tại (bỏ qua thời điểm chốt, người chốt)."""
    return (ban["tong"], ban["vang"], tuple((d["don_vi_id"], d["tong"], d["vang"]) for d in ban["don_vi"]),
            tuple(sorted((v["quan_nhan_id"], v["ly_do"]) for v in ban["danh_sach_vang"])))


_KHUNG = re.compile(r"^\s*(\d{1,2})[:.h](\d{2})\s*[-–]\s*(\d{1,2})[:.h](\d{2})\s*(.*)$")


def doc_khung_gio(van_ban: str) -> list[tuple[str, str, str]]:
    """Đọc chuỗi kiểu "06:15–06:45 Ăn sáng; 11:00–11:30 Ăn trưa" thành danh sách khung giờ."""
    ket_qua = []
    for phan in re.split(r"[;\n]", van_ban):
        if not phan.strip():
            continue
        m = _KHUNG.match(phan)
        if not m:
            raise ValueError(f"Không đọc được khung giờ: «{phan.strip()}»")
        h1, p1, h2, p2, ghi_chu = m.groups()
        if int(h1) > 23 or int(h2) > 23 or int(p1) > 59 or int(p2) > 59:
            raise ValueError(f"Giờ không hợp lệ: «{phan.strip()}»")
        ket_qua.append((f"{int(h1):02d}:{p1}", f"{int(h2):02d}:{p2}", ghi_chu.strip()))
    if not ket_qua:
        raise ValueError("Chưa nhập khung giờ")
    return ket_qua
