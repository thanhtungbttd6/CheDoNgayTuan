"""Key bản quyền theo UUID máy: chữ ký, cấp key, màn hình kích hoạt."""

import hashlib

import pytest

from chedongaytuan import cau_hinh, kich_hoat, may_tinh
from chedongaytuan.cong_cu import cap_license
from chedongaytuan.nghiep_vu import ban_quyen as bq

UUID = "4C4C4544-0051-3510-8052-B4C04F4A3732"
KHAC = "4C4C4544-0051-3510-8052-B4C04F4A3733"
BI_MAT = hashlib.sha256(b"khoa thu").digest()


@pytest.mark.parametrize(
    "bi_mat, cong_khai, noi_dung, chu_ky",
    [  # RFC 8032, mục 7.1, trường hợp 1 đến 3
        (
            "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
            "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
            "",
            "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39"
            "701cf9b46bd25bf5f0595bbe24655141438e7a100b",
        ),
        (
            "4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",
            "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c",
            "72",
            "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f36"
            "13d0f11d8c387b2eaeb4302aeeb00d291612bb0c00",
        ),
        (
            "c5aa8df43f9f837bedb7442f31dcb7b166d38535076f094b85ce3a2e0b4458f7",
            "fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025",
            "af82",
            "6291d657deec24024827e69c3abe01a30ce548a284743a445e3680d7db5ac3ac18ff9b538d16f290ae67f7"
            "60984dc6594a7c15e9716ed28dc027beceea1ec40a",
        ),
    ],
)
def test_chu_ky_khop_rfc(bi_mat, cong_khai, noi_dung, chu_ky):
    bi_mat, noi_dung, chu_ky = map(bytes.fromhex, (bi_mat, noi_dung, chu_ky))
    assert cap_license.khoa_cong_khai(bi_mat).hex() == cong_khai
    assert cap_license.ky(bi_mat, noi_dung) == chu_ky
    assert bq.kiem_tra_chu_ky(bytes.fromhex(cong_khai), noi_dung, chu_ky)
    assert not bq.kiem_tra_chu_ky(bytes.fromhex(cong_khai), noi_dung + b"x", chu_ky)


def test_key_chi_dung_cho_mot_may():
    cong_khai = cap_license.khoa_cong_khai(BI_MAT)
    key = cap_license.tao_key(BI_MAT, f" {UUID.lower()} ")
    assert bq.hop_le(key, UUID, cong_khai)
    assert bq.hop_le(key.replace("-", " ").lower() + "\n", UUID, cong_khai)
    assert not bq.hop_le(key, KHAC, cong_khai)
    assert not bq.hop_le(key, "", cong_khai)
    assert not bq.hop_le(key, UUID, b"")  # bản đóng gói thiếu khoá công khai
    assert not bq.hop_le(key, UUID, cap_license.khoa_cong_khai(b"x" * 32))
    assert not bq.hop_le(("B" if key[0] == "A" else "A") + key[1:], UUID, cong_khai)
    for hong in ("", "ABC", key[:-3], "7" * bq.DO_DAI_KEY):
        assert not bq.hop_le(hong, UUID, cong_khai)
    with pytest.raises(ValueError):
        cap_license.tao_key(BI_MAT, "khong phai uuid")


def test_key_da_cap_khong_doi_giua_cac_phien_ban():
    """Đổi cách tạo key là mọi khách đang dùng phải kích hoạt lại."""
    assert hashlib.sha256(cap_license.tao_key(BI_MAT, UUID).encode()).hexdigest() == "0037074368e20da11ca906dcc6ac22c406c8993a75e9500faa4b9f8d0646c838"


