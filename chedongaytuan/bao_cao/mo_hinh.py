"""Mô hình văn bản báo cáo, dùng chung cho các bộ kết xuất Excel, Word và bản xem trước.

Một báo cáo (``VanBanBaoCao``) gồm phần đầu theo thể thức văn bản hành chính (cơ quan cấp trên, đơn vị, số,
quốc hiệu – tiêu ngữ, địa danh – ngày tháng, tên loại và trích yếu) và một dãy khối nội dung:

- ``Muc``     – đề mục ("I. TÌNH HÌNH QUÂN SỐ"),
- ``Doan``    – đoạn văn; đặt chữ đậm bằng ``**...**``,
- ``Bang``    – bảng số liệu (tiêu đề cột 1 hoặc 2 tầng, dòng nhóm, dòng cộng, kiểu từng cột),
- ``BieuDo``  – biểu đồ cột (Excel vẽ biểu đồ thật; Word / xem trước vẽ thanh ngang bằng ô bảng).

Cuối văn bản là "Nơi nhận" và khối chữ ký.
"""

from __future__ import annotations

import re
from calendar import monthrange
from dataclasses import dataclass, field
from datetime import date, timedelta

KY = {"ngay": "Ngày", "tuan": "Tuần", "thang": "Tháng"}

# Kiểu cột của Bang: quyết định căn lề, định dạng số và tô màu.
#   stt | chu | so | ti_le (số 0..1, tô màu đạt / chưa đạt) | phan_tram (số 0..1, không tô màu)
#   | trang_thai (mã hoan_thanh...) | ngay (chuỗi ngày)
KIEU_COT = ("stt", "chu", "so", "ti_le", "phan_tram", "trang_thai", "ngay")

KY_HIEU_TT = {"hoan_thanh": "HT", "chua_hoan_thanh": "CHT", "khong_thuc_hien": "KTH", "chua_cap_nhat": "–",
              "khong_ap_dung": "×"}
# Màu nền nhạt (in đen trắng vẫn đọc được chữ) cho trạng thái và tỷ lệ.
NEN_TT = {"hoan_thanh": "E2EFD9", "chua_hoan_thanh": "FCE4C4", "khong_thuc_hien": "F8CBC2",
          "chua_cap_nhat": "FFFFFF", "khong_ap_dung": "EDEDED"}
NEN_TIEU_DE = "D9D9D9"
NEN_NHOM = "F2F2F2"


def nen_ti_le(t: float | None) -> str | None:
    if t is None:
        return None
    return "E2EFD9" if t >= 0.9 else ("FFF2CC" if t >= 0.8 else "F8CBC2")


def so_vn(x: float, le: int = 1) -> str:
    """Số kiểu Việt Nam: dấu phẩy thập phân."""
    return f"{x:.{le}f}".replace(".", ",")


def ti_le_vn(t: float | None, le: int = 1) -> str:
    return "–" if t is None else f"{so_vn(100 * t, le)}%"


def tach_dam(van_ban: str) -> list[tuple[str, bool]]:
    """"Có mặt **92** đ/c" → [("Có mặt ", False), ("92", True), (" đ/c", False)]."""
    phan = re.split(r"(\*\*.+?\*\*)", van_ban)
    return [(p[2:-2], True) if p.startswith("**") and p.endswith("**") else (p, False) for p in phan if p]


# ------------------------------------------------------------------------------------------------- khối nội dung
@dataclass
class Muc:
    tieu_de: str


@dataclass
class Doan:
    noi_dung: str
    thut_dau: bool = True     # thụt đầu dòng 1 cm
    nghieng: bool = False
    can_giua: bool = False


class DongNhom(str):
    """Dòng nhóm trong bảng (gộp hết các cột), ví dụ "C bộ – Ban chỉ huy đại đội (5 đồng chí)"."""


