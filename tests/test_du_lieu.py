import re
import sqlite3
from collections import Counter
from datetime import date

import pytest

from chedongaytuan.du_lieu import csdl

from chedongaytuan.du_lieu import du_lieu_mau


def test_khoi_tao_dai_doi(kho):
    kho.khoi_tao("Đại đội 2", "c2", "Tiểu đoàn 4")
    assert kho.dai_doi()["ten"] == "Đại đội 2"
    assert [d["ky_hieu"] for d in kho.don_vi_con()] == ["C bộ", "b1", "b2", "b3", "a.CO60mm", "a.ĐL"]
    assert len(kho.danh_sach_che_do("ngay")) == 11
    assert len(kho.danh_sach_che_do("tuan")) == 3
    kho.khoi_tao_che_do_mac_dinh()  # gọi lại không nhân đôi
    assert len(kho.danh_sach_che_do()) == 14


def test_nhan_xet_che_do_moi_ngay_mot_ban(kho):
    kho.khoi_tao("Đại đội 1", "c1", "Tiểu đoàn 1")
    ngay = date(2026, 12, 18)
    assert kho.lay_nhan_xet(ngay) is None
    kho.luu_nhan_xet(ngay, "co_ton_tai", "b1 còn 2 đồng chí dậy muộn")
    kho.luu_nhan_xet(ngay, "tot")
    kho.luu_nhan_xet(date(2026, 12, 19), "", "Mới ghi nội dung, chưa chọn đánh giá")
    assert (kho.lay_nhan_xet(ngay)["danh_gia"], kho.lay_nhan_xet(ngay)["noi_dung"]) == ("tot", "")
    assert list(kho.ds_nhan_xet(ngay, date(2026, 12, 25))) == ["2026-12-18", "2026-12-19"]
    kho.luu_nhan_xet(ngay, "", "")
    assert kho.lay_nhan_xet(ngay) is None
    with pytest.raises(ValueError):
        kho.luu_nhan_xet(ngay, "sai")


def test_nang_cap_csdl_v4_them_nhan_xet_giu_ket_qua_cu(tmp_path):
    from chedongaytuan.du_lieu.kho import Kho
    duong = tmp_path / "v4.db"
    k = Kho(duong)
    k.khoi_tao("Đại đội 1", "c1", "Tiểu đoàn 1")
    k.dong()
    db = sqlite3.connect(duong)
    db.execute("DROP TABLE nhan_xet_che_do")
    db.execute("INSERT INTO ket_qua_che_do(ngay, che_do_id, don_vi_id, trang_thai) VALUES ('2026-12-01', 1, 2, 'hoan_thanh')")
    db.execute("PRAGMA user_version = 4")
    db.commit()
    db.close()
    k = Kho(duong)
    assert k.lay_nhan_xet(date(2026, 12, 1)) is None
    k.luu_nhan_xet(date(2026, 12, 1), "tot")
    assert len(k.ket_qua(date(2026, 12, 1))) == 1
    k.dong()


def test_sua_khung_gio(kho):
    kho.khoi_tao("Đại đội 1", "c1", "Tiểu đoàn 1")
    cd = kho.danh_sach_che_do("ngay")[0]
    kho.sua_che_do(cd["id"], "Báo thức", "", None, [("05:00", "05:05", "Mùa hè")])
    assert kho.danh_sach_che_do("ngay")[0]["khung_gio"][0]["bat_dau"] == "05:00"


def test_dang_nhap_va_vang_mat(kho):
    du_lieu_mau.nap(kho, date(2026, 12, 18))
    assert kho.dang_nhap("chihuy", "123456")
    assert not kho.dang_nhap("chihuy", "sai")
    qn = kho.danh_sach_quan_nhan()[0]
    vid = kho.them_vang(qn["id"], "phep", date(2026, 12, 18), None)
    assert any(v["id"] == vid for v in kho.danh_sach_vang(date(2026, 12, 25)))
    kho.ket_thuc_vang(vid, date(2026, 12, 20))
    assert not any(v["id"] == vid for v in kho.danh_sach_vang(date(2026, 12, 25)))


