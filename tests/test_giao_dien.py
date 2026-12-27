"""Dựng giao diện ở chế độ offscreen: mở từng màn hình và thử các thao tác hằng ngày."""

from datetime import date, timedelta

import pytest
from PySide6.QtCore import QDate, Qt

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)

HOM_NAY = date.today()


@pytest.fixture
def cs(kho, monkeypatch, tmp_path):
    """Cửa sổ chính với dữ liệu mẫu, đã đăng nhập; màn hình Quân số đang mở."""
    from chedongaytuan.du_lieu import du_lieu_mau
    from chedongaytuan.giao_dien.cua_so_chinh import CuaSoChinh
    from chedongaytuan.ung_dung import tao_app

    monkeypatch.setenv("CDNT_THU_MUC_DU_LIEU", str(tmp_path))
    app = tao_app(["kiem-tra"])
    du_lieu_mau.nap(kho, HOM_NAY)
    assert kho.dang_nhap("chihuy", "123456")
    cua_so = CuaSoChinh(kho)
    cua_so.resize(1366, 768)
    cua_so.show()
    app.processEvents()
    yield cua_so
    cua_so.close()


def test_dang_nhap(cs, kho):
    from chedongaytuan.giao_dien.dang_nhap import ManHinhDangNhap

    dn = ManHinhDangNhap(kho)
    dang_vao = []
    dn.thanh_cong.connect(lambda: dang_vao.append(True))
    dn.o_ten.setText("chihuy")
    dn.o_mk.setText("sai")
    dn.dang_nhap()
    assert not dang_vao and dn.loi.text()
    dn.o_mk.setText("123456")
    dn.dang_nhap()
    assert dang_vao


def test_thiet_lap_lan_dau(kho):
    from chedongaytuan.giao_dien.dang_nhap import ManHinhDangNhap
    from chedongaytuan.ung_dung import tao_app

    tao_app(["kiem-tra"])
    dn = ManHinhDangNhap(kho)
    dn.o_ho_ten.setText("Đại úy Nguyễn Văn Chỉ")
    dn.o_ten.setText("chihuy")
    dn.o_mk.setText("123456")
    dn.o_mk2.setText("1234567")
    dn.thiet_lap()
    assert not kho.co_tai_khoan()
    dn.o_mk2.setText("123456")
    dn.thiet_lap()
    assert kho.nguoi_dung and kho.dai_doi()["ten"] == "Đại đội 1"


def test_mo_tat_ca_man_hinh_vua_man_hinh_nho(cs):
    assert cs.minimumSizeHint().width() <= 1060 and cs.minimumSizeHint().height() <= 560
    for i, mh in enumerate(cs.man_hinh):
        cs.mo(i)
        assert cs.ngan_xep.currentWidget() is mh
    tieu_de = cs.man_hinh[0].nhan_tieu_de
    cs.resize(1060, 560)
    cs.mo(0)
    assert tieu_de.width() >= tieu_de.sizeHint().width()  # không bị cắt chữ
    cs.mo(3)
    for i in range(5):
        cs.man_hinh[3].chon_phan.bam(i)
        assert cs.man_hinh[3].phan[i].isVisible()


def test_nhan_xet_tu_luu_va_theo_dung_ngay(cs, kho):
    qs = cs.man_hinh[0]
    qs.o_nhan_xet.setPlainText("Trực ban nhắc b2 chỉnh nội vụ")
    qs.o_ngay.setDate(QDate(HOM_NAY - timedelta(days=1)))  # chuyển ngày khi chưa kịp lưu, chưa chọn đánh giá
    assert kho.lay_nhan_xet(HOM_NAY)["noi_dung"] == "Trực ban nhắc b2 chỉnh nội vụ"
    assert qs.o_nhan_xet.toPlainText() != "Trực ban nhắc b2 chỉnh nội vụ"
    qs.o_ngay.setDate(QDate(HOM_NAY))
    assert qs.o_nhan_xet.toPlainText() == "Trực ban nhắc b2 chỉnh nội vụ" and qs.chon_danh_gia.chon == -1
    qs.chon_danh_gia.bam(1)
    assert kho.lay_nhan_xet(HOM_NAY)["danh_gia"] == "co_ton_tai"


def test_chot_ngay(cs, kho):
    qs = cs.man_hinh[0]
    qs.chot()
    assert kho.lay_chot(HOM_NAY) is None  # chưa chọn đánh giá
    qs.chon_danh_gia.bam(1)
    qs.chot()
    assert kho.lay_chot(HOM_NAY) is None  # có tồn tại nhưng chưa ghi nội dung
    qs.chon_danh_gia.bam(0)
    qs.chot()
    assert kho.lay_chot(HOM_NAY)["tong"] == 101
    assert qs.nut_chot.text() == "Chốt lại" and qs.tt_chot.text() == "Đã chốt"
    qs.o_ngay.setDate(QDate(HOM_NAY + timedelta(days=1)))
    assert not qs.nut_chot.isEnabled()


