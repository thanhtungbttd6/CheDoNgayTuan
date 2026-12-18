"""Danh mục 11 chế độ trong ngày và 3 chế độ trong tuần mặc định.

Tên và thứ tự chế độ theo Điều lệnh quản lý bộ đội (bài "11 chế độ trong ngày và 3 chế độ trong tuần của chiến sĩ
quân đội", Cổng Thông tin điện tử Chính phủ, 27/02/2024). Giờ giấc lấy theo thời gian biểu mẫu của đơn vị, chia
**mùa nóng** và **mùa lạnh**; các mục của thời gian biểu không phải là một chế độ riêng (vệ sinh cá nhân, chuẩn bị
học tập, sinh hoạt tổ...) được gắn vào chế độ gần nhất làm một khung giờ có ghi chú.

Đơn vị sửa lại cho đúng thực tế ở màn hình "Danh mục". Một chế độ có thể có nhiều khung giờ (ăn 3 bữa, học sáng /
chiều, nghỉ trưa / ngủ đêm). Chế độ đại đội không tự tổ chức (treo quốc kỳ) vẫn được liệt kê kèm chú thích.
"""

from __future__ import annotations

from dataclasses import dataclass

MUA = {"nong": "Mùa nóng", "lanh": "Mùa lạnh"}


def mua_theo_thang(thang: int) -> str:
    """Mùa mặc định theo tháng (miền Bắc): mùa nóng từ tháng 4 đến hết tháng 10, còn lại là mùa lạnh."""
    return "nong" if 4 <= thang <= 10 else "lanh"


@dataclass(frozen=True)
class KhungGio:
    bat_dau: str  # "HH:MM"
    ket_thuc: str
    ghi_chu: str = ""
    mua: str = "chung"  # "nong" | "lanh" | "chung" (dùng cho cả hai mùa)


@dataclass(frozen=True)
class CheDoMau:
    ma: str
    ten: str
    loai: str  # "ngay" | "tuan"
    khung_gio: tuple[KhungGio, ...]
    thu: int | None = None  # chỉ chế độ tuần: 0 = Thứ Hai ... 6 = Chủ nhật
    mo_ta: str = ""
    dai_doi_thuc_hien: bool = True
    chu_thich: str = ""  # lý do khi đại đội không thực hiện


def _hai_mua(*khung: tuple[str, str, str, str, str]) -> tuple[KhungGio, ...]:
    """(ghi chú, bắt đầu mùa nóng, kết thúc mùa nóng, bắt đầu mùa lạnh, kết thúc mùa lạnh)."""
    nong = tuple(KhungGio(a, b, g, "nong") for g, a, b, _, _ in khung)
    lanh = tuple(KhungGio(c, d, g, "lanh") for g, _, _, c, d in khung)
    return nong + lanh


