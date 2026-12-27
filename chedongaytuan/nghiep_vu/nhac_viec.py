"""Các việc cần nhắc khi mở phần mềm. Thuần Python."""

from __future__ import annotations

from datetime import date, timedelta

SO_NGAY_NHAC_SAO_LUU = 7


def nhac_viec(hom_nay: date, ngay_da_chot: set[date], het_han_vang: list[str], sao_luu_cuoi: date | None) -> list[str]:
    """``het_han_vang``: họ tên những người có ngày vắng cuối cùng là hôm nay."""
    viec = []
    hom_qua = hom_nay - timedelta(days=1)
    if ngay_da_chot and min(ngay_da_chot) < hom_qua and hom_qua not in ngay_da_chot:
        viec.append(f"Hôm qua ({hom_qua:%d/%m}) chưa chốt quân số.")
    if hom_nay not in ngay_da_chot:
        viec.append("Hôm nay chưa chốt quân số.")
    if het_han_vang:
        ten = ", ".join(het_han_vang[:3]) + (f" và {len(het_han_vang) - 3} đồng chí khác" if len(het_han_vang) > 3 else "")
        viec.append(f"Hôm nay là ngày vắng cuối của {ten}.")
    if ngay_da_chot and (sao_luu_cuoi is None or (hom_nay - sao_luu_cuoi).days >= SO_NGAY_NHAC_SAO_LUU):
        viec.append("Chưa sao lưu dữ liệu lần nào." if sao_luu_cuoi is None
                    else f"Đã {(hom_nay - sao_luu_cuoi).days} ngày chưa sao lưu dữ liệu.")
    return viec
