"""Kết xuất ``BangBaoCao`` ra file Word (.docx) bằng python-docx, trình bày theo thể thức văn bản hành chính."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from chedongaytuan.bao_cao import BangBaoCao, ThamSoBaoCao

_PHONG = "Times New Roman"


def _doan(o, van_ban: str, dam=False, nghieng=False, co=13, gach=False, can=WD_ALIGN_PARAGRAPH.CENTER):
    p = o.add_paragraph() if not hasattr(o, "paragraphs") or o.paragraphs[0].text else o.paragraphs[0]
    p.alignment = can
    p.paragraph_format.space_after = Pt(0)
    chu = p.add_run(van_ban)
    chu.font.name = _PHONG
    chu._element.rPr.rFonts.set(qn("w:eastAsia"), _PHONG)
    chu.font.size = Pt(co)
    chu.bold, chu.italic, chu.underline = dam, nghieng, gach
    return p


def xuat_word(bang: BangBaoCao, ts: ThamSoBaoCao, duong_dan: Path) -> Path:
    doc = Document()
    sec = doc.sections[0]
    if len(bang.cot) > 7:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = sec.page_height, sec.page_width
    sec.left_margin, sec.right_margin = Cm(2.5), Cm(1.5)
    sec.top_margin, sec.bottom_margin = Cm(2), Cm(2)

    dau = doc.add_table(rows=1, cols=2)
    trai, phai = dau.rows[0].cells
    _doan(trai, bang.cap_tren.upper())
    _doan(trai, bang.don_vi.upper(), dam=True, gach=True)
    _doan(phai, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", dam=True)
    _doan(phai, "Độc lập - Tự do - Hạnh phúc", dam=True, gach=True)

    doc.add_paragraph()
    _doan(doc, bang.tieu_de, dam=True, co=15)
    _doan(doc, bang.phu_de, nghieng=True)
    doc.add_paragraph()

    hang_du_lieu = list(bang.hang) + ([bang.hang_tong] if bang.hang_tong else [])
    bang_w = doc.add_table(rows=1 + len(hang_du_lieu), cols=len(bang.cot))
    bang_w.style = "Table Grid"
    bang_w.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, ten in enumerate(bang.cot):
        _doan(bang_w.rows[0].cells[c], ten, dam=True, co=11)
    for r, hang in enumerate(hang_du_lieu, 1):
        la_tong = bang.hang_tong is not None and r == len(hang_du_lieu)
        for c, gt in enumerate(hang):
            _doan(bang_w.rows[r].cells[c], str(gt), dam=la_tong, co=11,
                  can=WD_ALIGN_PARAGRAPH.LEFT if isinstance(gt, str) and len(gt) > 6 else WD_ALIGN_PARAGRAPH.CENTER)

    for gc in bang.ghi_chu:
        _doan(doc, gc, co=12, can=WD_ALIGN_PARAGRAPH.JUSTIFY).paragraph_format.space_before = Pt(8)

    doc.add_paragraph()
    ky = doc.add_table(rows=1, cols=2)
    _doan(ky.rows[0].cells[0], "NGƯỜI LẬP", dam=True)
    _doan(ky.rows[0].cells[1], ts.chuc_vu_ky, dam=True)
    for o, ten in ((ky.rows[0].cells[0], ts.nguoi_lap), (ky.rows[0].cells[1], ts.nguoi_ky)):
        for _ in range(3):
            _doan(o, "")
        _doan(o, ten, dam=True)

    duong_dan = Path(duong_dan)
    doc.save(duong_dan)
    return duong_dan
