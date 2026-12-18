"""Kết xuất ``VanBanBaoCao`` ra Excel (.xlsx) bằng openpyxl.

Trình bày giống bản Word trên một trang tính: phần đầu thể thức, đề mục, đoạn văn (ô gộp, tự xuống dòng), bảng có
viền và tô màu theo trạng thái / tỷ lệ, biểu đồ cột thật của Excel (số liệu biểu đồ ở trang tính "Số liệu biểu đồ"),
nơi nhận và chữ ký. Phông Times New Roman, cỡ 14 (bảng cỡ 12).
"""

from __future__ import annotations

import math
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from chedongaytuan.bao_cao.mo_hinh import (KY_HIEU_TT, NEN_NHOM, NEN_TIEU_DE, NEN_TT, Bang, BieuDo, Doan, DongNhom,
                                           Muc, ThamSoBaoCao, VanBanBaoCao, nen_ti_le, tach_dam)

PHONG = "Times New Roman"
CO = 14
CO_BANG = 12
_MANH = Side(style="thin", color="000000")
_VIEN = Border(left=_MANH, right=_MANH, top=_MANH, bottom=_MANH)


def _font(co=CO, dam=False, nghieng=False, gach=False) -> Font:
    return Font(name=PHONG, size=co, bold=dam, italic=nghieng, underline="single" if gach else None)


def _to(mau: str | None):
    return PatternFill("solid", fgColor=mau) if mau else PatternFill()


class _Trang:
    def __init__(self, ws, so_cot: int, rong_ky_tu: float):
        self.ws = ws
        self.n = so_cot
        self.rong = rong_ky_tu  # tổng bề rộng (đơn vị ký tự Excel) – để ước lượng số dòng khi xuống dòng
        self.r = 1

    def gop(self, c1, c2, gia_tri, font=None, can="center", doc="center", cao=None, wrap=True):
        ws = self.ws
        if c2 > c1:
            ws.merge_cells(start_row=self.r, start_column=c1, end_row=self.r, end_column=c2)
        o = ws.cell(self.r, c1, gia_tri)
        o.font = font or _font()
        o.alignment = Alignment(horizontal=can, vertical=doc, wrap_text=wrap)
        if cao:
            ws.row_dimensions[self.r].height = cao
        return o

    def dong(self, van_ban: str, font=None, can="left", thut=True, cao_dong=20.0):
        """Một đoạn văn gộp hết bề rộng; chữ đậm ``**...**`` thì in đậm cả dòng (Excel không trộn kiểu chữ dễ dàng)."""
        phan = tach_dam(van_ban)
        sach = "".join(p for p, _ in phan)
        co_dam = font is None and any(d for _, d in phan) and len(phan) == 1
        chu = ("      " if thut else "") + sach
        so_dong = max(1, math.ceil(len(chu) * 1.05 / max(10.0, self.rong)))
        self.gop(1, self.n, chu, font or _font(dam=co_dam), can=can, doc="top", cao=cao_dong * so_dong)
        self.r += 1


