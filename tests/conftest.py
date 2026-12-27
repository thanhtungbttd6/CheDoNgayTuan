import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture
def kho(tmp_path, monkeypatch):
    monkeypatch.setenv("CDNT_THU_MUC_DU_LIEU", str(tmp_path))
    from chedongaytuan.du_lieu.kho import Kho
    k = Kho(tmp_path / "thu.db")
    yield k
    k.dong()


@pytest.fixture(autouse=True)
def hop_da_hien(monkeypatch):
    """Không chặn test bằng hộp thông báo: ghi lại từng hộp và tự bấm nút. ``tra_loi`` đặt nút sẽ bấm (mặc định nút chính)."""
    try:
        from chedongaytuan.giao_dien import thong_bao
    except ImportError:  # máy thiếu thư viện hệ thống của Qt: test không giao diện vẫn chạy được
        return None

    class DaHien(list):
        tra_loi = None

        def kieu(self):
            return [h.kieu for h in self]

    da_hien = DaHien()

    def exec_gia(hop):
        da_hien.append(hop)
        hop.chon = len(hop.nut) - 1 if da_hien.tra_loi is None else da_hien.tra_loi
        return hop.chon >= 0

    monkeypatch.setattr(thong_bao.HopThongBao, "exec", exec_gia)
    monkeypatch.setenv("CDNT_KHONG_MO_FILE", "1")
    return da_hien
