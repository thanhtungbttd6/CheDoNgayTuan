using CheDoNgayTuan.Core.DomainModel;

namespace CheDoNgayTuan.Core.Services;

/// <summary>
/// Danh mục chế độ ngày, tuần mặc định để khởi tạo nhanh. Giờ giấc là giá trị mẫu,
/// đơn vị chỉnh lại theo thời gian biểu thực tế (mùa hè / mùa đông) trên giao diện.
/// </summary>
public static class DanhMucCheDoMacDinh
{
    public static IReadOnlyList<CheDoMau> Tao(Guid donViSoHuuId)
    {
        var thuTu = 0;
        CheDoMau Ngay(string ten, int h1, int m1, int h2, int m2) => new()
        {
            DonViSoHuuId = donViSoHuuId, TenCheDo = ten, Loai = LoaiCheDo.Ngay,
            GioBatDau = new(h1, m1), GioKetThuc = new(h2, m2), ThuTu = ++thuTu,
        };
        CheDoMau Tuan(string ten, DayOfWeek thu, int h1, int m1, int h2, int m2) => new()
        {
            DonViSoHuuId = donViSoHuuId, TenCheDo = ten, Loai = LoaiCheDo.Tuan, ThuTrongTuan = thu,
            GioBatDau = new(h1, m1), GioKetThuc = new(h2, m2), ThuTu = ++thuTu,
        };

        return
        [
            Ngay("Báo thức", 5, 30, 5, 35),
            Ngay("Thể dục sáng", 5, 35, 6, 0),
            Ngay("Kiểm tra sáng", 6, 0, 6, 15),
            Ngay("Học tập, công tác", 7, 0, 11, 0),
            Ngay("Đọc báo, nghe tin", 11, 0, 11, 30),
            Ngay("Học tập, công tác buổi chiều", 13, 30, 16, 30),
            Ngay("Thể thao, tăng gia sản xuất", 16, 30, 17, 30),
            Ngay("Sinh hoạt tối, xem thời sự", 19, 0, 20, 0),
            Ngay("Điểm danh, điểm quân số", 21, 0, 21, 15),
            Ngay("Kiểm tra nội vụ", 6, 15, 6, 30),
            Tuan("Chào cờ", DayOfWeek.Monday, 6, 30, 7, 0),
            Tuan("Thông báo chính trị", DayOfWeek.Monday, 7, 0, 7, 30),
            Tuan("Duyệt đội ngũ", DayOfWeek.Monday, 7, 30, 8, 0),
            Tuan("Sinh hoạt đơn vị", DayOfWeek.Saturday, 7, 0, 9, 0),
            Tuan("Ngày kỹ thuật", DayOfWeek.Friday, 13, 30, 16, 30),
        ];
    }
}