@dataclass
class Bang:
    cot: list[str]
    hang: list
    kieu: list[str] | None = None            # mỗi cột một kiểu trong KIEU_COT
    hang_tong: list | None = None
    nhom_cot: list[tuple[str, int]] | None = None  # tiêu đề tầng trên: (tên, số cột gộp); "" = gộp dọc
    do_rong: list[float] | None = None       # tỷ lệ bề rộng tương đối từng cột
    chu_thich: str = ""                      # dòng nghiêng dưới bảng

    def kieu_cua(self, c: int) -> str:
        if self.kieu and c < len(self.kieu):
            return self.kieu[c]
        return "chu"


@dataclass
class BieuDo:
    tieu_de: str
    nhan: list[str]
    gia_tri: list[float]
    don_vi: str = "%"          # "%" (giá trị 0..1) hoặc chữ đơn vị cho số đếm
    ten_chuoi: str = ""


# ------------------------------------------------------------------------------------------------- tham số & văn bản
@dataclass
class ThamSoBaoCao:
    ky: str = "ngay"  # ngay | tuan | thang
    ngay: date = field(default_factory=date.today)
    so_van_ban: str = ""            # để trống: in "Số:      /BC-c1" để ghi tay
    dia_danh: str = ""
    ngay_ky: date | None = None     # ngày ghi trên văn bản; mặc định hôm nay
    chuc_vu_ky: str = "ĐẠI ĐỘI TRƯỞNG"
    nguoi_ky: str = ""
    noi_nhan: list[str] | None = None
    nguoi_lap: str = ""             # giữ để tương thích, không in

    def khoang(self) -> tuple[date, date]:
        if self.ky == "tuan":
            dau = self.ngay - timedelta(days=self.ngay.weekday())
            return dau, dau + timedelta(days=6)
        if self.ky == "thang":
            return self.ngay.replace(day=1), self.ngay.replace(day=monthrange(self.ngay.year, self.ngay.month)[1])
        return self.ngay, self.ngay

    def mo_ta_ky(self) -> str:
        tu, den = self.khoang()
        if self.ky == "ngay":
            return f"ngày {tu:%d/%m/%Y}"
        if self.ky == "tuan":
            return f"tuần {tu.isocalendar()[1]} (từ ngày {tu:%d/%m} đến ngày {den:%d/%m/%Y})"
        return f"tháng {tu:%m/%Y}"


@dataclass
class VanBanBaoCao:
    ma: str
    trich_yeu: str                  # dòng dưới chữ "BÁO CÁO", ví dụ "Quân số ngày 18/12/2026"
    cap_tren: str
    don_vi: str
    ky_hieu_don_vi: str
    khoi: list = field(default_factory=list)
    ten_loai: str = "BÁO CÁO"
    ngang: bool = False             # trang nằm ngang (bảng nhiều cột)

    # ---- dòng phần đầu, tính từ tham số
    def dong_so(self, ts: ThamSoBaoCao) -> str:
        return f"Số: {ts.so_van_ban}" if ts.so_van_ban else f"Số:        /BC-{self.ky_hieu_don_vi}"

    @staticmethod
    def dong_ngay(ts: ThamSoBaoCao) -> str:
        n = ts.ngay_ky or date.today()
        dia = ts.dia_danh.strip() or "……………"
        return f"{dia}, ngày {n.day:02d} tháng {n.month:02d} năm {n.year}"

    def noi_nhan(self, ts: ThamSoBaoCao) -> list[str]:
        ds = ts.noi_nhan if ts.noi_nhan is not None else [self.cap_tren or "Cấp trên", f"Lưu: VT, {self.ky_hieu_don_vi}"]
        return [f"- {x}{'.' if i == len(ds) - 1 else ';'}" for i, x in enumerate(ds)]

    # ---- tiện ích cho kiểm thử / xem trước
    def bang(self) -> list[Bang]:
        return [k for k in self.khoi if isinstance(k, Bang)]
