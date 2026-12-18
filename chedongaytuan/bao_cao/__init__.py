"""Báo cáo gửi cấp trên.

Mỗi mẫu (``mau.py``) lập một ``VanBanBaoCao`` (``mo_hinh.py``): phần đầu theo thể thức văn bản hành chính, các đề
mục, đoạn văn, bảng số liệu, biểu đồ, nơi nhận và chữ ký. Văn bản được kết xuất ra Excel (``excel.py``), Word
(``word.py``) và HTML để xem trước trên giao diện (``html.py``). Phông Times New Roman, cỡ chữ 14.

Khi đơn vị gửi biểu mẫu thống nhất, thêm lớp ``MauBaoCao`` mới vào ``mau.DANH_SACH``.
"""

from chedongaytuan.bao_cao.mo_hinh import (KY, Bang, BieuDo, Doan, DongNhom, Muc, ThamSoBaoCao,  # noqa: F401
                                           VanBanBaoCao)
from chedongaytuan.bao_cao.mau import (DANH_SACH, BaoCaoCheDoNgay, BaoCaoCheDoTuan, BaoCaoQuanSo,  # noqa: F401,E402
                                      BaoCaoTongHop, DanhSachQuanNhan, MauBaoCao, ThongKeCoCau)