def test_sao_luu(kho, tmp_path):
    kho.khoi_tao("Đại đội 1", "c1", "Tiểu đoàn 1")
    dich = tmp_path / "sao-luu.db"
    kho.sao_luu(dich)
    assert dich.stat().st_size > 0


def test_du_lieu_mau_dung_bien_che(kho):
    du_lieu_mau.nap(kho, date(2026, 12, 18))
    ds = kho.danh_sach_quan_nhan()
    assert len(ds) == 101
    theo_dv = Counter(q["ky_hieu_don_vi"] for q in ds)
    assert theo_dv == {"C bộ": 5, "b1": 28, "b2": 28, "b3": 28, "a.CO60mm": 6, "a.ĐL": 6}
    b1 = [q for q in ds if q["ky_hieu_don_vi"] == "b1"]
    assert Counter(q["chuc_vu"] for q in b1) == {"bt": 1, "at": 3, "cs": 24}
    assert Counter(q["tieu_doi"] for q in b1 if q["chuc_vu"] != "bt") == {"a1": 9, "a2": 9, "a3": 9}
    for q in ds:
        if q["chuc_vu"] == "cs" and q["ngay_nhap_ngu"]:
            assert q["ngay_nhap_ngu"].startswith("2026-03")
        if q["chuc_vu"] in ("at", "kđt", "y tá"):
            assert q["ngay_nhap_ngu"].startswith("2025-02")
    assert {q["chuc_vu"] for q in ds if q["ky_hieu_don_vi"] == "C bộ"} == {"ct", "pct", "ctv", "ctv/p", "y tá"}
    assert all(q["doi_tuong"] == "si_quan" for q in ds if q["chuc_vu"] in ("ct", "pct", "ctv", "ctv/p", "bt"))


def test_nang_cap_csdl_cu_giu_du_lieu(tmp_path):
    duong = tmp_path / "cu.db"
    db = sqlite3.connect(duong)
    db.executescript(csdl.LUOC_DO.replace("    tieu_doi TEXT,                    -- tiểu đội trong trung đội: a1, a2, a3 (có thể trống)\n", ""))
    db.execute("INSERT INTO don_vi(ten, ky_hieu, cap) VALUES ('Đại đội 1', 'c1', 'dai_doi')")
    db.execute("INSERT INTO quan_nhan(ho_ten, cap_bac, doi_tuong, don_vi_id) VALUES ('Quân nhân A', 'Binh nhì', 'hsq_bs', 1)")
    db.commit()
    db.close()
    moi = csdl.mo(duong)
    hang = moi.execute("SELECT ho_ten, tieu_doi FROM quan_nhan").fetchone()
    assert tuple(hang) == ("Quân nhân A", None)
    moi.close()


