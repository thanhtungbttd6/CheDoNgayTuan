from datetime import date

from chedongaytuan.du_lieu import du_lieu_mau


def test_khoi_tao_dai_doi(kho):
    kho.khoi_tao("Đại đội 2", "c2", "Tiểu đoàn 4", so_trung_doi=3)
    assert kho.dai_doi()["ten"] == "Đại đội 2"
    assert [d["ky_hieu"] for d in kho.don_vi_con()] == ["BCH", "B1", "B2", "B3"]
    assert len(kho.danh_sach_che_do("ngay")) == 11
    assert len(kho.danh_sach_che_do("tuan")) == 3
    kho.khoi_tao_che_do_mac_dinh()  # gọi lại không nhân đôi
    assert len(kho.danh_sach_che_do()) == 14


def test_luu_ket_qua_ghi_de(kho):
    kho.khoi_tao("Đại đội 1", "c1", "Tiểu đoàn 1")
    cd = kho.danh_sach_che_do("ngay")[0]
    dv = kho.don_vi_con()[1]
    ngay = date(2026, 12, 18)
    kho.luu_ket_qua(ngay, cd["id"], dv["id"], "chua_hoan_thanh", noi_dung_khac_phuc="Dậy muộn")
    kho.luu_ket_qua(ngay, cd["id"], dv["id"], "hoan_thanh", 30)
    kq = kho.ket_qua_ngay(ngay)
    assert len(kq) == 1
    assert kq[(cd["id"], dv["id"])]["trang_thai"] == "hoan_thanh"
    assert kq[(cd["id"], dv["id"])]["quan_so_tham_gia"] == 30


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
