"""Danh mục, mã và nhãn tiếng Việt dùng chung. Mã lưu trong CSDL là chuỗi không dấu, ổn định."""

from __future__ import annotations

CAP_DON_VI = {
    "dai_doi": "Đại đội",
    "ban_chi_huy": "Ban chỉ huy",
    "trung_doi": "Trung đội",
}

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

LOAI_CHE_DO = {"ngay": "Chế độ ngày", "tuan": "Chế độ tuần"}

TRANG_THAI_THUC_HIEN = {
    "chua_cap_nhat": "Chưa cập nhật",
    "hoan_thanh": "Hoàn thành",
    "chua_hoan_thanh": "Chưa hoàn thành",
    "khong_thuc_hien": "Không thực hiện",
}

# Thứ tự vòng khi bấm vào ô kết quả trên giao diện.
VONG_TRANG_THAI = ["chua_cap_nhat", "hoan_thanh", "chua_hoan_thanh", "khong_thuc_hien"]

THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]  # date.weekday()


def nhan(bang: dict[str, str], ma: str | None) -> str:
    """Nhãn tiếng Việt của một mã; trả về chính mã nếu không có trong danh mục."""
    if ma is None:
        return ""
    return bang.get(ma, ma)
