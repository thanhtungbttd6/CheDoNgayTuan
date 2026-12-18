"""Kết xuất ``BangBaoCao`` ra file Excel (.xlsx) bằng openpyxl."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from chedongaytuan.bao_cao import BangBaoCao, ThamSoBaoCao

_PHONG = "Times New Roman"
_MANH = Side(style="thin", color="000000")
_VIEN = Border(left=_MANH, right=_MANH, top=_MANH, bottom=_MANH)
_GIUA = Alignment(horizontal="center", vertical="center", wrap_text=True)


def xuat_excel(bang: BangBaoCao, ts: ThamSoBaoCao, duong_dan: Path) -> Path:
    wb = Workbook()
    ws = wb.active
    ws.title = "Báo cáo"
    so_cot = max(len(bang.cot), 6)
    nua = so_cot // 2

    def gop(hang: int, c1: int, c2: int, gia_tri, dam=False, nghieng=False, co=13, gach=False):
        ws.merge_cells(start_row=hang, start_column=c1, end_row=hang, end_column=c2)
        o = ws.cell(hang, c1, gia_tri)
        o.font = Font(name=_PHONG, size=co, bold=dam, italic=nghieng, underline="single" if gach else None)
        o.alignment = _GIUA

    gop(1, 1, nua, bang.cap_tren.upper())
    gop(2, 1, nua, bang.don_vi.upper(), dam=True, gach=True)
    gop(1, nua + 1, so_cot, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", dam=True)
    gop(2, nua + 1, so_cot, "Độc lập - Tự do - Hạnh phúc", dam=True, gach=True)
    gop(4, 1, so_cot, bang.tieu_de, dam=True, co=15)
    gop(5, 1, so_cot, bang.phu_de, nghieng=True)

    dau = 7
    for c, ten in enumerate(bang.cot, 1):
        o = ws.cell(dau, c, ten)
        o.font = Font(name=_PHONG, size=12, bold=True)
        o.alignment = _GIUA
        o.border = _VIEN
        o.fill = PatternFill("solid", fgColor="E7E6DC")
    hang_du_lieu = list(bang.hang) + ([bang.hang_tong] if bang.hang_tong else [])
    for r, hang in enumerate(hang_du_lieu, dau + 1):
        la_tong = bang.hang_tong is not None and r == dau + len(hang_du_lieu)
        for c, gt in enumerate(hang, 1):
            o = ws.cell(r, c, gt)
            o.font = Font(name=_PHONG, size=12, bold=la_tong)
            o.border = _VIEN
            o.alignment = Alignment(horizontal="left" if isinstance(gt, str) and len(gt) > 6 else "center",
                                    vertical="center", wrap_text=True)
    cuoi = dau + len(hang_du_lieu)
    for i, gc in enumerate(bang.ghi_chu, cuoi + 2):
        gop(i, 1, so_cot, gc, co=12)
        ws.cell(i, 1).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ws.row_dimensions[i].height = max(18, 16 * (1 + len(gc) // 120))

    ky = cuoi + 3 + len(bang.ghi_chu)
    gop(ky, 1, nua, "NGƯỜI LẬP", dam=True)
    gop(ky, nua + 1, so_cot, ts.chuc_vu_ky, dam=True)
    gop(ky + 4, 1, nua, ts.nguoi_lap, dam=True)
    gop(ky + 4, nua + 1, so_cot, ts.nguoi_ky, dam=True)

    for c in range(1, so_cot + 1):
        do_dai = max([len(str(bang.cot[c - 1])) if c <= len(bang.cot) else 6] +
                     [len(str(h[c - 1])) for h in hang_du_lieu if c <= len(h)])
        ws.column_dimensions[get_column_letter(c)].width = min(max(8, do_dai + 3), 42)
    ws.page_setup.orientation = "landscape" if so_cot > 7 else "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    duong_dan = Path(duong_dan)
    wb.save(duong_dan)
    return duong_dan
