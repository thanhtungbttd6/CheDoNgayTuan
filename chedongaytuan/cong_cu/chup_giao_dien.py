"""Chụp ảnh toàn bộ màn hình giao diện với dữ liệu mẫu (dữ liệu tạm, không đụng dữ liệu thật).

    python -m chedongaytuan.cong_cu.chup_giao_dien [thư mục ảnh]      (mặc định: anh-giao-dien)

Mặc định chạy ẩn (offscreen), không mở cửa sổ.
"""

from __future__ import annotations

import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path

os.environ.setdefault("CDNT_THU_MUC_DU_LIEU", tempfile.mkdtemp(prefix="cdnt-"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtTest import QTest  # noqa: E402  (nạp sau khi đặt biến môi trường)

from chedongaytuan.ung_dung import tao_app  # noqa: E402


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

    bay_gio = datetime.now().replace(hour=9, minute=42, second=17)
    kho = Kho(duong_dan_csdl())
    du_lieu_mau.nap(kho, bay_gio.date(), bay_gio)

    dn = ManHinhDangNhap(kho)
    dn.resize(1440, 860)
    dn.show()
    dn.gioi_thieu.minh_hoa.dat_thoi_diem(0.62)  # dừng hình minh hoạ ở lúc đã đánh dấu gần hết
    QTest.qWait(900)
    dn.grab().save(str(ra / "00-dang-nhap.png"))
    kho.dang_nhap("chihuy", "123456")
    dn.close()

    cs = CuaSoChinh(kho)
    cs.bay_gio_co_dinh = bay_gio
    for mh in cs.man_hinh:
        if hasattr(mh, "bay_gio_co_dinh"):
            mh.bay_gio_co_dinh = bay_gio
    cs.cot_trai.theo_chuot = False
    cs.resize(1600, 1000)
    cs.show()
    cs.cap_nhat_thanh_tren()
    ten = ["01-tong-quan", "02-quan-nhan", "03-quan-so", "04-che-do-ngay", "05-che-do-tuan", "06-bao-cao", "07-danh-muc"]
    for i, t in enumerate(ten):
        cs.mo(i, hieu_ung=False)
        QTest.qWait(1100)
        cs.grab().save(str(ra / f"{t}.png"))
        print("đã chụp", t)
    # cột chức năng khi lia chuột vào (mở rộng đè lên nội dung)
    cs.mo(1, hieu_ung=False)
    cs.cot_trai.mo_rong_co_dinh = True
    cs.cot_trai.dat_mo(True, hieu_ung=False)
    QTest.qWait(400)
    cs.grab().save(str(ra / "08-cot-chuc-nang-mo-rong.png"))
    print("đã chụp 08-cot-chuc-nang-mo-rong")
    cs.close()
    kho.dong()
    app.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
