from collections import Counter
from datetime import date, datetime, time

import pytest

from chedongaytuan.nghiep_vu import che_do_mac_dinh as mac_dinh
from chedongaytuan.nghiep_vu.bao_mat import bam_mat_khau, kiem_tra_mat_khau
from chedongaytuan.nghiep_vu.thong_ke import (da_qua_gio, doc_khung_gio, khung_dang_dien_ra, lap_nhac_viec,
                                              ti_le_hoan_thanh, tinh_quan_so)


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


def test_khung_gio_qua_nua_dem():
    assert khung_dang_dien_ra("22:00", "05:30", time(23, 10))
    assert khung_dang_dien_ra("22:00", "05:30", time(4, 0))
    assert not khung_dang_dien_ra("22:00", "05:30", time(12, 0))
    assert not da_qua_gio("05:30", time(23, 0), "22:00")
    assert da_qua_gio("06:00", time(6, 0))


def test_ti_le_bo_qua_o_chua_cap_nhat():
    assert ti_le_hoan_thanh(["hoan_thanh", "chua_cap_nhat", "chua_hoan_thanh"]) == (1, 2)


def test_doc_khung_gio():
    assert doc_khung_gio("6:15–06:45 Ăn sáng; 11:00-11:30") == [("06:15", "06:45", "Ăn sáng"), ("11:00", "11:30", "")]
    with pytest.raises(ValueError):
        doc_khung_gio("25:00-26:00")
    with pytest.raises(ValueError):
        doc_khung_gio(" ")


def test_nhac_viec_che_do_qua_gio_chua_cap_nhat():
    cd = [{"id": 1, "ten": "Báo thức", "khung_gio": [{"bat_dau": "05:30", "ket_thuc": "05:35"}]},
          {"id": 2, "ten": "Điểm danh", "khung_gio": [{"bat_dau": "21:00", "ket_thuc": "21:15"}]}]
    dv = [{"id": 10, "ky_hieu": "B1"}, {"id": 20, "ky_hieu": "B2"}]
    kq = {(1, 10): {"trang_thai": "hoan_thanh"}}
    nhac = lap_nhac_viec(datetime(2026, 12, 18, 9, 0), cd, dv, kq, [], [])
    assert len(nhac) == 1 and nhac[0].muc_do == "khan" and "B2" in nhac[0].chi_tiet


def test_mat_khau():
    bam, muoi = bam_mat_khau("123456")
    assert kiem_tra_mat_khau("123456", bam, muoi)
    assert not kiem_tra_mat_khau("1234567", bam, muoi)


def test_ky_hieu_don_vi_nho_truoc_lon_sau():
    from chedongaytuan.nghiep_vu.danh_muc import ky_hieu_day_du
    assert ky_hieu_day_du("b2", "a1") == "a1 b2"
    assert ky_hieu_day_du("a.ĐL", None) == "a.ĐL"


def test_lap_ban_chot_va_nhac_chot():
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
    nhac = lap_nhac_viec(datetime(2026, 12, 2, 21, 30), [], dv, {}, [], [], da_chot_quan_so=False)
    assert any(m.tieu_de == "Chưa chốt quân số hôm nay" and m.muc_do == "canh_bao" for m in nhac)
    assert not lap_nhac_viec(datetime(2026, 12, 2, 21, 30), [], dv, {}, [], [], da_chot_quan_so=True)


def test_doc_khung_gio_nhieu_dong_va_dau_cham():
    assert doc_khung_gio("05.00 - 05.20\n11:30–13:45 Nghỉ trưa") == [("05:00", "05:20", ""), ("11:30", "13:45", "Nghỉ trưa")]


def test_nhac_viec_bo_qua_che_do_dai_doi_khong_thuc_hien():
    cd = [{"id": 1, "ten": "Treo quốc kỳ", "dai_doi_thuc_hien": 0, "khung_gio": [{"bat_dau": "05:00", "ket_thuc": "05:05"}]}]
    dv = [{"id": 1, "ky_hieu": "b1"}]
    assert not lap_nhac_viec(datetime(2026, 12, 2, 9, 0), cd, dv, {}, [], [])


def test_mua_theo_thang():
    from chedongaytuan.nghiep_vu.che_do_mac_dinh import mua_theo_thang
    assert mua_theo_thang(4) == mua_theo_thang(10) == "nong"
    assert mua_theo_thang(11) == mua_theo_thang(3) == "lanh"
