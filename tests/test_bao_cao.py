from datetime import date, timedelta

import pytest
from docx import Document
from openpyxl import load_workbook

from chedongaytuan import bao_cao as bc
from chedongaytuan.bao_cao.excel import xuat_excel
from chedongaytuan.bao_cao.html import xuat_html
from chedongaytuan.bao_cao.word import xuat_word
from chedongaytuan.du_lieu import du_lieu_mau

NGAY = date(2026, 12, 18)


def _chu_word(duong) -> str:
    d = Document(duong)
    phan = [p.text for p in d.paragraphs]

    def bang(ds):
        for t in ds:
            for hang in t.rows:
                for o in hang.cells:
                    phan.extend(p.text for p in o.paragraphs)
                    bang(o.tables)
    bang(d.tables)
    return "\n".join(phan)


def _chu_excel(duong) -> str:
    ws = load_workbook(duong)["Báo cáo"]
    return "\n".join(str(o.value) for hang in ws.iter_rows() for o in hang if o.value is not None)


@pytest.mark.parametrize("mau", bc.DANH_SACH, ids=lambda m: m.ma)
def test_xuat_moi_mau_moi_ky(kho, tmp_path, mau):
    du_lieu_mau.nap(kho, NGAY)
    for ky in mau.ky_ho_tro:
        ts = bc.ThamSoBaoCao(ky=ky, ngay=NGAY, dia_danh="Hà Nội", ngay_ky=NGAY, nguoi_ky="Đại úy Nguyễn Văn Chỉ")
        vb = mau.lap(kho, ts)
        assert vb.bang(), f"{mau.ma} kỳ {ky} không có bảng nào"
        for chu in (_chu_word(xuat_word(vb, ts, tmp_path / f"{mau.ma}-{ky}.docx")),
                    _chu_excel(xuat_excel(vb, ts, tmp_path / f"{mau.ma}-{ky}.xlsx")),
                    xuat_html(vb, ts)):
            for can_co in ("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", "Độc lập - Tự do - Hạnh phúc", "BÁO CÁO",
                           vb.trich_yeu, vb.cap_tren.upper(), vb.don_vi.upper(),
                           "Hà Nội, ngày 18 tháng 12 năm 2026", "Nơi nhận:", "Đại úy Nguyễn Văn Chỉ"):
                assert can_co in chu, f"{mau.ma} kỳ {ky}: thiếu «{can_co}»"


def test_the_thuc_word_times_new_roman_co_14(kho, tmp_path):
    du_lieu_mau.nap(kho, NGAY)
    ts = bc.ThamSoBaoCao("ngay", NGAY)
    d = Document(xuat_word(bc.BaoCaoQuanSo().lap(kho, ts), ts, tmp_path / "a.docx"))
    kieu = d.styles["Normal"].font
    assert kieu.name == "Times New Roman"
    assert kieu.size.pt == 14


def test_bao_cao_quan_so_ngay_cong_dung(kho):
    du_lieu_mau.nap(kho, NGAY)
    vb = bc.BaoCaoQuanSo().lap(kho, bc.ThamSoBaoCao("ngay", NGAY))
    b = vb.bang()[0]
    for c in (2, 3, 4):
        assert b.hang_tong[c] == sum(h[c] for h in b.hang)
    assert b.hang_tong[2] == b.hang_tong[3] + b.hang_tong[4]


def test_bao_cao_quan_so_dung_so_lieu_da_chot(kho):
    du_lieu_mau.nap(kho, NGAY)
    hom_qua = NGAY - timedelta(days=1)
    vb = bc.BaoCaoQuanSo().lap(kho, bc.ThamSoBaoCao("ngay", hom_qua))
    assert "đã chốt" in vb.bang()[0].chu_thich
    vb = bc.BaoCaoQuanSo().lap(kho, bc.ThamSoBaoCao("ngay", NGAY))
    assert "chưa chốt" in vb.bang()[0].chu_thich


def test_nhan_xet_che_do_co_trong_bao_cao_ngay_va_tuan(kho):
    du_lieu_mau.nap(kho, NGAY)
    ts = bc.ThamSoBaoCao("ngay", NGAY)
    assert "Chưa ghi nhận xét" in xuat_html(bc.BaoCaoQuanSo().lap(kho, ts), ts)
    kho.luu_nhan_xet(NGAY, "co_ton_tai", "b1 còn 2 đồng chí dậy muộn")
    chu = xuat_html(bc.BaoCaoQuanSo().lap(kho, ts), ts)
    assert "DUY TRÌ CHẾ ĐỘ TRONG NGÀY" in chu and "có tồn tại" in chu and "b1 còn 2 đồng chí dậy muộn" in chu
    ts = bc.ThamSoBaoCao("tuan", NGAY)
    assert "b1 còn 2 đồng chí dậy muộn" in xuat_html(bc.BaoCaoTongHop().lap(kho, ts), ts)


def test_mau_tuan_co_bieu_do_va_excel_co_bieu_do_that(kho, tmp_path):
    du_lieu_mau.nap(kho, NGAY)
    ts = bc.ThamSoBaoCao("tuan", NGAY)
    vb = bc.BaoCaoTongHop().lap(kho, ts)
    assert any(isinstance(k, bc.BieuDo) for k in vb.khoi)
    wb = load_workbook(xuat_excel(vb, ts, tmp_path / "th.xlsx"))
    assert "Số liệu biểu đồ" in wb.sheetnames


def test_dong_so_va_noi_nhan():
    vb = bc.VanBanBaoCao("BC-01", "Quân số", "Tiểu đoàn 1", "Đại đội 1", "c1")
    assert vb.dong_so(bc.ThamSoBaoCao()).endswith("/BC-c1")
    assert vb.dong_so(bc.ThamSoBaoCao(so_van_ban="12/BC-c1")) == "Số: 12/BC-c1"
    assert vb.noi_nhan(bc.ThamSoBaoCao()) == ["- Tiểu đoàn 1;", "- Lưu: VT, c1."]
    assert vb.dong_ngay(bc.ThamSoBaoCao(ngay_ky=NGAY)).startswith("……………, ngày 18 tháng 12")


def test_khoang_ky():
    assert bc.ThamSoBaoCao("tuan", NGAY).khoang() == (date(2026, 12, 14), date(2026, 12, 20))
    assert bc.ThamSoBaoCao("thang", date(2026, 2, 10)).khoang() == (date(2026, 2, 1), date(2026, 2, 28))
    assert "tuần 51" in bc.ThamSoBaoCao("tuan", NGAY).mo_ta_ky()
