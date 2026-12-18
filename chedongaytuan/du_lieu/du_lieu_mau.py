"""Dữ liệu mẫu để chạy thử / chụp giao diện. Chỉ dùng tên giả, không có dữ liệu thật."""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta

from chedongaytuan.du_lieu.kho import Kho

_QUE = ["Hà Nội", "Nam Định", "Thái Bình", "Nghệ An", "Thanh Hóa", "Hải Phòng", "Bắc Ninh", "Phú Thọ",
        "Hà Tĩnh", "Hưng Yên", "Ninh Bình", "Vĩnh Phúc"]
# Họ tên ghép ngẫu nhiên – tên giả, không phải người thật.
_HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ", "Ngô", "Dương", "Lý"]
_DEM = ["Văn", "Đức", "Minh", "Quang", "Hữu", "Thành", "Công", "Xuân", "Ngọc", "Trọng"]
_TEN = ["An", "Bình", "Cường", "Dũng", "Đạt", "Hải", "Hiếu", "Hùng", "Khánh", "Long", "Mạnh", "Nam", "Phong",
        "Quân", "Sơn", "Tâm", "Thắng", "Toàn", "Trung", "Tuấn", "Việt", "Vinh", "Hoàng", "Kiên", "Lâm", "Nghĩa"]

NHAP_NGU_CS = date(2026, 3, 1)       # chiến sĩ: 03/2026
NHAP_NGU_CAN_BO_A = date(2025, 2, 1)  # at, kđt, y tá: 02/2025


