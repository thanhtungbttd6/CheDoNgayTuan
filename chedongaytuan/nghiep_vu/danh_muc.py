"""Danh mục, mã và nhãn tiếng Việt dùng chung. Mã lưu trong CSDL là chuỗi không dấu, ổn định."""

from __future__ import annotations

CAP_DON_VI = {
    "dai_doi": "Đại đội",
    "ban_chi_huy": "Ban chỉ huy",
    "trung_doi": "Trung đội",
    "tieu_doi": "Tiểu đội",
}

# Cơ cấu mặc định khi khởi tạo một đại đội bộ binh: (tên, ký hiệu, cấp). Sửa được ở mục Cài đặt.
CO_CAU_MAC_DINH = [
    ("Ban chỉ huy đại đội", "C bộ", "ban_chi_huy"),
    ("Trung đội BB1", "b1", "trung_doi"),
    ("Trung đội BB2", "b2", "trung_doi"),
    ("Trung đội BB3", "b3", "trung_doi"),
    ("Tiểu đội Cối 60mm", "a.CO60mm", "tieu_doi"),
    ("Tiểu đội Đại liên", "a.ĐL", "tieu_doi"),
]

# Chức vụ viết tắt (lưu đúng chữ viết tắt) → tên đầy đủ. Thứ tự = thứ tự khi sắp xếp theo chức vụ.
CHUC_VU = {
    "ct": "Đại đội trưởng",
    "pct": "Phó đại đội trưởng",
    "ctv": "Chính trị viên",
    "ctv/p": "Chính trị viên phó",
    "bt": "Trung đội trưởng",
    "at": "Tiểu đội trưởng",
    "kđt": "Khẩu đội trưởng",
    "y tá": "Y tá",
    "cs": "Chiến sĩ",
}

TIEU_DOI = ["", "a1", "a2", "a3"]

CAP_BAC = [
    "Binh nhì", "Binh nhất", "Hạ sĩ", "Trung sĩ", "Thượng sĩ",
    "Thiếu úy", "Trung úy", "Thượng úy", "Đại úy",
    "Thiếu tá", "Trung tá", "Thượng tá", "Đại tá",
    "Thiếu úy QNCN", "Trung úy QNCN", "Thượng úy QNCN", "Đại úy QNCN",
    "Thiếu tá QNCN", "Trung tá QNCN", "Thượng tá QNCN",
]

DOI_TUONG = {
    "si_quan": "Sĩ quan",
    "qncn": "Quân nhân chuyên nghiệp",
    "hsq_bs": "Hạ sĩ quan, binh sĩ",
    "cnv": "Công nhân viên chức quốc phòng",
}

DOI_TUONG_VIET_TAT = {"si_quan": "SQ", "qncn": "QNCN", "hsq_bs": "HSQ-BS", "cnv": "CNVQP"}

TRANG_THAI_QUAN_NHAN = {
    "dang_cong_tac": "Đang công tác",
    "da_chuyen_di": "Đã chuyển đi",
    "da_ra_quan": "Đã ra quân",
}

LY_DO_VANG = {
    "phep": "Phép",
    "tranh_thu": "Tranh thủ",
    "om": "Ốm tại đơn vị",
    "di_vien": "Đi viện",
    "cong_tac": "Đi công tác",
    "hoc_tap": "Đi học",
    "khac": "Lý do khác",
}

# Đánh giá chung về duy trì chế độ của đại đội trong một ngày.
DANH_GIA_CHE_DO = {"tot": "Tốt", "co_ton_tai": "Có tồn tại"}


def ten_danh_gia(nhan_xet: dict | None) -> str:
    """Nhãn đánh giá chế độ của một ngày; ``nhan_xet`` là bản ghi nhận xét, None nếu ngày đó chưa ghi."""
    return DANH_GIA_CHE_DO.get((nhan_xet or {}).get("danh_gia", ""), "Chưa đánh giá")


THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]  # date.weekday()


def nhan(bang: dict[str, str], ma: str | None) -> str:
    """Nhãn tiếng Việt của một mã; trả về chính mã nếu không có trong danh mục."""
    if ma is None:
        return ""
    return bang.get(ma, ma)


def ky_hieu_day_du(ky_hieu_don_vi: str, tieu_doi: str | None = None) -> str:
    """Ký hiệu đơn vị viết đơn vị nhỏ trước, lớn sau: "a1 b2"; không có tiểu đội thì giữ nguyên ("a.ĐL")."""
    return f"{tieu_doi} {ky_hieu_don_vi}" if tieu_doi else ky_hieu_don_vi