def test_ghi_va_xoa_nguoi_vang(cs, kho):
    from chedongaytuan.giao_dien.man_hinh.hop_thoai import HopDanhSachVang, HopGhiVang

    qs = cs.man_hinh[0]
    truoc = int(qs.so["vang"].so.text())
    dang_vang = {v["quan_nhan_id"] for v in kho.danh_sach_vang(HOM_NAY)}
    q = next(q for q in kho.danh_sach_quan_nhan() if q["id"] not in dang_vang)
    hop = HopGhiVang(cs, kho, HOM_NAY)
    hop.luu()
    assert len(kho.danh_sach_vang(HOM_NAY)) == truoc  # chưa chọn ai thì không ghi
    hop.o_qn.setCurrentIndex(hop.o_qn.findData(q["id"]))
    hop.luu()
    cs.mo(0)
    assert int(qs.so["vang"].so.text()) == truoc + 1
    vid = next(v["id"] for v in kho.danh_sach_vang(HOM_NAY) if v["quan_nhan_id"] == q["id"])
    ds = HopDanhSachVang(cs, kho, HOM_NAY)
    ds.da_doi.connect(qs.lam_moi)
    ds.xoa(vid)
    assert int(qs.so["vang"].so.text()) == truoc


def test_quan_nhan_sap_xep_loc_va_sua_ho_so(cs, kho):
    from chedongaytuan.giao_dien.man_hinh.quan_nhan import HopHoSo

    qn = cs.man_hinh[1]
    cs.mo(1)
    qn.bang.sortByColumn(2, Qt.SortOrder.AscendingOrder)
    assert qn.bang.item(0, 2).text() == "ct"
    qn.bang.sortByColumn(6, Qt.SortOrder.DescendingOrder)  # nhập ngũ mới nhất lên đầu
    assert qn.bang.item(0, 6).text() == "03/2026"
    don_vi = {qn.bang.item(r, 3).text() for r in range(qn.bang.rowCount())}
    assert "a1 b1" in don_vi and "a.ĐL" in don_vi  # đơn vị nhỏ trước, lớn sau
    qn.bo_loc.bam(1 + [d["ky_hieu"] for d in qn._don_vi].index("a.ĐL"))
    assert qn.bang.rowCount() == 6

    q = kho.danh_sach_quan_nhan()[0]
    hop = HopHoSo(cs, kho, q)
    assert hop.o_don_vi.currentText() == "Ban chỉ huy đại đội"
    hop.o_que.setText("Nam Định")
    hop.luu()
    moi = kho.lay_quan_nhan(q["id"])
    assert moi["que_quan"] == "Nam Định"
    assert {k: moi[k] for k in ("ho_ten", "chuc_vu", "don_vi_id", "ngay_sinh")} == {
        k: q[k] for k in ("ho_ten", "chuc_vu", "don_vi_id", "ngay_sinh")}  # các trường khác giữ nguyên


def test_cai_dat_don_vi_va_nguoi_ky(cs, kho):
    from chedongaytuan.giao_dien.man_hinh.xuat import tham_so

    cd = cs.man_hinh[3]
    cs.mo(3)
    cd.o_ten_dd.setText("Đại đội 5")
    cd.them_don_vi("trung_doi")
    assert cd.bang_dv.rowCount() == 7
    cd.luu_don_vi()
    assert cs.nhan_ten.text() == "Đại đội 5"
    cd.o_nguoi_ky.setText("Đại úy Nguyễn Văn Chỉ")
    cd.luu_bao_cao()
    assert tham_so(kho).nguoi_ky == "Đại úy Nguyễn Văn Chỉ"


def test_canh_bao_khi_chot(cs, kho, hop_da_hien):
    qs = cs.man_hinh[0]
    qs.chot()
    assert hop_da_hien.kieu() == ["canh_bao"]  # chưa đánh giá chế độ
    qs.chon_danh_gia.bam(0)
    hop_da_hien.tra_loi = 0  # Đóng / Giữ số cũ
    qs.chot()
    cu = kho.lay_chot(HOM_NAY)
    qs.chot()
    assert hop_da_hien.kieu()[1:] == ["chot", "chot"]  # số không đổi thì không hỏi lại
    dang_vang = {v["quan_nhan_id"] for v in kho.danh_sach_vang(HOM_NAY)}
    kho.them_vang(next(q["id"] for q in kho.danh_sach_quan_nhan() if q["id"] not in dang_vang), "phep", HOM_NAY, None)
    qs.chot()
    assert "Chốt lại" in hop_da_hien[-1].tieu_de and kho.lay_chot(HOM_NAY)["vang"] == cu["vang"]
    hop_da_hien.tra_loi = 1
    qs.xuat_bao_cao = lambda: None
    qs.chot()
    assert kho.lay_chot(HOM_NAY)["vang"] == cu["vang"] + 1