CHE_DO_NGAY: tuple[CheDoMau, ...] = (
    CheDoMau("treo_quoc_ky", "Treo quốc kỳ", "ngay",
             _hai_mua(("Kéo cờ lúc báo thức", "05:00", "05:05", "05:30", "05:35")),
             mo_ta="Kéo quốc kỳ lúc báo thức buổi sáng, hạ cờ trước khi tắt đèn đi ngủ.",
             dai_doi_thuc_hien=False,
             chu_thich="Đại đội không thực hiện (do đơn vị cấp trên tổ chức); vẫn liệt kê để đủ 11 chế độ."),
    CheDoMau("bao_thuc", "Thức dậy", "ngay",
             _hai_mua(("Báo thức buổi sáng", "05:00", "05:05", "05:30", "05:35"),
                      ("Vệ sinh cá nhân", "05:20", "05:40", "05:50", "06:10"),
                      ("Báo thức buổi chiều", "13:45", "13:50", "13:15", "13:20")),
             mo_ta="Kèn hiệu báo thức; toàn đơn vị dậy đúng giờ, gấp chăn màn, vệ sinh cá nhân."),
    CheDoMau("the_duc_sang", "Thể dục buổi sáng", "ngay",
             _hai_mua(("", "05:00", "05:20", "05:30", "05:50")),
             mo_ta="Thể dục buổi sáng theo kế hoạch của đơn vị, thời gian 20 phút."),
    CheDoMau("kiem_tra_sang", "Kiểm tra sáng", "ngay",
             _hai_mua(("", "06:00", "06:10", "06:30", "06:40")),
             mo_ta="Trung đội trưởng kiểm tra quân phục, đầu tóc, móng tay, bàn chải, khăn mặt; "
                   "khoảng 10–15 phút, không quá 15 phút."),
    CheDoMau("hoc_tap", "Học tập", "ngay",
             _hai_mua(("Chuẩn bị học tập, công tác", "06:10", "06:30", "06:40", "07:00"),
                      ("Học tập, công tác buổi sáng", "06:30", "11:00", "07:00", "11:30"),
                      ("Chuẩn bị học tập, công tác", "13:45", "14:00", "13:15", "13:30"),
                      ("Học tập, công tác buổi chiều", "14:00", "16:30", "13:30", "16:00"),
                      ("Xem thời sự, sinh hoạt, học tập", "19:00", "20:45", "19:00", "20:45")),
             mo_ta="Huấn luyện, học tập, công tác theo kế hoạch. Sáng thứ Hai học tập sau chào cờ "
                   "(mùa nóng từ 07:30, mùa lạnh từ 08:00)."),
    CheDoMau("an_uong", "Ăn uống", "ngay",
             _hai_mua(("Ăn sáng", "05:40", "06:00", "06:10", "06:30"),
                      ("Ăn trưa", "11:00", "11:30", "11:30", "12:00"),
                      ("Ăn chiều", "18:00", "18:30", "17:30", "18:00")),
             mo_ta="Ăn đúng giờ, đủ tiêu chuẩn, bảo đảm vệ sinh."),
    CheDoMau("bao_quan_vu_khi", "Lau vũ khí, khí tài, trang bị", "ngay",
             _hai_mua(("Bảo quản vũ khí, trang bị kỹ thuật", "16:30", "16:45", "16:00", "16:15")),
             mo_ta="Lau chùi, bảo quản vũ khí, khí tài, trang bị kỹ thuật hằng ngày."),
    CheDoMau("the_thao", "Thể thao, tăng gia sản xuất", "ngay",
             _hai_mua(("", "16:45", "17:30", "16:15", "17:00"),
                      ("Vệ sinh cá nhân", "17:30", "18:00", "17:00", "17:30")),
             mo_ta="Hoạt động thể dục thể thao hoặc tăng gia sản xuất buổi chiều, sau đó vệ sinh cá nhân."),
    CheDoMau("doc_bao_nghe_tin", "Đọc báo, nghe tin", "ngay",
             _hai_mua(("Sinh hoạt tổ đoàn kết", "18:30", "18:40", "18:30", "18:40"),
                      ("Đọc báo, nghe tin", "18:45", "19:00", "18:45", "19:00"),
                      ("Nghe chương trình phát thanh Quân đội nhân dân", "21:00", "21:30", "21:00", "21:30")),
             mo_ta="Tổ chức ở cấp đại đội, hằng ngày lúc 18:45, khoảng 10–15 phút; sau sinh hoạt tổ 3 người, "
                   "trước giờ xem thời sự."),
    CheDoMau("diem_danh", "Điểm danh, điểm quân số", "ngay",
             _hai_mua(("", "20:45", "21:00", "20:45", "21:00")),
             mo_ta="Kèn hiệu; điểm danh, điểm quân số, nhận xét ngày và phổ biến công việc ngày hôm sau."),
    CheDoMau("ngu_nghi", "Ngủ nghỉ", "ngay",
             _hai_mua(("Nghỉ trưa", "11:30", "13:45", "12:00", "13:15"),
                      ("Tắt đèn đi ngủ", "21:30", "05:00", "21:30", "05:30")),
             mo_ta="21:20–21:30 chuẩn bị, mắc màn đi ngủ; 21:30 kèn hiệu tắt đèn. Ngủ nghỉ đúng giờ, giữ trật tự."),
)

CHE_DO_TUAN: tuple[CheDoMau, ...] = (
    CheDoMau("chao_co", "Chào cờ, duyệt đội ngũ", "tuan",
             _hai_mua(("Chuẩn bị chào cờ, duyệt đội ngũ", "06:00", "06:30", "06:30", "07:00"),
                      ("Chào cờ, duyệt đội ngũ", "06:30", "07:30", "07:00", "08:00")),
             thu=0, mo_ta="Sáng thứ Hai, kèn hiệu; chào cờ, duyệt đội ngũ đầu tuần."),
    CheDoMau("thong_bao_chinh_tri", "Thông báo chính trị", "tuan",
             _hai_mua(("Trong buổi chào cờ", "06:30", "07:30", "07:00", "08:00")),
             thu=0, mo_ta="Sáng thứ Hai, thông báo thời sự, chính trị trong buổi chào cờ đầu tuần."),
    CheDoMau("tong_ve_sinh", "Tổng vệ sinh doanh trại", "tuan",
             _hai_mua(("Buổi chiều", "14:00", "16:30", "13:30", "16:00")),
             thu=5, mo_ta="Chiều thứ Bảy, tổng vệ sinh doanh trại, khu vực được phân công."),
)

TAT_CA: tuple[CheDoMau, ...] = CHE_DO_NGAY + CHE_DO_TUAN

# Mã của bản danh mục cũ (trước khi theo công văn) không còn dùng: ẩn đi, giữ kết quả đã ghi.
MA_DA_BO = ("tang_gia", "ngay_ky_thuat")
