"""Kết xuất ``VanBanBaoCao`` ra HTML đơn giản để xem trước trong phần mềm (``QTextBrowser``).

Chỉ dùng phần HTML / CSS mà ``QTextDocument`` hiểu: bảng có thuộc tính ``bgcolor``, ``width`` phần trăm, ``border``.
Phông Tinos (cùng số đo với Times New Roman, kèm trong ``tai_nguyen/phong_chu``) để bản xem trước giống bản in.
"""

from __future__ import annotations

from html import escape

from chedongaytuan.bao_cao.mo_hinh import (KY_HIEU_TT, NEN_NHOM, NEN_TIEU_DE, NEN_TT, Bang, BieuDo, Doan, DongNhom,
                                           Muc, ThamSoBaoCao, VanBanBaoCao, nen_ti_le, so_vn, tach_dam, ti_le_vn)

PHONG = "'Tinos', 'Times New Roman', serif"


def _dam(van_ban: str) -> str:
    return "".join(f"<b>{escape(p)}</b>" if d else escape(p) for p, d in tach_dam(van_ban))


def _o_gia_tri(gt, kieu: str) -> tuple[str, str | None]:
    if gt is None or gt == "":
        return "", None
    if kieu in ("ti_le", "phan_tram"):
        return ti_le_vn(gt), nen_ti_le(gt) if kieu == "ti_le" else None
    if kieu == "trang_thai" and gt in KY_HIEU_TT:
        return KY_HIEU_TT[gt], NEN_TT[gt]
    return escape(str(gt)), None


def _bang(b: Bang) -> str:
    ty = b.do_rong or [1] * len(b.cot)
    tong = sum(ty)
    rong = [f"{100 * x / tong:.1f}%" for x in ty]
    td = f'style="font-weight:bold; text-align:center;" bgcolor="#{NEN_TIEU_DE}"'
    p = ['<table width="100%" border="1" cellspacing="0" cellpadding="3" '
         'style="border-collapse:collapse; border-color:#000; font-size:12pt;">']
    if b.nhom_cot:
        tren, duoi, c = [], [], 0
        for ten, so in b.nhom_cot:
            if ten:
                tren.append(f'<td colspan="{so}" {td}>{escape(ten)}</td>')
                duoi += [f'<td width="{rong[c + j]}" {td}>{escape(b.cot[c + j])}</td>' for j in range(so)]
            else:
                tren.append(f'<td rowspan="2" width="{rong[c]}" {td}>{escape(b.cot[c])}</td>')
            c += so
        p.append(f"<tr>{''.join(tren)}</tr><tr>{''.join(duoi)}</tr>")
    else:
        p.append("<tr>" + "".join(f'<td width="{w}" {td}>{escape(t)}</td>' for t, w in zip(b.cot, rong)) + "</tr>")
    hang_ds = list(b.hang) + ([b.hang_tong] if b.hang_tong else [])
    for i, h in enumerate(hang_ds):
        la_tong = b.hang_tong is not None and i == len(hang_ds) - 1
        if isinstance(h, DongNhom):
            p.append(f'<tr><td colspan="{len(b.cot)}" bgcolor="#{NEN_NHOM}"><b>{escape(str(h))}</b></td></tr>')
            continue
        o = []
        for c, gt in enumerate(h):
            kieu = b.kieu_cua(c)
            chu, nen = _o_gia_tri(gt, kieu)
            if la_tong:
                chu, nen = f"<b>{chu}</b>", NEN_NHOM
            can = "left" if kieu == "chu" else "center"
            mau = f' bgcolor="#{nen}"' if nen else ""
            o.append(f'<td align="{can}"{mau}>{chu}</td>')
        p.append(f"<tr>{''.join(o)}</tr>")
    p.append("</table>")
    if b.chu_thich:
        p.append(f'<p style="font-size:11pt; margin-top:2px;"><i>{escape(b.chu_thich)}</i></p>')
    return "".join(p)


