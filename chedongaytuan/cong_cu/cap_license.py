"""Tạo key bản quyền cho máy khách. Chỉ chạy trên máy của người cung cấp phần mềm.

Mở cửa sổ:   bấm đúp cap-license.bat, hoặc  python -m chedongaytuan.cong_cu.cap_license
Dòng lệnh:   python -m chedongaytuan.cong_cu.cap_license --uuid <UUID> --ra license.key

Lần đầu chạy, công cụ sinh một cặp khoá. Khoá bí mật nằm ngoài thư mục mã nguồn, không bao giờ đưa lên GitHub hay gửi
cho khách. Mất khoá này thì không cấp thêm được key cho các bản đã gửi: hãy chép thư mục đó ra USB cất riêng.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import secrets
import sys
from datetime import datetime
from pathlib import Path

from chedongaytuan.nghiep_vu import ban_quyen as bq

TEN_THU_MUC = "QuanLyCheDoNgayTuan-CapLicense"
TEP_BI_MAT = "khoa-bi-mat.txt"
TEP_SO = "da-cap.csv"
MO_DUN_CONG_KHAI = Path(__file__).resolve().parents[1] / "khoa_cong_khai.py"


def thu_muc_bi_mat() -> Path:
    goc = os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share"
    thu_muc = Path(goc) / TEN_THU_MUC
    thu_muc.mkdir(parents=True, exist_ok=True)
    return thu_muc


def doc_bi_mat(thu_muc: Path) -> bytes:
    """Đọc khoá bí mật, chưa có thì sinh mới. Không bao giờ ghi đè khoá đã có."""
    tep = thu_muc / TEP_BI_MAT
    if not tep.exists():
        with tep.open("x", encoding="ascii") as f:
            f.write(secrets.token_hex(32))
    bi_mat = bytes.fromhex(tep.read_text(encoding="ascii").strip())
    if len(bi_mat) != 32:
        raise ValueError(f"Tệp khoá bí mật bị hỏng: {tep}")
    return bi_mat


def _mo_rong(bi_mat: bytes) -> tuple[int, bytes]:
    bam = hashlib.sha512(bi_mat).digest()
    so = int.from_bytes(bam[:32], "little")
    return so & ((1 << 254) - 8) | (1 << 254), bam[32:]


def khoa_cong_khai(bi_mat: bytes) -> bytes:
    return bq.nen(bq.nhan_diem(_mo_rong(bi_mat)[0], bq.GOC))


def ky(bi_mat: bytes, noi_dung: bytes) -> bytes:
    """Ký Ed25519 theo RFC 8032."""
    so, dau = _mo_rong(bi_mat)
    cong_khai = khoa_cong_khai(bi_mat)
    r = bq.so_bam(dau + noi_dung)
    diem = bq.nen(bq.nhan_diem(r, bq.GOC))
    k = bq.so_bam(diem + cong_khai + noi_dung)
    return diem + ((r + k * so) % bq.BAC).to_bytes(32, "little")


def tao_key(bi_mat: bytes, uuid: str) -> str:
    if not bq.chuan_uuid(uuid):
        raise ValueError("Mã máy chưa đúng mẫu, ví dụ 4C4C4544-0051-3510-8052-B4C04F4A3732.")
    return bq.viet_key(ky(bi_mat, bq.thong_diep(uuid)))


def ghi_khoa_cong_khai(bi_mat: bytes, tep: Path = MO_DUN_CONG_KHAI) -> None:
    """Ghi khoá công khai vào mã nguồn để đóng gói cùng phần mềm."""
    tep.write_text(f'"""Tệp tự sinh khi đóng gói, không sửa tay."""\n\nKHOA = "{khoa_cong_khai(bi_mat).hex()}"\n',
                   encoding="utf-8")


def ghi_so(thu_muc: Path, khach: str, uuid: str, key: str) -> None:
    """Ghi sổ các key đã cấp, mở được bằng Excel."""
    tep = thu_muc / TEP_SO
    moi = not tep.exists()
    with tep.open("a", encoding="utf-8-sig" if moi else "utf-8", newline="") as f:
        so = csv.writer(f)
        if moi:
            so.writerow(("Thời gian", "Khách hàng", "UUID", "Key"))
        so.writerow((f"{datetime.now():%d/%m/%Y %H:%M}", khach, bq.chuan_uuid(uuid), key))


def tao_cua_so(thu_muc: Path, bi_mat: bytes):
    """Cửa sổ cấp key (cần gọi ``tao_app`` trước)."""
    from PySide6.QtCore import Qt, QUrl
    from PySide6.QtGui import QDesktopServices
    from PySide6.QtWidgets import QApplication, QFileDialog, QHBoxLayout, QLineEdit, QPlainTextEdit, QVBoxLayout, QWidget

    from chedongaytuan.giao_dien import am_thanh, thong_bao
    from chedongaytuan.giao_dien.chu_de import Mau, phong, phong_tieu_de
    from chedongaytuan.giao_dien.thanh_phan import Nut, The, nhan, truong

    cs = QWidget()
    cs.setObjectName("nen")
    cs.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
    cs.setWindowTitle("Cấp key bản quyền")
    cs.resize(820, 660)
    bo = QVBoxLayout(cs)
    bo.setContentsMargins(28, 24, 28, 24)
    bo.setSpacing(12)
    bo.addWidget(nhan("Cấp key bản quyền", phong_tieu_de(32)))
    bo.addWidget(nhan("Khách mở phần mềm lần đầu sẽ thấy mã máy (UUID). Dán mã đó vào đây để tạo key cho đúng máy đó.",
                      phong(15), Mau.CHU_PHU, True))
    the = The()
    f = the.noi_dung
    cs.o_uuid, cs.o_khach, cs.o_key = QLineEdit(), QLineEdit(), QPlainTextEdit()
    cs.o_uuid.setPlaceholderText("4C4C4544-0051-3510-8052-B4C04F4A3732")
    cs.o_key.setReadOnly(True)
    cs.o_key.setFont(phong(15))
    cs.o_key.setPlaceholderText("Key hiện ở đây")
    cs.o_key.setMinimumHeight(110)
    f.addWidget(truong("Mã máy (UUID) của khách", cs.o_uuid))
    f.addWidget(truong("Tên khách hàng (để tự theo dõi)", cs.o_khach))
    f.addWidget(truong("Key", cs.o_key))
    cs.trang_thai = nhan("", phong(15), Mau.CHU_PHU, True)
    f.addWidget(cs.trang_thai)
    bo.addWidget(the, 1)
    bo.addWidget(nhan("Hãy chép thư mục khoá bí mật ra USB cất riêng. Mất khoá này thì không cấp thêm được key cho các bản "
                      "đã gửi khách.", phong(14), Mau.CAM, True))

    nut_tm = Nut("Mở thư mục khoá và sổ cấp", "phu", "thu_muc")
    nut_chep, nut_luu = Nut("Sao chép", "phu", "sao_chep"), Nut("Lưu tệp key", "phu", "tai_ve")
    nut_tao = Nut("Tạo key", "chinh", "khoa")

    def xoa_key():
        cs.o_key.clear()
        for n in (nut_chep, nut_luu):
            n.setEnabled(False)

    def tao():
        try:
            key = tao_key(bi_mat, cs.o_uuid.text())
        except ValueError as loi:
            xoa_key()
            thong_bao.bao(cs, "canh_bao", "Chưa tạo được key", str(loi))
            return
        cs.o_key.setPlainText(key)
        for n in (nut_chep, nut_luu):
            n.setEnabled(True)
        try:
            ghi_so(thu_muc, cs.o_khach.text().strip(), cs.o_uuid.text(), key)
            cs.trang_thai.setText("Đã tạo key và ghi vào sổ. Gửi khách dòng key trên hoặc tệp key.")
            am_thanh.phat("thanh_cong")
        except OSError:
            cs.trang_thai.setText("Đã tạo key nhưng chưa ghi được sổ, tệp da-cap.csv có thể đang mở trong Excel.")
            am_thanh.phat("canh_bao")

    def chep():
        QApplication.clipboard().setText(cs.o_key.toPlainText())
        cs.trang_thai.setText("Đã sao chép key.")

    def luu():
        duong, _ = QFileDialog.getSaveFileName(cs, "Lưu tệp key", "license.key", "Tệp key (*.key)")
        if duong:
            Path(duong).write_text(cs.o_key.toPlainText(), encoding="utf-8")
            cs.trang_thai.setText(f"Đã lưu {duong}")

    nut_tm.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(thu_muc))))
    nut_chep.clicked.connect(chep)
    nut_luu.clicked.connect(luu)
    nut_tao.clicked.connect(tao)
    cs.tao = tao
    cs.o_uuid.textChanged.connect(xoa_key)
    cs.o_uuid.returnPressed.connect(tao)
    xoa_key()
    chan = QHBoxLayout()
    chan.setSpacing(12)
    chan.addWidget(nut_tm)
    chan.addStretch(1)
    for n in (nut_chep, nut_luu, nut_tao):
        chan.addWidget(n)
    bo.addLayout(chan)
    return cs


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ts = argparse.ArgumentParser(description="Tạo key bản quyền cho máy khách.")
    ts.add_argument("--uuid", help="mã máy của khách; bỏ trống thì mở cửa sổ")
    ts.add_argument("--khach", default="", help="tên khách hàng để ghi sổ")
    ts.add_argument("--ra", type=Path, help="tệp lưu key")
    ts = ts.parse_args()
    thu_muc = thu_muc_bi_mat()
    bi_mat = doc_bi_mat(thu_muc)
    if not ts.uuid:
        from chedongaytuan.ung_dung import tao_app

        app = tao_app([sys.argv[0]])
        cs = tao_cua_so(thu_muc, bi_mat)
        cs.show()
        return app.exec()
    try:
        key = tao_key(bi_mat, ts.uuid)
    except ValueError as loi:
        print(loi)
        return 1
    ghi_so(thu_muc, ts.khach, ts.uuid, key)
    if ts.ra:
        ts.ra.write_text(key, encoding="utf-8")
    print(key)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