def xuat_excel(vb: VanBanBaoCao, ts: ThamSoBaoCao, duong_dan: Path) -> Path:
    wb = Workbook()
    ws = wb.active
    ws.title = "Báo cáo"
    so_lieu = wb.create_sheet("Số liệu biểu đồ")
    so_lieu_r = 1

    n = 60 if vb.ngang else 40  # lưới cột đều nhau; mỗi bảng tự chia nhịp theo tỷ lệ bề rộng của nó
    tong_rong = 150.0 if vb.ngang else 98.0
    for c in range(1, n + 1):
        ws.column_dimensions[get_column_letter(c)].width = tong_rong / n
    t = _Trang(ws, n, tong_rong)

    # ---- phần đầu
    trai = round(n * (0.36 if vb.ngang else 0.37))
    for trai_txt, phai_txt, f_trai, f_phai in (
            (vb.cap_tren.upper(), "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", _font(13), _font(13, True)),
            (vb.don_vi.upper(), "Độc lập - Tự do - Hạnh phúc", _font(13, True, gach=True), _font(CO, True, gach=True)),
            (vb.dong_so(ts), vb.dong_ngay(ts), _font(13), _font(CO, nghieng=True))):
        t.gop(1, trai, trai_txt, f_trai, cao=21)
        t.gop(trai + 1, n, phai_txt, f_phai, cao=21)
        t.r += 1
    t.r += 1
    t.gop(1, n, vb.ten_loai, _font(CO, True), cao=21)
    t.r += 1
    t.gop(1, n, vb.trich_yeu, _font(CO, True), cao=21)
    t.r += 2

    # ---- nội dung
    for k in vb.khoi:
        if isinstance(k, Muc):
            t.dong(k.tieu_de, _font(CO, True), thut=False)
        elif isinstance(k, Doan):
            t.dong(k.noi_dung, _font(CO, nghieng=k.nghieng) if k.nghieng else None,
                   can="center" if k.can_giua else "left", thut=k.thut_dau)
        elif isinstance(k, Bang):
            _bang(t, k)
        elif isinstance(k, BieuDo):
            so_lieu_r = _bieu_do(t, k, so_lieu, so_lieu_r)

    # ---- nơi nhận, chữ ký
    t.r += 1
    dau = t.r
    t.gop(1, trai, "Nơi nhận:", _font(12, True, True), can="left")
    t.gop(trai + 1, n, ts.chuc_vu_ky.upper(), _font(CO, True))
    for d in vb.noi_nhan(ts):
        t.r += 1
        t.gop(1, trai, d, _font(11), can="left")
    t.r = max(t.r, dau) + 4
    t.gop(trai + 1, n, ts.nguoi_ky, _font(CO, True))

    ws.page_setup.orientation = "landscape" if vb.ngang else "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left, ws.page_margins.right = (0.8, 0.5) if not vb.ngang else (0.7, 0.5)
    ws.sheet_view.showGridLines = False
    if so_lieu_r == 1:
        wb.remove(so_lieu)
    duong_dan = Path(duong_dan)
    wb.save(duong_dan)
    return duong_dan


def _nhip(b: Bang, n: int) -> list[tuple[int, int]]:
    """Chia ``n`` cột lưới cho các cột của bảng theo ``do_rong``; trả về (cột đầu, cột cuối) mỗi cột bảng."""
    ty = b.do_rong or [1] * len(b.cot)
    tong, cong, kq, dau = sum(ty), 0.0, [], 1
    for i, x in enumerate(ty):
        cong += x
        cuoi = n if i == len(ty) - 1 else max(dau, round(n * cong / tong))
        kq.append((dau, cuoi))
        dau = cuoi + 1
    return kq


