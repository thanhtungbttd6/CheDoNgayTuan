"""Dữ liệu mẫu để chạy thử / chụp giao diện. Chỉ dùng tên giả, không có dữ liệu thật."""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta

from chedongaytuan.du_lieu.kho import Kho

_QUE = ["Hà Nội", "Nam Định", "Thái Bình", "Nghệ An", "Thanh Hóa", "Hải Phòng", "Bắc Ninh", "Phú Thọ"]


def nap(kho: Kho, hom_nay: date | None = None, bay_gio: datetime | None = None, hat_giong: int = 7) -> None:
    """Nạp một đại đội mẫu: BCH + 3 trung đội, ~90 quân nhân, vắng mặt và kết quả chế độ vài ngày gần đây."""
    rd = random.Random(hat_giong)
    hom_nay = hom_nay or date.today()
    bay_gio = bay_gio or datetime.now()
    if not kho.da_khoi_tao:
        kho.khoi_tao("Đại đội 1", "c1", "Tiểu đoàn 1")
    if not kho.co_tai_khoan():
        kho.tao_tai_khoan("chihuy", "123456", "Đại úy Chỉ huy C1", "Đại úy", "Đại đội trưởng")
    if kho.danh_sach_quan_nhan():
        return

    don_vi = kho.don_vi_con()
    bch = next(d for d in don_vi if d["cap"] == "ban_chi_huy")
    trung_doi = [d for d in don_vi if d["cap"] == "trung_doi"]

    def qn(ho_ten, cap_bac, chuc_vu, doi_tuong, dv, nam_sinh, du=True):
        return kho.luu_quan_nhan({
            "ho_ten": ho_ten, "cap_bac": cap_bac, "chuc_vu": chuc_vu, "doi_tuong": doi_tuong,
            "don_vi_id": dv["id"],
            "ngay_sinh": date(nam_sinh, rd.randint(1, 12), rd.randint(1, 28)).isoformat() if du else None,
            "ngay_nhap_ngu": date(min(nam_sinh + 19, hom_nay.year), rd.choice([2, 3]), 1).isoformat() if du else None,
            "que_quan": rd.choice(_QUE), "dang_vien": int(doi_tuong != "hsq_bs" or rd.random() < 0.15),
            "trang_thai": "dang_cong_tac", "ghi_chu": None,
        })

    ban = [("Đại đội trưởng", "Đại úy"), ("Chính trị viên", "Đại úy"), ("Phó đại đội trưởng", "Thượng úy"),
           ("Phó chính trị viên", "Thượng úy"), ("Chính trị viên phó", "Trung úy")]
    for i, (cv, cb) in enumerate(ban, 1):
        qn(f"Cán bộ C1-{i:02d}", cb, cv, "si_quan", bch, 1988 + i)
    qn("Quân nhân C1-QN1", "Thượng úy QNCN", "Quân y", "qncn", bch, 1990)
    qn("Quân nhân C1-QN2", "Trung úy QNCN", "Nhân viên văn thư", "qncn", bch, 1993)

    so_chien_si = [27, 28, 26]
    for td, so in zip(trung_doi, so_chien_si):
        k = td["ky_hieu"]
        qn(f"Cán bộ {k}-TĐT", "Trung úy", "Trung đội trưởng", "si_quan", td, 1997)
        for t in range(1, 4):
            qn(f"Tiểu đội trưởng {k}-{t}", rd.choice(["Trung sĩ", "Thượng sĩ"]), "Tiểu đội trưởng", "hsq_bs", td, 2003)
        for s in range(1, so + 1):
            qn(f"Chiến sĩ {k}-{s:02d}", rd.choice(["Binh nhì", "Binh nhất", "Binh nhất", "Hạ sĩ"]),
               "Chiến sĩ", "hsq_bs", td, rd.choice([2004, 2005, 2006]), du=rd.random() > 0.04)

    ds = kho.danh_sach_quan_nhan()
    chien_si = [q for q in ds if q["chuc_vu"] == "Chiến sĩ"]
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