def test_khoa_bi_mat_sinh_mot_lan_ngoai_ma_nguon(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    thu_muc = cap_license.thu_muc_bi_mat()
    bi_mat = cap_license.doc_bi_mat(thu_muc)
    assert cap_license.doc_bi_mat(thu_muc) == bi_mat and len(bi_mat) == 32
    cap_license.ghi_khoa_cong_khai(bi_mat, tmp_path / "k.py")
    noi_dung = (tmp_path / "k.py").read_text(encoding="utf-8")
    assert cap_license.khoa_cong_khai(bi_mat).hex() in noi_dung and bi_mat.hex() not in noi_dung


def test_uuid_tu_bang_firmware():
    ma = bytes.fromhex("44454c4c510010358052b4c04f4a3732")
    dau = bytes([0, 24]) + bytes(22) + b"BIOS\0\0"
    he_thong = bytes([1, 27, 0, 1, 1, 2, 3, 4]) + ma + bytes(3) + b"Dell\0May\0\0"
    assert may_tinh._uuid_smbios(bytes(8) + dau + he_thong) == UUID
    trong = bytes([1, 27, 0, 1, 1, 2, 3, 4]) + b"\xff" * 16 + bytes(3) + b"\0\0"
    assert may_tinh._uuid_smbios(bytes(8) + dau + trong) == ""
    assert may_tinh._uuid_smbios(b"") == ""


def test_ban_dong_goi_hoi_key_mot_lan(tmp_path, monkeypatch, hop_da_hien):
    from chedongaytuan.giao_dien.kich_hoat import ManHinhKichHoat
    from chedongaytuan.ung_dung import tao_app

    tao_app(["kiem-tra"])
    monkeypatch.setattr(cau_hinh, "DA_DONG_GOI", True)
    monkeypatch.setattr(kich_hoat, "uuid_may", lambda: UUID)
    monkeypatch.setattr(kich_hoat, "khoa_cong_khai", lambda: cap_license.khoa_cong_khai(BI_MAT))
    da_mo = []

    def dung(mh):
        da_mo.append(mh)
        mh.o_key.setPlainText(cap_license.tao_key(BI_MAT, KHAC))
        mh.kich_hoat()
        assert not mh.da_kich_hoat and "không đúng" in mh.loi.text()
        tep = tmp_path / "gui-khach.key"
        tep.write_text(cap_license.tao_key(BI_MAT, UUID), encoding="utf-8")
        mh.mo_tep(tep)
        return mh.da_kich_hoat

    monkeypatch.setattr(ManHinhKichHoat, "chay", dung)
    assert kich_hoat.bao_dam_kich_hoat(tmp_path) and hop_da_hien.kieu() == ["thanh_cong"]
    assert kich_hoat.bao_dam_kich_hoat(tmp_path) and len(da_mo) == 1
    # Chép cả thư mục dữ liệu sang máy khác thì phải nhập key lại, và được báo rõ lý do.
    monkeypatch.setattr(kich_hoat, "uuid_may", lambda: KHAC)
    monkeypatch.setattr(ManHinhKichHoat, "chay", lambda mh: "Key đang lưu" not in mh.loi.text())
    assert not kich_hoat.bao_dam_kich_hoat(tmp_path)


def test_ma_nguon_va_ban_demo_khong_hoi_key(tmp_path, monkeypatch):
    assert kich_hoat.bao_dam_kich_hoat(tmp_path)
    monkeypatch.setattr(cau_hinh, "DA_DONG_GOI", True)
    assert kich_hoat.can_key()
    monkeypatch.setattr(cau_hinh, "LA_BAN_DEMO", True)
    assert not kich_hoat.can_key()


def test_cua_so_cap_key(tmp_path, hop_da_hien):
    from chedongaytuan.ung_dung import tao_app

    tao_app(["kiem-tra"])
    cs = cap_license.tao_cua_so(tmp_path, BI_MAT)
    cs.o_uuid.setText("sai")
    cs.tao()
    assert hop_da_hien.kieu() == ["canh_bao"] and not cs.o_key.toPlainText()
    cs.o_uuid.setText(UUID)
    cs.o_khach.setText("Đại đội 1")
    cs.tao()
    assert bq.hop_le(cs.o_key.toPlainText(), UUID, cap_license.khoa_cong_khai(BI_MAT))
    assert "Đại đội 1" in (tmp_path / "da-cap.csv").read_text(encoding="utf-8-sig")
