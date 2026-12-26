"""Chụp ảnh toàn bộ màn hình giao diện với dữ liệu mẫu (dữ liệu tạm, không đụng dữ liệu thật).

    python -m chedongaytuan.cong_cu.chup_giao_dien [thư mục ảnh]      (mặc định: anh-giao-dien)

Mặc định chạy ẩn (offscreen), không mở cửa sổ.
"""

from __future__ import annotations

import os
import sys
import tempfile
from datetime import date
from pathlib import Path

os.environ.setdefault("CDNT_THU_MUC_DU_LIEU", tempfile.mkdtemp(prefix="cdnt-"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtTest import QTest  # noqa: E402  (nạp sau khi đặt biến môi trường)

from chedongaytuan.ung_dung import tao_app  # noqa: E402


KICH_THUOC = (1366, 768)  # cỡ màn hình máy tính xách tay phổ biến


def main() -> int:
    # Console Windows mặc định cp1252 không in được tiếng Việt.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ra = Path(sys.argv[1] if len(sys.argv) > 1 else "anh-giao-dien")
    ra.mkdir(parents=True, exist_ok=True)
    ti_le = float(os.environ.get("CDNT_TI_LE", "1"))
    os.environ.setdefault("QT_SCALE_FACTOR", str(ti_le))
    app = tao_app()

    from chedongaytuan.cau_hinh import duong_dan_csdl
    from chedongaytuan.du_lieu import du_lieu_mau
    from chedongaytuan.du_lieu.kho import Kho
    from chedongaytuan.giao_dien.cua_so_chinh import CuaSoChinh
    from chedongaytuan.giao_dien.dang_nhap import ManHinhDangNhap
    from chedongaytuan.giao_dien.man_hinh.hop_thoai import HopDanhSachVang, HopGhiVang, HopSoChot
    from chedongaytuan.giao_dien.man_hinh.quan_nhan import HopHoSo

    kho = Kho(duong_dan_csdl())
    du_lieu_mau.nap(kho)

    dn = ManHinhDangNhap(kho)
    dn.resize(1440, 860)
    dn.show()
    QTest.qWait(900)
    dn.grab().save(str(ra / "00-dang-nhap.png"))
    kho.dang_nhap("chihuy", "123456")
    dn.close()

    cs = CuaSoChinh(kho)
    cs.resize(*KICH_THUOC)
    cs.show()

    def chup(ten: str, w=None):
        QTest.qWait(300)
        (w or cs).grab().save(str(ra / f"{ten}.png"))
        print("đã chụp", ten)

    qs = cs.man_hinh[0]
    chup("01-quan-so")
    for i, t in ((1, "02-quan-nhan"), (2, "03-bao-cao"), (3, "04-cai-dat")):
        cs.mo(i)
        chup(t)
    for t, hop in (("05-ghi-nguoi-vang", HopGhiVang(cs, kho, qs.ngay)),
                   ("06-danh-sach-vang", HopDanhSachVang(cs, kho, qs.ngay)),
                   ("07-cac-ngay-da-chot", HopSoChot(cs, kho)),
                   ("08-ho-so", HopHoSo(cs, kho, kho.danh_sach_quan_nhan()[0]))):
        hop.show()
        chup(t, hop)
        hop.close()
    kho.luu_nhan_xet(date.today(), "co_ton_tai", "Kiểm tra sáng: b1 còn 2 đồng chí dậy muộn, đã nhắc nhở.")
    cs.mo(0)
    qs.chot()
    chup("09-quan-so-da-chot")
    cs.close()
    kho.dong()
    app.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