def _bang(t: _Trang, b: Bang) -> None:
    ws, n = t.ws, t.n
    nhip = _nhip(b, n)
    rong_cot = t.rong / n

    def o(r, c1, c2, gt, font, can="center", nen=None, dinh_dang=None, r2=None):
        r2 = r2 or r
        if c2 > c1 or r2 > r:
            ws.merge_cells(start_row=r, start_column=c1, end_row=r2, end_column=c2)
        for rr in range(r, r2 + 1):
            for cc in range(c1, c2 + 1):
                ws.cell(rr, cc).border = _VIEN
                if nen:
                    ws.cell(rr, cc).fill = _to(nen)
        x = ws.cell(r, c1, gt)
        x.font = font
        x.alignment = Alignment(horizontal=can, vertical="center", wrap_text=True)
        if dinh_dang:
            x.number_format = dinh_dang
        return x

    def so_dong(gt, c1, c2) -> int:
        if not isinstance(gt, str) or not gt:
            return 1
        return max(1, math.ceil(len(gt) * 1.15 / max(1.0, (c2 - c1 + 1) * rong_cot - 1)))

    f_td = _font(CO_BANG, True)
    # tiêu đề
    if b.nhom_cot:
        c, cao1, cao2 = 0, 1, 1
        for ten, so in b.nhom_cot:
            if ten:
                o(t.r, nhip[c][0], nhip[c + so - 1][1], ten, f_td, nen=NEN_TIEU_DE)
                for j in range(c, c + so):
                    o(t.r + 1, *nhip[j], b.cot[j], f_td, nen=NEN_TIEU_DE)
                    cao2 = max(cao2, so_dong(b.cot[j], *nhip[j]))
            else:
                o(t.r, *nhip[c], b.cot[c], f_td, nen=NEN_TIEU_DE, r2=t.r + 1)
                cao1 = max(cao1, so_dong(b.cot[c], *nhip[c]) - 1)
            c += so
        ws.row_dimensions[t.r].height = 18 * cao1
        ws.row_dimensions[t.r + 1].height = 17 * cao2 + 2
        t.r += 2
    else:
        cao = 1
        for c, ten in enumerate(b.cot):
            o(t.r, *nhip[c], ten, f_td, nen=NEN_TIEU_DE)
            cao = max(cao, so_dong(ten, *nhip[c]))
        ws.row_dimensions[t.r].height = 17 * cao + 4
        t.r += 1
    # dữ liệu
    hang_ds = list(b.hang) + ([b.hang_tong] if b.hang_tong else [])
    for i, h in enumerate(hang_ds):
        tong = b.hang_tong is not None and i == len(hang_ds) - 1
        if isinstance(h, DongNhom):
            o(t.r, 1, n, str(h), f_td, can="left", nen=NEN_NHOM)
            ws.row_dimensions[t.r].height = 18
            t.r += 1
            continue
        cao = 1
        f = _font(CO_BANG, tong)
        for c, gt in enumerate(h):
            kieu = b.kieu_cua(c)
            nen = NEN_NHOM if tong else None
            if kieu in ("ti_le", "phan_tram"):
                o(t.r, *nhip[c], gt, f, nen=nen or (nen_ti_le(gt) if kieu == "ti_le" else None), dinh_dang="0.0%")
            elif kieu == "trang_thai" and gt in KY_HIEU_TT:
                o(t.r, *nhip[c], KY_HIEU_TT[gt], f, nen=NEN_TT[gt])
            else:
                o(t.r, *nhip[c], gt, f, can="left" if kieu == "chu" else "center", nen=nen)
            cao = max(cao, so_dong(gt, *nhip[c]))
        ws.row_dimensions[t.r].height = 17 * cao + 2
        t.r += 1
    if b.chu_thich:
        t.gop(1, n, b.chu_thich, _font(11, nghieng=True), can="left")
        t.r += 1
    t.r += 1


def _bieu_do(t: _Trang, bd: BieuDo, so_lieu, r0: int) -> int:
    so_lieu.cell(r0, 1, bd.tieu_de).font = _font(12, True)
    so_lieu.cell(r0 + 1, 1, "Nhãn").font = _font(12, True)
    so_lieu.cell(r0 + 1, 2, bd.ten_chuoi or bd.tieu_de).font = _font(12, True)
    for i, (nh, gt) in enumerate(zip(bd.nhan, bd.gia_tri), r0 + 2):
        so_lieu.cell(i, 1, nh)
        x = so_lieu.cell(i, 2, gt)
        if bd.don_vi == "%":
            x.number_format = "0.0%"
    cuoi = r0 + 1 + len(bd.gia_tri)
    so_lieu.column_dimensions["A"].width = 26
    so_lieu.column_dimensions["B"].width = 18

    ch = BarChart()
    ch.type = "col"
    ch.title = bd.tieu_de
    ch.style = 10
    ch.legend = None
    ch.add_data(Reference(so_lieu, min_col=2, min_row=r0 + 1, max_row=cuoi), titles_from_data=True)
    ch.set_categories(Reference(so_lieu, min_col=1, min_row=r0 + 2, max_row=cuoi))
    ch.dataLabels = DataLabelList()
    ch.dataLabels.showVal = True
    ch.dataLabels.showSerName = False
    ch.dataLabels.showCatName = False
    ch.dataLabels.showLegendKey = False
    if bd.don_vi == "%":
        ch.y_axis.number_format = "0%"
        ch.y_axis.scaling.min = 0
        ch.y_axis.scaling.max = 1
    ch.y_axis.majorGridlines = None
    ch.series[0].graphicalProperties.solidFill = "548235"
    ch.series[0].graphicalProperties.line.solidFill = "385723"
    ch.height = 7.5
    ch.width = min(26.0, max(14.0, 1.6 * len(bd.gia_tri) + 6))
    t.ws.add_chart(ch, f"{get_column_letter(max(2, t.n // 8))}{t.r}")
    t.r += 16
    return cuoi + 2