def test_canh_bao_ghi_vang_trung(cs, kho, hop_da_hien):
    from chedongaytuan.giao_dien.man_hinh.hop_thoai import HopGhiVang

    v = kho.danh_sach_vang(HOM_NAY)[0]
    so = len(kho.danh_sach_vang())
    hop = HopGhiVang(cs, kho, HOM_NAY)
    hop.o_qn.setCurrentIndex(hop.o_qn.findData(v["quan_nhan_id"]))
    hop_da_hien.tra_loi = 0
    hop.luu()
    assert hop_da_hien.kieu() == ["canh_bao"] and len(kho.danh_sach_vang()) == so
    hop_da_hien.tra_loi = 1
    hop.luu()
    assert len(kho.danh_sach_vang()) == so + 1


def test_nhac_khi_thoat_ma_chua_chot(cs, kho, hop_da_hien):
    hop_da_hien.tra_loi = 0
    assert not cs.close() and cs.isVisible()
    kho.chot_quan_so(HOM_NAY)
    assert cs.close() and len(hop_da_hien) == 1  # đã chốt thì thoát luôn


def test_bao_loi_khi_khong_xuat_hoac_sao_luu_duoc(cs, kho, hop_da_hien, monkeypatch):
    from chedongaytuan.giao_dien.man_hinh import xuat

    def het_cho(*_):
        raise OSError(28, "No space left")

    monkeypatch.setattr(xuat, "xuat_word", het_cho)
    cs.man_hinh[0].xuat_bao_cao()
    assert hop_da_hien.kieu() == ["loi"]
    monkeypatch.setattr(type(kho), "sao_luu", het_cho)
    cs.man_hinh[3].sao_luu()
    assert hop_da_hien.kieu() == ["loi", "loi"]


def test_sao_luu_va_tat_am_thanh(cs, kho, hop_da_hien):
    from chedongaytuan.cau_hinh import ds_sao_luu
    from chedongaytuan.giao_dien import am_thanh

    cd = cs.man_hinh[3]
    cd.sao_luu()
    assert len(ds_sao_luu()) == 1 and hop_da_hien.kieu() == ["thanh_cong"]
    cd.o_am_thanh.click()
    assert kho.doc("am_thanh") == "0" and not am_thanh._bat
    cd.o_am_thanh.click()
    assert am_thanh._bat


def test_chao_mung(cs, kho, tmp_path):
    from chedongaytuan.du_lieu.kho import Kho
    from chedongaytuan.giao_dien.chao_mung import HopChaoMung

    hop = HopChaoMung(cs, kho)
    assert not hop.lan_dau and "Hôm nay chưa chốt quân số." in hop.viec
    moi = Kho(tmp_path / "moi.db")
    moi.khoi_tao("Đại đội 1", "c1", "Tiểu đoàn 1")
    assert HopChaoMung(cs, moi).lan_dau
    moi.dong()


def test_du_tep_am_thanh_va_bieu_tuong():
    """Mọi tên âm thanh, biểu tượng nhắc tới trong mã đều phải có tệp."""
    import re

    from chedongaytuan.cau_hinh import thu_muc_tai_nguyen
    from chedongaytuan.giao_dien.thong_bao import KIEU

    ma = "".join(t.read_text(encoding="utf-8") for t in (thu_muc_tai_nguyen().parent / "giao_dien").rglob("*.py"))
    tieng = {t[3] for t in KIEU.values()} | set(re.findall(r'(?:phat\(|AM_THANH = |tieng: str = )"(\w+)"', ma))
    assert {"bam", "mo", "chao_mung", "chuyen_muc"} <= tieng
    assert all((thu_muc_tai_nguyen() / "am_thanh" / f"{t}.wav").exists() for t in tieng)
    hinh = {t[0] for t in KIEU.values()} | {h for h in re.findall(r'Nut\("[^"]*", "\w+", "(\w+)"', ma)}
    assert all((thu_muc_tai_nguyen() / "bieu_tuong" / f"{h}.svg").exists() for h in hinh)
