"""Danh mục 11 chế độ trong ngày và 3 chế độ trong tuần mặc định.

Tên chế độ theo Điều lệnh quản lý bộ đội; giờ giấc là giá trị mẫu (mùa hè), đơn vị chỉnh lại theo
thời gian biểu thực tế ở màn hình "Danh mục". Một chế độ có thể có nhiều khung giờ (ví dụ ăn uống 3 bữa).
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class KhungGio:
    bat_dau: str  # "HH:MM"
    ket_thuc: str
    ghi_chu: str = ""


@dataclass(frozen=True)
class CheDoMau:
    ma: str
    ten: str
    loai: str  # "ngay" | "tuan"
    khung_gio: tuple[KhungGio, ...]
    thu: int | None = None  # chỉ chế độ tuần: 0 = Thứ Hai ... 6 = Chủ nhật
    mo_ta: str = ""
    noi_dung_kiem_tra: tuple[str, ...] = field(default_factory=tuple)


CHE_DO_NGAY: tuple[CheDoMau, ...] = (
    CheDoMau("bao_thuc", "Báo thức", "ngay", (KhungGio("05:30", "05:35"),),
             mo_ta="Kẻng báo thức, toàn đơn vị dậy đúng giờ."),
    CheDoMau("the_duc_sang", "Thể dục sáng", "ngay", (KhungGio("05:35", "06:00"),),
             mo_ta="Thể dục buổi sáng theo kế hoạch của đơn vị."),
    CheDoMau("kiem_tra_sang", "Kiểm tra sáng", "ngay", (KhungGio("06:00", "06:15"),),
             mo_ta="Kiểm tra quân số, quân phục, vệ sinh cá nhân, nội vụ."),
    CheDoMau("an_uong", "Ăn uống", "ngay",
             (KhungGio("06:15", "06:45", "Ăn sáng"), KhungGio("11:00", "11:30", "Ăn trưa"),
              KhungGio("17:30", "18:00", "Ăn tối")),
             mo_ta="Ăn đúng giờ, đủ tiêu chuẩn, bảo đảm vệ sinh."),
    CheDoMau("hoc_tap", "Học tập", "ngay",
             (KhungGio("07:00", "10:30", "Buổi sáng"), KhungGio("13:30", "16:30", "Buổi chiều")),
             mo_ta="Huấn luyện, học tập chính trị, công tác theo kế hoạch."),
    CheDoMau("bao_quan_vu_khi", "Bảo quản vũ khí, trang bị", "ngay", (KhungGio("10:30", "11:00"),),
             mo_ta="Lau chùi, bảo quản vũ khí, trang bị sau học tập."),
    CheDoMau("ngu_nghi", "Ngủ nghỉ", "ngay",
             (KhungGio("11:30", "13:30", "Nghỉ trưa"), KhungGio("22:00", "05:30", "Ngủ đêm")),
             mo_ta="Ngủ nghỉ đúng giờ, giữ trật tự."),
    CheDoMau("the_thao", "Thể thao", "ngay", (KhungGio("16:30", "17:00"),),
             mo_ta="Hoạt động thể dục thể thao buổi chiều."),
    CheDoMau("tang_gia", "Tăng gia sản xuất", "ngay", (KhungGio("17:00", "17:30"),),
             mo_ta="Tăng gia, cải thiện đời sống."),
    CheDoMau("doc_bao_nghe_tin", "Đọc báo, nghe tin", "ngay", (KhungGio("19:00", "19:30"),),
             mo_ta="Đọc báo, nghe tin, xem thời sự."),
    CheDoMau("diem_danh", "Điểm danh, điểm quân số", "ngay", (KhungGio("21:00", "21:15"),),
             mo_ta="Điểm danh, điểm quân số, phổ biến công việc ngày hôm sau."),
)

CHE_DO_TUAN: tuple[CheDoMau, ...] = (
    CheDoMau("chao_co", "Chào cờ, duyệt đội ngũ", "tuan", (KhungGio("06:30", "07:30"),), thu=0,
             mo_ta="Chào cờ đầu tuần, duyệt đội ngũ, nhận xét tuần qua."),
    CheDoMau("ngay_ky_thuat", "Ngày kỹ thuật", "tuan", (KhungGio("13:30", "16:30"),), thu=4,
             mo_ta="Kiểm tra, bảo quản, bảo dưỡng vũ khí, trang bị kỹ thuật."),
    CheDoMau("tong_ve_sinh", "Tổng vệ sinh doanh trại", "tuan", (KhungGio("07:00", "09:00"),), thu=5,
             mo_ta="Tổng vệ sinh doanh trại, khu vực được phân công."),
)

TAT_CA: tuple[CheDoMau, ...] = CHE_DO_NGAY + CHE_DO_TUAN
