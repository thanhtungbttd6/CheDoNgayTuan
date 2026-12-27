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

from PySide6.QtGui import QPainter  # noqa: E402  (nạp sau khi đặt biến môi trường)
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

    from chedongaytuan.cau_hinh import duong_dan_csdl, thu_muc_du_lieu
    from chedongaytuan.cong_cu.cap_license import tao_cua_so, tao_key
    from chedongaytuan.du_lieu import du_lieu_mau
    from chedongaytuan.du_lieu.kho import Kho
    from chedongaytuan.giao_dien.chao_mung import HopChaoMung
    from chedongaytuan.giao_dien.cua_so_chinh import CuaSoChinh
    from chedongaytuan.giao_dien.dang_nhap import ManHinhDangNhap
    from chedongaytuan.giao_dien.man_hinh.hop_thoai import HopDanhSachVang, HopGhiVang, HopSoChot
    from chedongaytuan.giao_dien.man_hinh.quan_nhan import HopHoSo
    from chedongaytuan.giao_dien.kich_hoat import ManHinhKichHoat
    from chedongaytuan.giao_dien.thong_bao import HopThongBao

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
    cs.nhac_khi_thoat = False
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

    def chup_hop(ten: str, hop):
        """Chụp cả cửa sổ (đã tối đi) cùng hộp thoại nằm trên."""
        hop.show()
        QTest.qWait(600)
        cha = hop.parentWidget()
        anh, the = cha.grab(), hop.grab()
        p = QPainter(anh)
        p.drawPixmap((cha.width() - hop.width()) // 2, (cha.height() - hop.height()) // 2, the)
        p.end()
        anh.save(str(ra / f"{ten}.png"))
        hop.close()
        print("đã chụp", ten)

    chup_hop("10-chao-mung", HopChaoMung(cs, kho))
    chup_hop("11-canh-bao", HopThongBao(cs, "canh_bao", "Hôm nay chưa chốt quân số",
                                        "Dữ liệu đã nhập vẫn được lưu. Đồng chí muốn thoát mà chưa chốt?", ("Ở lại", "Thoát"), 0))
    chup_hop("12-da-chot", HopThongBao(cs, "chot", f"Đã chốt ngày {date.today():%d/%m/%Y}",
                                       "Có mặt 92/101, vắng 9.", ("Đóng", "Xuất báo cáo")))
    chup_hop("13-loi", HopThongBao(cs, "loi", "Không xuất được báo cáo", "Kiểm tra ổ đĩa còn chỗ trống rồi thử lại."))
    chup_hop("14-xoa", HopThongBao(cs, "xoa", "Xoá lần vắng mặt", "Xoá lần vắng mặt này của Chiến sĩ B1-01?",
                                   ("Không xoá", "Xoá"), 0))
    cs.mo(3)
    cs.man_hinh[3].chon_phan.bam(4)
    chup("15-cai-dat-phan-mem")
    kh = ManHinhKichHoat("4C4C4544-0051-3510-8052-B4C04F4A3732", lambda _: False, lambda _: None)
    kh.o_key.setPlainText("ABCDEF-GHIJKL")
    kh.kich_hoat()
    kh.show()
    chup("16-kich-hoat", kh)
    kh.close()
    cap = tao_cua_so(ra, b"1" * 32)  # khoá giả chỉ để chụp ảnh
    cap.o_uuid.setText("4C4C4544-0051-3510-8052-B4C04F4A3732")
    cap.o_key.setPlainText(tao_key(b"1" * 32, cap.o_uuid.text()))
    cap.show()
    chup("17-cap-key", cap)
    cap.close()
    kho_moi = Kho(thu_muc_du_lieu() / "moi.db")  # lời chào khi chưa có quân nhân nào
    kho_moi.khoi_tao("Đại đội 1", "c1", "Tiểu đoàn 1")
    kho_moi.nguoi_dung = {"ho_ten": "Đại úy Nguyễn Văn Chỉ"}
    chup_hop("18-chao-mung-lan-dau", HopChaoMung(cs, kho_moi))
    kho_moi.dong()
    kho.luu_nhan_xet(date.today(), "co_ton_tai", "Kiểm tra sáng: b1 còn 2 đồng chí dậy muộn, đã nhắc nhở.")
    cs.mo(0)
    kho.chot_quan_so(date.today())
    qs.lam_moi()
    chup("09-quan-so-da-chot")
    cs.close()
    kho.dong()
    app.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
