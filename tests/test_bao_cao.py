from datetime import date

import pytest
from docx import Document
from openpyxl import load_workbook

from chedongaytuan import bao_cao as bc
from chedongaytuan.bao_cao.excel import xuat_excel
from chedongaytuan.bao_cao.word import xuat_word
from chedongaytuan.du_lieu import du_lieu_mau


@pytest.mark.parametrize("mau", bc.DANH_SACH, ids=lambda m: m.ma)
def test_xuat_moi_mau_moi_ky(kho, tmp_path, mau):
    du_lieu_mau.nap(kho, date(2026, 12, 18))
    for ky in mau.ky_ho_tro:
        ts = bc.ThamSoBaoCao(ky=ky, ngay=date(2026, 12, 18), nguoi_lap="Người lập", nguoi_ky="Người ký")
        bang = mau.lap(kho, ts)
        assert bang.hang, f"{mau.ma} kỳ {ky} không có dòng nào"
        x = xuat_excel(bang, ts, tmp_path / f"{mau.ma}-{ky}.xlsx")
        w = xuat_word(bang, ts, tmp_path / f"{mau.ma}-{ky}.docx")
        ws = load_workbook(x).active
        assert ws["A4"].value == bang.tieu_de
        assert any(p.text == bang.tieu_de for p in Document(w).paragraphs)


def test_bao_cao_quan_so_ngay_cong_dung(kho):
    du_lieu_mau.nap(kho, date(2026, 12, 18))
    bang = bc.BaoCaoQuanSo().lap(kho, bc.ThamSoBaoCao("ngay", date(2026, 12, 18)))
    assert bang.hang_tong[1] == sum(h[1] for h in bang.hang)
    assert bang.hang_tong[2] == sum(h[2] for h in bang.hang)


def test_khoang_ky():
    assert bc.ThamSoBaoCao("tuan", date(2026, 12, 18)).khoang() == (date(2026, 12, 14), date(2026, 12, 20))
    assert bc.ThamSoBaoCao("thang", date(2026, 2, 10)).khoang() == (date(2026, 2, 1), date(2026, 2, 28))
