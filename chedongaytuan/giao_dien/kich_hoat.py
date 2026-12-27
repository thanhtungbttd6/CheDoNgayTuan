"""Màn hình nhập key bản quyền ở lần mở đầu tiên trên máy khách."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QEventLoop, Qt
from PySide6.QtWidgets import QApplication, QFileDialog, QHBoxLayout, QLineEdit, QPlainTextEdit, QVBoxLayout, QWidget

from chedongaytuan.giao_dien import am_thanh, thong_bao
from chedongaytuan.giao_dien.chu_de import Mau, phong, phong_tieu_de
from chedongaytuan.giao_dien.thanh_phan import Logo, Nut, The, nhan, truong

GIUA = Qt.AlignmentFlag.AlignHCenter


class ManHinhKichHoat(QWidget):
    """``kiem_tra`` nhận key và trả về đúng hay sai, ``luu`` lưu key đã đúng."""

    def __init__(self, uuid: str, kiem_tra: Callable[[str], bool], luu: Callable[[str], object], key_cu_sai: bool = False):
        super().__init__()
        self._kiem_tra, self._luu = kiem_tra, luu
        self.da_kich_hoat = False
        self._vong = QEventLoop(self)
        self.setObjectName("nen")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.setWindowTitle("Kích hoạt phần mềm")
        self.setMinimumSize(800, 600)
        self.resize(960, 680)
        bo = QVBoxLayout(self)
        bo.setContentsMargins(24, 16, 24, 16)
        bo.setSpacing(4)
        bo.addStretch(1)
        bo.addWidget(Logo(52), 0, GIUA)
        bo.addSpacing(6)
        bo.addWidget(nhan("Kích hoạt phần mềm", phong_tieu_de(32)), 0, GIUA)
        bo.addWidget(nhan("Mỗi key dùng cho một máy. Chỉ cần kích hoạt một lần, không cần mạng.", phong(16), Mau.CHU_PHU),
                     0, GIUA)
        bo.addSpacing(12)

        the = The()
        the.setFixedWidth(700)
        f = the.noi_dung
        self.o_uuid = QLineEdit(uuid or "Không đọc được mã của máy này")
        self.o_uuid.setReadOnly(True)
        self.nut_chep = Nut("Sao chép", "phu", "sao_chep")
        self.nut_chep.setEnabled(bool(uuid))
        self.nut_chep.clicked.connect(self.sao_chep)
        hang_uuid = QWidget()
        h = QHBoxLayout(hang_uuid)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(10)
        h.addWidget(self.o_uuid, 1)
        h.addWidget(self.nut_chep)
        f.addWidget(truong("Bước 1. Gửi mã máy (UUID) này cho người cung cấp phần mềm", hang_uuid))
        self.o_key = QPlainTextEdit()
        self.o_key.setFont(phong(15))
        self.o_key.setPlaceholderText("Dán key vào đây")
        self.o_key.setFixedHeight(96)
        self.o_key.setTabChangesFocus(True)
        self.o_key.textChanged.connect(self._go)
        f.addWidget(truong("Bước 2. Dán key nhận được, hoặc chọn tệp key", self.o_key))
        self.loi = nhan("", phong(15), Mau.DO, True)
        self.loi.setMinimumHeight(44)
        self.loi.setAlignment(Qt.AlignmentFlag.AlignTop)
        if key_cu_sai:
            self.loi.setText("Key đang lưu không đúng với máy này. Hãy gửi mã máy ở trên để nhận key mới.")
        f.addWidget(self.loi)
        chan = QHBoxLayout()
        chan.setSpacing(12)
        nut_tep = Nut("Chọn tệp key", "phu", "thu_muc")
        nut_tep.clicked.connect(self._chon_tep)
        nut_thoat = Nut("Thoát", "phu")
        nut_thoat.clicked.connect(self.close)
        self.nut_kich_hoat = Nut("Kích hoạt", "chinh", "khoa")
        self.nut_kich_hoat.setEnabled(False)
        self.nut_kich_hoat.clicked.connect(self.kich_hoat)
        chan.addWidget(nut_tep)
        chan.addStretch(1)
        chan.addWidget(nut_thoat)
        chan.addWidget(self.nut_kich_hoat)
        f.addLayout(chan)
        bo.addWidget(the, 0, GIUA)
        bo.addStretch(1)

    def chay(self) -> bool:
        """Chờ tới khi kích hoạt xong hoặc người dùng đóng cửa sổ."""
        app = QApplication.instance()
        app.setQuitOnLastWindowClosed(False)
        self.show()
        am_thanh.phat("thong_tin")
        self._vong.exec()
        app.setQuitOnLastWindowClosed(True)
        return self.da_kich_hoat

    def closeEvent(self, e):
        self._vong.quit()
        super().closeEvent(e)

    def _go(self):
        self.loi.setText("")
        self.nut_kich_hoat.setEnabled(bool(self.o_key.toPlainText().strip()))

    def sao_chep(self):
        QApplication.clipboard().setText(self.o_uuid.text())
        self.nut_chep.setText("Đã sao chép")

    def _chon_tep(self):
        duong, _ = QFileDialog.getOpenFileName(self, "Chọn tệp key", "", "Tệp key (*.key *.txt)")
        if duong:
            self.mo_tep(Path(duong))

    def mo_tep(self, duong: Path):
        try:
            self.o_key.setPlainText(duong.read_text(encoding="utf-8-sig").strip())
        except (OSError, UnicodeDecodeError):
            self._bao_loi("Không đọc được tệp này.")
            return
        self.kich_hoat()

    def _bao_loi(self, chu: str):
        self.loi.setText(chu)
        am_thanh.phat("loi")

    def kich_hoat(self):
        key = self.o_key.toPlainText().strip()
        if not self._kiem_tra(key):
            self._bao_loi("Key không đúng với máy này. Kiểm tra đã dán đủ key và đã gửi đúng mã máy ở trên.")
            return
        try:
            self._luu(key)
        except OSError as loi:
            self._bao_loi(f"Không lưu được key: {loi.strerror or loi}")
            return
        self.da_kich_hoat = True
        thong_bao.bao(self, "thanh_cong", "Kích hoạt thành công",
                      "Phần mềm đã được kích hoạt cho máy này. Cảm ơn đồng chí đã tin dùng.", ("Tiếp tục",))
        self.close()