def test_chot_quan_so_luu_nguyen_ven(kho):
    kho.khoi_tao("Đại đội 1", "c1", "Tiểu đoàn 1")
    dv = kho.don_vi_con()
    b1, b2 = dv[1]["id"], dv[2]["id"]
    a = kho.luu_quan_nhan({"ho_ten": "Chiến sĩ B1-01", "cap_bac": "Binh nhì", "chuc_vu": "cs", "doi_tuong": "hsq_bs",
                           "don_vi_id": b1, "tieu_doi": "a1", "dang_vien": 0, "trang_thai": "dang_cong_tac"})
    kho.luu_quan_nhan({"ho_ten": "Chiến sĩ B1-02", "cap_bac": "Binh nhì", "chuc_vu": "cs", "doi_tuong": "hsq_bs",
                       "don_vi_id": b1, "dang_vien": 0, "trang_thai": "dang_cong_tac"})
    ngay = date(2026, 12, 1)
    kho.them_vang(a, "phep", ngay, date(2026, 12, 3))
    ban = kho.chot_quan_so(ngay)
    assert (ban["tong"], ban["co_mat"], ban["vang"]) == (2, 1, 1)

    # sau khi chốt, chuyển quân nhân sang b2: bản chốt vẫn giữ như lúc chốt
    q = kho.lay_quan_nhan(a)
    q["don_vi_id"] = b2
    kho.luu_quan_nhan(q)
    da_chot = kho.lay_chot(ngay)
    theo = {d["don_vi_id"]: d for d in da_chot["don_vi"]}
    assert theo[b1]["tong"] == 2 and theo[b1]["vang"] == 1 and theo[b2]["tong"] == 0
    assert da_chot["danh_sach_vang"][0]["ho_ten"] == "Chiến sĩ B1-01"
    assert da_chot["danh_sach_vang"][0]["tieu_doi"] == "a1"

    # chốt lại thì ghi đè, mỗi ngày một bản; sổ chốt xếp ngày mới trước
    kho.chot_quan_so(ngay)
    kho.chot_quan_so(date(2026, 12, 2))
    assert [c["ngay"] for c in kho.danh_sach_chot()] == ["2026-12-02", "2026-12-01"]
    assert kho.lay_chot(ngay)["don_vi"][2]["tong"] == 1  # b2 có 1 người sau khi chốt lại
    kho.huy_chot(ngay)
    assert kho.lay_chot(ngay) is None


def test_du_lieu_mau_co_so_chot(kho):
    hom_nay = date(2026, 12, 18)
    du_lieu_mau.nap(kho, hom_nay)
    ds = kho.danh_sach_chot()
    assert len(ds) == 14 and ds[0]["ngay"] == "2026-12-17"
    assert kho.lay_chot(hom_nay) is None
    assert all(c["tong"] == 101 for c in ds)
    assert len(kho.ds_nhan_xet(date(2026, 12, 1), hom_nay)) == 14 and kho.lay_nhan_xet(hom_nay) is None


def test_nang_cap_csdl_v2_them_bang_chot(tmp_path):
    duong = tmp_path / "v2.db"
    db = sqlite3.connect(duong)
    db.executescript(csdl.LUOC_DO.split("-- Chốt quân số theo ngày")[0])
    db.execute("INSERT INTO don_vi(ten, ky_hieu, cap) VALUES ('Đại đội 1', 'c1', 'dai_doi')")
    db.commit()
    db.close()
    moi = csdl.mo(duong)
    assert moi.execute("SELECT COUNT(*) FROM chot_quan_so").fetchone()[0] == 0
    assert moi.execute("SELECT ten FROM don_vi").fetchone()[0] == "Đại đội 1"
    moi.close()


