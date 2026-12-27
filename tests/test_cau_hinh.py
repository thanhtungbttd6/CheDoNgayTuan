from pathlib import Path

from chedongaytuan import cau_hinh


def test_ban_demo_luu_du_lieu_canh_file_chay(monkeypatch, tmp_path):
    monkeypatch.delenv("CDNT_THU_MUC_DU_LIEU", raising=False)
    monkeypatch.setattr(cau_hinh, "DA_DONG_GOI", True)
    monkeypatch.setattr(cau_hinh, "LA_BAN_DEMO", True)
    monkeypatch.setattr(cau_hinh.sys, "executable", str(tmp_path / "QuanLyCheDoNgayTuan.exe"))
    assert cau_hinh.thu_muc_du_lieu() == tmp_path / "du-lieu"
    assert Path(cau_hinh.duong_dan_csdl()).parent == tmp_path / "du-lieu"


def test_bien_moi_truong_uu_tien(monkeypatch, tmp_path):
    monkeypatch.setenv("CDNT_THU_MUC_DU_LIEU", str(tmp_path / "x"))
    monkeypatch.setattr(cau_hinh, "DA_DONG_GOI", True)
    assert cau_hinh.thu_muc_du_lieu() == tmp_path / "x"


def test_ban_cai_luu_du_lieu_ngoai_thu_muc_phan_mem(monkeypatch, tmp_path):
    monkeypatch.delenv("CDNT_THU_MUC_DU_LIEU", raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr(cau_hinh, "DA_DONG_GOI", True)
    assert cau_hinh.thu_muc_du_lieu() == tmp_path / "QuanLyCheDoNgayTuan"
