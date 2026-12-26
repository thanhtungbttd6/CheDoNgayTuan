"""Tính toán quân số, bản chốt ngày, đọc khung giờ. Hàm thuần, không I/O, dễ kiểm thử."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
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