def test_che_do_theo_cong_van_va_hai_mua(kho):
    kho.khoi_tao("Đại đội 1", "c1", "Tiểu đoàn 1")
    ngay = kho.danh_sach_che_do("ngay", mua="nong")
    assert [c["ten"] for c in ngay] == [
        "Treo quốc kỳ", "Thức dậy", "Thể dục buổi sáng", "Kiểm tra sáng", "Học tập", "Ăn uống",
        "Lau vũ khí, khí tài, trang bị", "Thể thao, tăng gia sản xuất", "Đọc báo, nghe tin",
        "Điểm danh, điểm quân số", "Ngủ nghỉ"]
    treo = ngay[0]
    assert treo["dai_doi_thuc_hien"] == 0 and treo["chu_thich"]
    ngu = {c["ma"]: c for c in ngay}["ngu_nghi"]
    assert [(k["bat_dau"], k["ket_thuc"]) for k in ngu["khung_gio"]] == [("11:30", "13:45"), ("21:30", "05:00")]
    lanh = {c["ma"]: c for c in kho.danh_sach_che_do("ngay", mua="lanh")}
    assert [(k["bat_dau"], k["ket_thuc"]) for k in lanh["ngu_nghi"]["khung_gio"]] == [("12:00", "13:15"), ("21:30", "05:30")]
    assert [c["ma"] for c in kho.danh_sach_che_do("tuan")] == ["chao_co", "thong_bao_chinh_tri", "tong_ve_sinh"]

    # chuyển mùa: mặc định danh_sach_che_do theo mùa đang áp dụng
    kho.dat_mua("lanh")
    assert {c["ma"]: c for c in kho.danh_sach_che_do("ngay")}["the_duc_sang"]["khung_gio"][0]["bat_dau"] == "05:30"
    kho.dat_mua("nong")
    assert {c["ma"]: c for c in kho.danh_sach_che_do("ngay")}["the_duc_sang"]["khung_gio"][0]["bat_dau"] == "05:00"

    # sửa riêng từng mùa, đổi đại đội thực hiện / không thực hiện
    td = {c["ma"]: c for c in ngay}["the_duc_sang"]
    kho.sua_che_do(td["id"], "Thể dục buổi sáng", "", None,
                   {"nong": [("05:05", "05:25", "")], "lanh": [("05:35", "05:55", "")]}, False, "Thử")
    moi = {c["ma"]: c for c in kho.danh_sach_che_do("ngay", mua="lanh")}["the_duc_sang"]
    assert moi["khung_gio"][0]["bat_dau"] == "05:35" and moi["dai_doi_thuc_hien"] == 0 and moi["chu_thich"] == "Thử"


def test_nang_cap_csdl_v3_sang_danh_muc_moi(tmp_path):
    from chedongaytuan.du_lieu.kho import Kho
    duong = tmp_path / "v3.db"
    # lược đồ 3: chưa có các cột dai_doi_thuc_hien, chu_thich, mua
    luoc_do = re.sub(r"^\s*(dai_doi_thuc_hien|chu_thich|mua) .*\n", "", csdl.LUOC_DO, flags=re.M)
    luoc_do = re.sub(r",(\s*(--[^\n]*)?\n\);)", r"\1", luoc_do)
    assert "dai_doi_thuc_hien" not in luoc_do and "mua TEXT" not in luoc_do
    db = sqlite3.connect(duong)
    db.executescript(luoc_do)
    db.execute("INSERT INTO don_vi(ten, ky_hieu, cap) VALUES ('Đại đội 1', 'c1', 'dai_doi')")
    db.execute("INSERT INTO don_vi(ten, ky_hieu, cap, cha_id) VALUES ('Trung đội 1', 'b1', 'trung_doi', 1)")
    db.execute("INSERT INTO che_do(ma, ten, loai, thu_tu) VALUES ('bao_thuc', 'Báo thức', 'ngay', 1)")
    db.execute("INSERT INTO che_do(ma, ten, loai, thu_tu) VALUES ('tang_gia', 'Tăng gia sản xuất', 'ngay', 9)")
    db.execute("INSERT INTO khung_gio(che_do_id, bat_dau, ket_thuc) VALUES (1, '05:30', '05:35')")
    db.execute("INSERT INTO ket_qua_che_do(ngay, che_do_id, don_vi_id, trang_thai) VALUES ('2026-12-01', 2, 2, 'hoan_thanh')")
    db.commit()
    db.close()
    k = Kho(duong)
    ngay = k.danh_sach_che_do("ngay", mua="nong")
    assert len(ngay) == 11 and ngay[0]["ma"] == "treo_quoc_ky"
    assert {c["ma"]: c for c in ngay}["bao_thuc"]["ten"] == "Thức dậy"
    assert "tang_gia" not in [c["ma"] for c in ngay]
    assert len(k.ket_qua(date(2026, 12, 1))) == 1  # kết quả cũ vẫn giữ
    k.dong()
    k = Kho(duong)  # mở lại không cập nhật lần nữa
    assert k.doc("can_cap_nhat_che_do") == ""
    k.dong()
