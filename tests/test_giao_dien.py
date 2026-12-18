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
    # sắp xếp danh sách quân nhân theo chức vụ: ct đứng đầu
    qn = cs.man_hinh[1]
    cs.mo(1, hieu_ung=False)
    qn.bang.sortByColumn(2, Qt.SortOrder.AscendingOrder)
    assert qn.bang.item(0, 2).text() == "ct"
    qn.bang.sortByColumn(6, Qt.SortOrder.DescendingOrder)  # nhập ngũ mới nhất lên đầu
    assert qn.bang.item(0, 6).text() == "03/2026"
    cs.close()