def _bieu_do(bd: BieuDo) -> str:
    lon = max([x for x in bd.gia_tri if x] or [1]) if bd.don_vi != "%" else 1.0
    p = [f'<p align="center" style="margin-top:8px;"><b>{escape(bd.tieu_de)}</b></p>',
         '<table width="86%" align="center" cellspacing="0" cellpadding="2" style="font-size:12pt;">']
    for nh, gt in zip(bd.nhan, bd.gia_tri):
        ti = max(0.0, min(1.0, (gt or 0) / lon))
        if bd.don_vi == "%":
            mau, chu = {"E2EFD9": "548235", "FFF2CC": "BF8F00"}.get(nen_ti_le(gt), "C00000"), ti_le_vn(gt)
        else:
            mau, chu = "2F5597", f"{so_vn(gt, 0)} {bd.don_vi}"
        day = max(1, round(ti * 100))
        thanh = (f'<table width="100%" cellspacing="0" cellpadding="0"><tr>'
                 f'<td width="{day}%" bgcolor="#{mau}" height="14"></td>'
                 + (f'<td width="{100 - day}%"></td>' if day < 100 else "") + "</tr></table>")
        p.append(f'<tr><td width="18%" align="right">{escape(nh)}</td><td width="66%">{thanh}</td>'
                 f'<td width="16%">{escape(chu)}</td></tr>')
    p.append("</table>")
    return "".join(p)


def xuat_html(vb: VanBanBaoCao, ts: ThamSoBaoCao) -> str:
    p = [f'<html><body style="font-family:{PHONG}; font-size:14pt; color:#000;">',
         # phần đầu: hai cột không viền
         '<table width="100%" cellspacing="0" cellpadding="0"><tr>'
         f'<td width="40%" align="center" style="font-size:13pt;">{escape(vb.cap_tren.upper())}<br>'
         f'<b><u>{escape(vb.don_vi.upper())}</u></b><br><br>{escape(vb.dong_so(ts))}</td>'
         '<td width="60%" align="center"><b style="font-size:13pt;">CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</b><br>'
         '<b><u>Độc lập - Tự do - Hạnh phúc</u></b><br><br>'
         f'<i>{escape(vb.dong_ngay(ts))}</i></td></tr></table>',
         f'<p align="center" style="margin-top:18px;"><b>{escape(vb.ten_loai)}</b><br>'
         f'<b>{escape(vb.trich_yeu)}</b></p>']
    for k in vb.khoi:
        if isinstance(k, Muc):
            p.append(f'<p style="margin-top:8px; margin-bottom:2px;"><b>{escape(k.tieu_de)}</b></p>')
        elif isinstance(k, Doan):
            noi = _dam(k.noi_dung)
            if k.nghieng:
                noi = f"<i>{noi}</i>"
            can = "center" if k.can_giua else "justify"
            thut = " text-indent:28pt;" if k.thut_dau else ""
            p.append(f'<p align="{can}" style="margin:2px 0;{thut}">{noi}</p>')
        elif isinstance(k, Bang):
            p.append(_bang(k))
            p.append('<p style="margin:0; font-size:6pt;">&nbsp;</p>')
        elif isinstance(k, BieuDo):
            p.append(_bieu_do(k))
    nhan = "<br>".join(escape(x) for x in vb.noi_nhan(ts))
    p.append('<table width="100%" cellspacing="0" cellpadding="0" style="margin-top:14px;"><tr>'
             f'<td width="45%" valign="top"><b><i style="font-size:12pt;">Nơi nhận:</i></b><br>'
             f'<span style="font-size:11pt;">{nhan}</span></td>'
             f'<td width="55%" align="center" valign="top"><b>{escape(ts.chuc_vu_ky.upper())}</b>'
             f'<br><br><br><br><br><b>{escape(ts.nguoi_ky)}</b></td></tr></table>')
    p.append("</body></html>")
    return "".join(p)
