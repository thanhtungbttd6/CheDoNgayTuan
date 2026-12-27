from collections import Counter
from datetime import date

import pytest

from chedongaytuan.nghiep_vu import che_do_mac_dinh as mac_dinh
from chedongaytuan.nghiep_vu.bao_mat import bam_mat_khau, kiem_tra_mat_khau
from chedongaytuan.nghiep_vu.danh_muc import ten_danh_gia
from chedongaytuan.nghiep_vu.thong_ke import doc_khung_gio, tinh_quan_so


def test_co_11_che_do_ngay_va_3_che_do_tuan():
    assert len(mac_dinh.CHE_DO_NGAY) == 11
    assert len(mac_dinh.CHE_DO_TUAN) == 3
    ma = [c.ma for c in mac_dinh.TAT_CA]
    assert len(ma) == len(set(ma))
    assert all(c.thu is not None for c in mac_dinh.CHE_DO_TUAN)


def test_tinh_quan_so_theo_don_vi_va_ly_do():
    qn = [{"id": 1, "don_vi_id": 10, "trang_thai": "dang_cong_tac"},
          {"id": 2, "don_vi_id": 10, "trang_thai": "dang_cong_tac"},
          {"id": 3, "don_vi_id": 20, "trang_thai": "dang_cong_tac"},
          {"id": 4, "don_vi_id": 20, "trang_thai": "da_ra_quan"}]
    vang = [{"quan_nhan_id": 1, "ly_do": "phep", "tu_ngay": "2026-12-10", "den_ngay": "2026-12-20"},
            {"quan_nhan_id": 3, "ly_do": "om", "tu_ngay": "2026-12-01", "den_ngay": None},
            {"quan_nhan_id": 2, "ly_do": "phep", "tu_ngay": "2026-11-01", "den_ngay": "2026-11-05"},
            {"quan_nhan_id": 4, "ly_do": "phep", "tu_ngay": "2026-12-01", "den_ngay": None}]
    tong, theo = tinh_quan_so(qn, vang, date(2026, 12, 18))
    assert (tong.tong, tong.vang, tong.co_mat) == (3, 2, 1)
    assert tong.theo_ly_do == Counter({"phep": 1, "om": 1})
    assert theo[10].vang == 1 and theo[20].vang == 1


def test_doc_khung_gio():
    assert doc_khung_gio("6:15–06:45 Ăn sáng; 11:00-11:30") == [("06:15", "06:45", "Ăn sáng"), ("11:00", "11:30", "")]
    with pytest.raises(ValueError):
        doc_khung_gio("25:00-26:00")
    with pytest.raises(ValueError):
        doc_khung_gio(" ")


def test_mat_khau():
    bam, muoi = bam_mat_khau("123456")
    assert kiem_tra_mat_khau("123456", bam, muoi)
    assert not kiem_tra_mat_khau("1234567", bam, muoi)


def test_ky_hieu_don_vi_nho_truoc_lon_sau():
    from chedongaytuan.nghiep_vu.danh_muc import ky_hieu_day_du
    assert ky_hieu_day_du("b2", "a1") == "a1 b2"
    assert ky_hieu_day_du("a.ĐL", None) == "a.ĐL"


def test_lap_ban_chot():
    from chedongaytuan.nghiep_vu.thong_ke import lap_ban_chot, so_lieu_chot
    dv = [{"id": 1, "ten": "Trung đội BB1", "ky_hieu": "b1"}, {"id": 2, "ten": "Trung đội BB2", "ky_hieu": "b2"}]
    qn = [{"id": i, "ho_ten": f"Chiến sĩ B1-0{i}", "don_vi_id": 1 if i < 3 else 2, "trang_thai": "dang_cong_tac"}
          for i in range(1, 5)]
    vang = [{"quan_nhan_id": 1, "ly_do": "om", "tu_ngay": "2026-12-01", "den_ngay": None}]
    ban = lap_ban_chot(date(2026, 12, 2), dv, qn, vang)
    assert (ban["tong"], ban["co_mat"], ban["vang"]) == (4, 3, 1)
    assert ban["don_vi"][0]["theo_ly_do"] == {"om": 1} and ban["don_vi"][1]["vang"] == 0
    assert so_lieu_chot(ban) == so_lieu_chot(lap_ban_chot(date(2026, 12, 2), dv, qn, vang))
    assert so_lieu_chot(ban) != so_lieu_chot(lap_ban_chot(date(2026, 12, 2), dv, qn, []))


def test_doc_khung_gio_nhieu_dong_va_dau_cham():
    assert doc_khung_gio("05.00 - 05.20\n11:30–13:45 Nghỉ trưa") == [("05:00", "05:20", ""), ("11:30", "13:45", "Nghỉ trưa")]


def test_mua_theo_thang():
    from chedongaytuan.nghiep_vu.che_do_mac_dinh import mua_theo_thang
    assert mua_theo_thang(4) == mua_theo_thang(10) == "nong"
    assert mua_theo_thang(11) == mua_theo_thang(3) == "lanh"


def test_ten_danh_gia():
    assert ten_danh_gia({"danh_gia": "tot"}) == "Tốt"
    assert ten_danh_gia({"danh_gia": "co_ton_tai"}) == "Có tồn tại"
    assert ten_danh_gia({"danh_gia": ""}) == ten_danh_gia(None) == "Chưa đánh giá"


def test_nhac_viec():
    from datetime import date, timedelta

    from chedongaytuan.nghiep_vu.nhac_viec import nhac_viec

    nay = date(2026, 12, 27)
    qua, kia = nay - timedelta(days=1), nay - timedelta(days=2)
    assert nhac_viec(nay, set(), [], None) == ["Hôm nay chưa chốt quân số."]  # mới dùng: chưa nhắc hôm qua, sao lưu
    assert nhac_viec(nay, {nay, qua, kia}, [], nay) == []
    viec = nhac_viec(nay, {kia}, ["A", "B", "C", "D", "E"], nay - timedelta(days=9))
    assert [v.split()[1] for v in viec[:2]] == ["qua", "nay"]
    assert "A, B, C và 2 đồng chí khác" in viec[2] and "9 ngày" in viec[3]
