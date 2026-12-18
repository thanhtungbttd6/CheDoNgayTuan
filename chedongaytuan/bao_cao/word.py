"""Kết xuất ``VanBanBaoCao`` ra Word (.docx) theo thể thức văn bản hành chính.

Khổ A4, phông Times New Roman, cỡ chữ 14 (quốc hiệu và tên cơ quan cỡ 13 để vừa một dòng; bảng nhiều cột cỡ 12–13).
Bảng có hàng tiêu đề tô xám, lặp lại khi sang trang; ô trạng thái / tỷ lệ tô nền nhạt; biểu đồ là các thanh ngang.
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from chedongaytuan.bao_cao.mo_hinh import (KY_HIEU_TT, NEN_NHOM, NEN_TIEU_DE, NEN_TT, Bang, BieuDo, Doan, DongNhom,
                                           Muc, ThamSoBaoCao, VanBanBaoCao, nen_ti_le, so_vn, tach_dam, ti_le_vn)

PHONG = "Times New Roman"
CO = 14
GIUA = WD_ALIGN_PARAGRAPH.CENTER


# ------------------------------------------------------------------------------------------------- tiện ích
def _chu(p, van_ban: str, co: float = CO, dam=False, nghieng=False, gach=False):
    r = p.add_run(van_ban)
    r.font.name = PHONG
    r.font.size = Pt(co)
    r.bold, r.italic, r.underline = dam, nghieng, gach
    r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), PHONG)
    return r


def _doan(cho, van_ban: str = "", co: float = CO, dam=False, nghieng=False, can=GIUA, truoc=0.0, sau=0.0,
          thut: float = 0.0, dau_tien: bool = False):
    """Thêm đoạn vào tài liệu / ô bảng. ``dau_tien``: dùng đoạn trống sẵn có của ô."""
    p = cho.paragraphs[0] if dau_tien else cho.add_paragraph()
    p.alignment = can
    f = p.paragraph_format
    f.space_before, f.space_after = Pt(truoc), Pt(sau)
    f.line_spacing = 1.08
    if thut:
        f.first_line_indent = Cm(thut)
    for phan, dam_phan in tach_dam(van_ban) or [("", False)]:
        _chu(p, phan, co, dam or dam_phan, nghieng)
    return p


def _nen(o, mau: str | None) -> None:
    if not mau:
        return
    tc = o._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), mau)
    tc.append(shd)


def _khong_vien(bang) -> None:
    tbl_pr = bang._tbl.tblPr
    vien = OxmlElement("w:tblBorders")
    for canh in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{canh}")
        e.set(qn("w:val"), "nil")
        vien.append(e)
    tbl_pr.append(vien)


def _lap_lai_tieu_de(hang) -> None:
    tr_pr = hang._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader")
    e.set(qn("w:val"), "true")
    tr_pr.append(e)


def _rong(bang, do_rong_cm: list[float]) -> None:
    bang.autofit = False
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    bang._tbl.tblPr.append(layout)
    for cot, w in zip(bang.columns, do_rong_cm):
        cot.width = Cm(w)
    for hang in bang.rows:
        for o, w in zip(hang.cells, do_rong_cm):
            o.width = Cm(w)


def _o(o, van_ban: str, co: float, dam=False, nghieng=False, can=GIUA, nen=None):
    o.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    _doan(o, van_ban, co, dam, nghieng, can, dau_tien=True)
    _nen(o, nen)


# ------------------------------------------------------------------------------------------------- các phần
def _phan_dau(doc, vb: VanBanBaoCao, ts: ThamSoBaoCao, rong: float) -> None:
    trai_w = 6.4 if not vb.ngang else 8.5
    dau = doc.add_table(rows=1, cols=2)
    _khong_vien(dau)
    _rong(dau, [trai_w, rong - trai_w])
    trai, phai = dau.rows[0].cells
    _doan(trai, vb.cap_tren.upper(), 13, dau_tien=True)
    _doan(trai, vb.don_vi.upper(), 13, dam=True)
    _doan(trai, "——————", 9, dam=True)
    _doan(trai, vb.dong_so(ts), 13, truoc=4)
    _doan(phai, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", 13, dam=True, dau_tien=True)
    _doan(phai, "Độc lập - Tự do - Hạnh phúc", CO, dam=True)
    _doan(phai, "————————————————", 9, dam=True)
    _doan(phai, vb.dong_ngay(ts), CO, nghieng=True, truoc=4)
    _doan(doc, vb.ten_loai, CO, dam=True, truoc=18)
    _doan(doc, vb.trich_yeu, CO, dam=True)
    _doan(doc, "———————", 9, dam=True, sau=6)


def _bang(doc, b: Bang, rong: float) -> None:
    nhieu = len(b.cot) > 9
    co = 12 if nhieu else 13
    hai_tang = bool(b.nhom_cot)
    so_tieu_de = 2 if hai_tang else 1
    t = doc.add_table(rows=so_tieu_de + len(b.hang) + (1 if b.hang_tong else 0), cols=len(b.cot))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    ty = b.do_rong or [1] * len(b.cot)
    w = [rong * x / sum(ty) for x in ty]
    # cột TT tối thiểu 1,1 cm; phần thiếu lấy bớt từ các cột còn lại
    thieu = sum(max(0.0, 1.1 - x) for c, x in enumerate(w) if b.kieu_cua(c) == "stt")
    if thieu:
        con = sum(x for c, x in enumerate(w) if b.kieu_cua(c) != "stt")
        w = [max(x, 1.1) if b.kieu_cua(c) == "stt" else x - thieu * x / con for c, x in enumerate(w)]
    _rong(t, w)
    # tiêu đề
    if hai_tang:
        c = 0
        for ten, so in b.nhom_cot:
            if ten:
                o = t.cell(0, c).merge(t.cell(0, c + so - 1)) if so > 1 else t.cell(0, c)
                _o(o, ten, co, dam=True, nen=NEN_TIEU_DE)
                for k in range(so):
                    _o(t.cell(1, c + k), b.cot[c + k], co, dam=True, nen=NEN_TIEU_DE)
            else:
                o = t.cell(0, c).merge(t.cell(1, c))
                _o(o, b.cot[c], co, dam=True, nen=NEN_TIEU_DE)
            c += so
    else:
        for c, ten in enumerate(b.cot):
            _o(t.cell(0, c), ten, co, dam=True, nen=NEN_TIEU_DE)
    for r in range(so_tieu_de):
        _lap_lai_tieu_de(t.rows[r])
    # dữ liệu
    hang_ds = list(b.hang) + ([b.hang_tong] if b.hang_tong else [])
    for i, h in enumerate(hang_ds):
        r = so_tieu_de + i
        tong = b.hang_tong is not None and i == len(hang_ds) - 1
        if isinstance(h, DongNhom):
            o = t.cell(r, 0).merge(t.cell(r, len(b.cot) - 1))
            _o(o, str(h), co, dam=True, can=WD_ALIGN_PARAGRAPH.LEFT, nen=NEN_NHOM)
            continue
        for c, gt in enumerate(h):
            kieu = b.kieu_cua(c)
            nen = NEN_NHOM if tong else None
            can = GIUA
            if kieu in ("ti_le", "phan_tram"):
                nen = nen or (nen_ti_le(gt) if kieu == "ti_le" else None)
                van_ban = ti_le_vn(gt)
            elif kieu == "trang_thai" and gt in KY_HIEU_TT:
                nen = NEN_TT[gt]
                van_ban = KY_HIEU_TT[gt]
            else:
                van_ban = "" if gt is None else str(gt)
                if kieu == "chu":
                    can = WD_ALIGN_PARAGRAPH.LEFT
            _o(t.cell(r, c), van_ban, co, dam=tong, can=can, nen=nen)
    if b.chu_thich:
        _doan(doc, b.chu_thich, 12, nghieng=True, can=WD_ALIGN_PARAGRAPH.LEFT, truoc=3)


def _bieu_do(doc, bd: BieuDo, rong: float) -> None:
    """Biểu đồ thanh ngang bằng một bảng phẳng: mỗi thanh là các ô lưới liền nhau được tô màu (không bảng lồng)."""
    tieu_de = _doan(doc, f"Biểu đồ: {bd.tieu_de}", 13, dam=True, nghieng=True, truoc=8, sau=4)
    tieu_de.paragraph_format.keep_with_next = True
    if not bd.gia_tri:
        return
    lon = 1.0 if bd.don_vi == "%" else max(max(bd.gia_tri), 1)
    nhan_w, so_w, n = 3.2, 2.6, 40
    thanh_w = min(rong - nhan_w - so_w, 12.0)
    so_hang = 2 * len(bd.gia_tri) - 1
    t = doc.add_table(rows=so_hang, cols=n + 2)
    _khong_vien(t)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    _rong(t, [nhan_w, *[thanh_w / n] * n, so_w])
    for i, (nhan, gt) in enumerate(zip(bd.nhan, bd.gia_tri)):
        hang = t.rows[2 * i]
        hang.height, hang.height_rule = Cm(0.55), WD_ROW_HEIGHT_RULE.EXACTLY
        o = hang.cells
        _o(o[0], nhan, 12, can=WD_ALIGN_PARAGRAPH.RIGHT)
        k = round(max(0.0, min(1.0, (gt or 0) / lon)) * n)
        if k:
            thanh = o[1].merge(o[k]) if k > 1 else o[1]
            _nen(thanh, "548235" if bd.don_vi != "%" or gt >= 0.9 else ("BF8F00" if gt >= 0.8 else "C00000"))
        if k + 1 < n:
            o[k + 1].merge(o[n])
        _o(o[n + 1], ti_le_vn(gt) if bd.don_vi == "%" else f"{so_vn(gt, 0)} {bd.don_vi}", 12, dam=True,
           can=WD_ALIGN_PARAGRAPH.LEFT)
        if i < len(bd.gia_tri) - 1:  # dòng hở giữa hai thanh
            ho = t.rows[2 * i + 1]
            ho.height, ho.height_rule = Cm(0.14), WD_ROW_HEIGHT_RULE.EXACTLY
            o = ho.cells[0].merge(ho.cells[n + 1])
            f = o.paragraphs[0].paragraph_format
            f.space_before = f.space_after = Pt(0)
            f.line_spacing = Pt(1)
    for hang in t.rows[:-1]:  # giữ cả biểu đồ trên một trang
        for o in hang.cells:
            for para in o.paragraphs:
                para.paragraph_format.keep_with_next = True
    _doan(doc, "", 6)


def _ky(doc, vb: VanBanBaoCao, ts: ThamSoBaoCao, rong: float) -> None:
    _doan(doc, "", 6)
    ky = doc.add_table(rows=1, cols=2)
    _khong_vien(ky)
    _rong(ky, [rong * 0.45, rong * 0.55])
    ky.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))  # khối ký không bị tách sang trang sau
    trai, phai = ky.rows[0].cells
    _doan(trai, "Nơi nhận:", 12, dam=True, nghieng=True, can=WD_ALIGN_PARAGRAPH.LEFT, dau_tien=True)
    for d in vb.noi_nhan(ts):
        _doan(trai, d, 11, can=WD_ALIGN_PARAGRAPH.LEFT)
    _doan(phai, ts.chuc_vu_ky.upper(), CO, dam=True, dau_tien=True)
    for _ in range(4):
        _doan(phai, "", CO)
    _doan(phai, ts.nguoi_ky, CO, dam=True)


# ------------------------------------------------------------------------------------------------- xuất
def xuat_word(vb: VanBanBaoCao, ts: ThamSoBaoCao, duong_dan: Path) -> Path:
    doc = Document()
    kieu = doc.styles["Normal"]
    kieu.font.name = PHONG
    kieu.font.size = Pt(CO)
    kieu.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), PHONG)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    if vb.ngang:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = sec.page_height, sec.page_width
        sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(2.5), Cm(1.5), Cm(2), Cm(1.5)
    else:
        sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3), Cm(1.5), Cm(2), Cm(2)
    rong = (sec.page_width - sec.left_margin - sec.right_margin) / 360000  # EMU → cm
    # bỏ đoạn trống mặc định đầu tài liệu
    if doc.paragraphs:
        doc.paragraphs[0]._element.getparent().remove(doc.paragraphs[0]._element)

    _phan_dau(doc, vb, ts, rong)
    for k in vb.khoi:
        if isinstance(k, Muc):
            _doan(doc, k.tieu_de, CO, dam=True, can=WD_ALIGN_PARAGRAPH.LEFT, truoc=8, sau=2, thut=1)
        elif isinstance(k, Doan):
            _doan(doc, k.noi_dung, CO, nghieng=k.nghieng,
                  can=GIUA if k.can_giua else WD_ALIGN_PARAGRAPH.JUSTIFY, truoc=3, thut=1 if k.thut_dau else 0)
        elif isinstance(k, Bang):
            _doan(doc, "", 4)
            _bang(doc, k, rong)
        elif isinstance(k, BieuDo):
            _bieu_do(doc, k, rong)
    _ky(doc, vb, ts, rong)
    duong_dan = Path(duong_dan)
    doc.save(duong_dan)
    return duong_dan
