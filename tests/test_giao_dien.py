"""Kiểm tra khói: dựng toàn bộ giao diện ở chế độ offscreen và mở lần lượt từng màn hình."""

from datetime import date

import pytest
from PySide6.QtCore import Qt

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)


def test_mo_tat_ca_man_hinh(kho):
    from chedongaytuan.du_lieu import du_lieu_mau
    from chedongaytuan.giao_dien.cua_so_chinh import CuaSoChinh
    from chedongaytuan.giao_dien.dang_nhap import ManHinhDangNhap
    from chedongaytuan.ung_dung import tao_app

    app = tao_app(["kiem-tra"])
    du_lieu_mau.nap(kho, date.today())
    dn = ManHinhDangNhap(kho)
    dn.o_ten.setText("chihuy")
    dn.o_mk.setText("123456")
    dang_vao = []
    dn.thanh_cong.connect(lambda: dang_vao.append(True))
    dn.dang_nhap()
    assert dang_vao

    cs = CuaSoChinh(kho)
    cs.resize(1440, 900)
    cs.show()
    for i in range(len(cs.man_hinh)):
        cs.mo(i, hieu_ung=False)
        app.processEvents()
    # bấm một ô kết quả chế độ ngày → đổi trạng thái
    mh = cs.man_hinh[3]
    cs.mo(3, hieu_ung=False)
    truoc = mh.bang.item(10, 3).data(0x0100)
    mh.bam_o(10, 3)
    assert mh.bang.item(10, 3).data(0x0100) != truoc
    # Treo quốc kỳ: liệt kê nhưng đại đội không thực hiện, bấm không đổi
    assert mh.bang.item(0, 3).data(0x0100) == "khong_ap_dung"
    mh.bam_o(0, 3)
    assert mh.bang.item(0, 3).data(0x0100) == "khong_ap_dung"
    # chuyển mùa từ thanh trên cùng
    mua = kho.mua_hien_tai()
    cs.chip_mua.bam.emit()
    assert kho.mua_hien_tai() != mua
    cs.chip_mua.bam.emit()
    assert kho.mua_hien_tai() == mua
    # sắp xếp danh sách quân nhân theo chức vụ: ct đứng đầu
    qn = cs.man_hinh[1]
    cs.mo(1, hieu_ung=False)
    qn.bang.sortByColumn(2, Qt.SortOrder.AscendingOrder)
    assert qn.bang.item(0, 2).text() == "ct"
    qn.bang.sortByColumn(6, Qt.SortOrder.DescendingOrder)  # nhập ngũ mới nhất lên đầu
    assert qn.bang.item(0, 6).text() == "03/2026"
    tieu_de = [qn.bang.horizontalHeaderItem(c).text() for c in range(qn.bang.columnCount())]
    assert "ĐẢNG VIÊN" not in tieu_de
    don_vi = {qn.bang.item(r, 3).text() for r in range(qn.bang.rowCount())}
    assert "a1 b1" in don_vi and "a.ĐL" in don_vi  # đơn vị nhỏ trước, lớn sau

    # lọc sang đơn vị khác: ô nhập phải hiện đúng hồ sơ của dòng đang chọn
    i_dl = 1 + [d["ky_hieu"] for d in qn._don_vi].index("a.ĐL")
    qn.bo_loc.chon = i_dl
    qn.bo_loc.doi.emit(i_dl)
    hang = qn.bang.currentRow()
    assert hang >= 0
    assert qn.o_ho_ten.text() == qn.bang.item(hang, 0).text()
    assert qn.o_don_vi.currentText() == "Tiểu đội Đại liên"

    # cột chức năng: thu gọn mặc định, mở khi lia chuột vào
    cot = cs.cot_trai
    cot.theo_chuot = False  # con trỏ ảo của chế độ offscreen có thể đang nằm trên cột
    cot.dat_mo(False, hieu_ung=False)
    assert cot.width() == cot.HEP
    cot.dat_mo(True, hieu_ung=False)
    assert cot.width() == cot.RONG
    cot.dat_mo(False, hieu_ung=False)

    # chốt quân số hôm nay
    qs = cs.man_hinh[2]
    cs.mo(2, hieu_ung=False)
    assert kho.lay_chot(date.today()) is None
    qs.chot()
    assert kho.lay_chot(date.today())["tong"] == 101
    assert qs.nut_chot.text().upper() == "CHỐT LẠI"
    cs.close()