def nap(kho: Kho, hom_nay: date | None = None, bay_gio: datetime | None = None, hat_giong: int = 7) -> None:
    """Nạp một đại đội mẫu (C bộ, b1–b3, a.CO60mm, a.ĐL – 101 quân nhân), vắng mặt và kết quả chế độ gần đây."""
    rd = random.Random(hat_giong)
    hom_nay = hom_nay or date.today()
    bay_gio = bay_gio or datetime.now()
    if not kho.da_khoi_tao:
        kho.khoi_tao("Đại đội 1", "c1", "Tiểu đoàn 1")
    if not kho.co_tai_khoan():
        kho.tao_tai_khoan("chihuy", "123456", "Đại úy Nguyễn Văn Chỉ", "Đại úy", "Đại đội trưởng")
    if kho.danh_sach_quan_nhan():
        return

    don_vi = kho.don_vi_con()
    theo_ky_hieu = {d["ky_hieu"]: d for d in don_vi}
    da_dung: set[str] = set()

    def ten_gia() -> str:
        while True:
            t = f"{rd.choice(_HO)} {rd.choice(_DEM)} {rd.choice(_TEN)}"
            if t not in da_dung:
                da_dung.add(t)
                return t

    def qn(cap_bac, chuc_vu, doi_tuong, ky_hieu, nam_sinh, nhap_ngu, tieu_doi=None, du=True, dang_vien=None):
        return kho.luu_quan_nhan({
            "ho_ten": ten_gia(), "cap_bac": cap_bac, "chuc_vu": chuc_vu, "doi_tuong": doi_tuong,
            "don_vi_id": theo_ky_hieu[ky_hieu]["id"], "tieu_doi": tieu_doi,
            "ngay_sinh": date(nam_sinh, rd.randint(1, 12), rd.randint(1, 28)).isoformat() if du else None,
            "ngay_nhap_ngu": nhap_ngu.isoformat() if du else None,
            "que_quan": rd.choice(_QUE),
            "dang_vien": int(dang_vien if dang_vien is not None else doi_tuong == "si_quan"),
            "trang_thai": "dang_cong_tac", "ghi_chu": None,
        })

    def cs(ky_hieu, tieu_doi=None):
        qn(rd.choice(["Binh nhì", "Binh nhì", "Binh nhất"]), "cs", "hsq_bs", ky_hieu, rd.choice([2006, 2007]),
           NHAP_NGU_CS, tieu_doi, du=rd.random() > 0.04)

    # Ban chỉ huy đại đội (C bộ)
    qn("Đại úy", "ct", "si_quan", "C bộ", 1990, date(2008, 9, 1))
    qn("Thượng úy", "pct", "si_quan", "C bộ", 1993, date(2011, 9, 1))
    qn("Đại úy", "ctv", "si_quan", "C bộ", 1991, date(2009, 9, 1))
    qn("Thượng úy", "ctv/p", "si_quan", "C bộ", 1994, date(2012, 9, 1))
    qn("Hạ sĩ", "y tá", "hsq_bs", "C bộ", 2005, NHAP_NGU_CAN_BO_A, dang_vien=False)

    # 3 trung đội bộ binh: 1 bt + 3 tiểu đội × (1 at + 8 cs) = 28 người
    for kh, nam_bt in (("b1", 1999), ("b2", 2000), ("b3", 1998)):
        qn(rd.choice(["Thiếu úy", "Trung úy"]), "bt", "si_quan", kh, nam_bt, date(nam_bt + 18, 9, 1))
        for a in ("a1", "a2", "a3"):
            qn(rd.choice(["Hạ sĩ", "Trung sĩ"]), "at", "hsq_bs", kh, 2005, NHAP_NGU_CAN_BO_A, a,
               dang_vien=rd.random() < 0.3)
            for _ in range(8):
                cs(kh, a)

    # 2 tiểu đội hỏa lực: 1 kđt + 5 cs = 6 người
    for kh in ("a.CO60mm", "a.ĐL"):
        qn(rd.choice(["Hạ sĩ", "Trung sĩ"]), "kđt", "hsq_bs", kh, 2005, NHAP_NGU_CAN_BO_A, dang_vien=rd.random() < 0.3)
        for _ in range(5):
            cs(kh)

    ds = kho.danh_sach_quan_nhan()
    chien_si = [q for q in ds if q["chuc_vu"] == "cs"]
    vang_mau = [("phep", -3, 6), ("phep", -1, 9), ("tranh_thu", 0, 1), ("om", -1, 1), ("di_vien", -4, None),
                ("cong_tac", -2, 5), ("hoc_tap", -30, 60), ("phep", -2, 4), ("om", 0, 0)]
    for ly_do, tu, den in vang_mau:
        q = rd.choice(chien_si)
        chien_si.remove(q)
        kho.them_vang(q["id"], ly_do, hom_nay + timedelta(days=tu),
                      hom_nay + timedelta(days=den) if den is not None else None)

    # Kết quả chế độ: các ngày trước đầy đủ, hôm nay cập nhật tới giờ hiện tại.
    from chedongaytuan.nghiep_vu.thong_ke import da_qua_gio

    che_do_ngay = kho.danh_sach_che_do("ngay")
    che_do_tuan = kho.danh_sach_che_do("tuan")
    dau_tuan = hom_nay - timedelta(days=hom_nay.weekday())
    for lui in range(6, -1, -1):
        ngay = hom_nay - timedelta(days=lui)
        for cd in che_do_ngay + [c for c in che_do_tuan if c["thu"] == ngay.weekday()]:
            if not cd["dai_doi_thuc_hien"]:
                continue
            cuoi = cd["khung_gio"][-1]
            if lui == 0 and not da_qua_gio(cuoi["ket_thuc"], bay_gio.time(), cuoi["bat_dau"]):
                continue
            for dv in don_vi:
                if lui == 0 and rd.random() < 0.12:
                    continue  # để lại vài ô chưa cập nhật cho phần nhắc việc
                r = rd.random()
                tt = "hoan_thanh" if r < 0.86 else ("chua_hoan_thanh" if r < 0.96 else "khong_thuc_hien")
                kho.luu_ket_qua(ngay, cd["id"], dv["id"], tt,
                                noi_dung_khac_phuc="Nội vụ chưa đúng quy định, nhắc nhở khắc phục"
                                if tt == "chua_hoan_thanh" else None)

    # Chế độ tuần của 7 tuần trước (cho bảng lịch sử).
    for tuan in range(1, 8):
        dau = dau_tuan - timedelta(weeks=tuan)
        for cd in che_do_tuan:
            ngay = dau + timedelta(days=cd["thu"] or 0)
            if ngay >= hom_nay - timedelta(days=6):
                continue  # đã có trong vòng 7 ngày gần nhất
            for dv in don_vi:
                r = rd.random()
                kho.luu_ket_qua(ngay, cd["id"], dv["id"], "hoan_thanh" if r < 0.85 else "chua_hoan_thanh")

    # Sổ chốt quân số 14 ngày trước (chốt lúc 21:15 mỗi ngày); hôm nay để chưa chốt.
    dang_nhap_cu = kho.nguoi_dung
    kho.nguoi_dung = {"ho_ten": "Đại úy Nguyễn Văn Chỉ"}
    for lui in range(14, 0, -1):
        ngay = hom_nay - timedelta(days=lui)
        kho.chot_quan_so(ngay, datetime.combine(ngay, datetime.min.time()).replace(hour=21, minute=15))
    kho.nguoi_dung = dang_nhap_cu
