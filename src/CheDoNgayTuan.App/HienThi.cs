using System.Globalization;
using System.Windows.Data;
using CheDoNgayTuan.Core.DomainModel;

namespace CheDoNgayTuan.App;

/// <summary>Tên tiếng Việt có dấu cho các giá trị enum hiển thị trên giao diện.</summary>
public static class HienThi
{
    private static readonly Dictionary<Enum, string> Ten = new()
    {
        [CapDonVi.TrungDoi] = "Trung đội", [CapDonVi.DaiDoi] = "Đại đội", [CapDonVi.TieuDoan] = "Tiểu đoàn",
        [DoiTuongQuanNhan.SiQuan] = "Sĩ quan", [DoiTuongQuanNhan.QuanNhanChuyenNghiep] = "QNCN",
        [DoiTuongQuanNhan.HaSiQuanBinhSi] = "HSQ-BS", [DoiTuongQuanNhan.CongNhanVienChucQuocPhong] = "CN-VCQP",
        [CapBac.BinhNhi] = "Binh nhì", [CapBac.BinhNhat] = "Binh nhất", [CapBac.HaSi] = "Hạ sĩ",
        [CapBac.TrungSi] = "Trung sĩ", [CapBac.ThuongSi] = "Thượng sĩ", [CapBac.ThieuUy] = "Thiếu úy",
        [CapBac.TrungUy] = "Trung úy", [CapBac.ThuongUy] = "Thượng úy", [CapBac.DaiUy] = "Đại úy",
        [CapBac.ThieuTa] = "Thiếu tá", [CapBac.TrungTa] = "Trung tá", [CapBac.ThuongTa] = "Thượng tá", [CapBac.DaiTa] = "Đại tá",
        [CapBac.ThieuUyQNCN] = "Thiếu úy QNCN", [CapBac.TrungUyQNCN] = "Trung úy QNCN", [CapBac.ThuongUyQNCN] = "Thượng úy QNCN",
        [CapBac.DaiUyQNCN] = "Đại úy QNCN", [CapBac.ThieuTaQNCN] = "Thiếu tá QNCN", [CapBac.TrungTaQNCN] = "Trung tá QNCN",
        [CapBac.ThuongTaQNCN] = "Thượng tá QNCN", [CapBac.KhongCo] = "—",
        [LyDoVangMat.Phep] = "Phép", [LyDoVangMat.Om] = "Ốm", [LyDoVangMat.DiVien] = "Đi viện",
        [LyDoVangMat.CongTac] = "Công tác", [LyDoVangMat.HocTap] = "Học tập", [LyDoVangMat.TranhThu] = "Tranh thủ", [LyDoVangMat.Khac] = "Khác",
        [TrangThaiThucHien.ChuaCapNhat] = "Chưa cập nhật", [TrangThaiThucHien.HoanThanh] = "Hoàn thành",
        [TrangThaiThucHien.ChuaHoanThanh] = "Chưa hoàn thành", [TrangThaiThucHien.KhongThucHien] = "Không thực hiện",
        [TrangThaiNhiemVu.MoiGiao] = "Mới giao", [TrangThaiNhiemVu.DaNhan] = "Đã nhận", [TrangThaiNhiemVu.DangThucHien] = "Đang thực hiện",
        [TrangThaiNhiemVu.HoanThanh] = "Hoàn thành", [TrangThaiNhiemVu.KhongHoanThanh] = "Không hoàn thành", [TrangThaiNhiemVu.Huy] = "Huỷ",
        [MucDoUuTien.Thap] = "Thấp", [MucDoUuTien.BinhThuong] = "Bình thường", [MucDoUuTien.Cao] = "Cao", [MucDoUuTien.KhanCap] = "Khẩn cấp",
        [LoaiCheDo.Ngay] = "Ngày", [LoaiCheDo.Tuan] = "Tuần",
        [VaiTro.NguoiXem] = "Người xem", [VaiTro.CanBoQuanLy] = "Cán bộ quản lý", [VaiTro.ChiHuy] = "Chỉ huy", [VaiTro.QuanTri] = "Quản trị",
    };

    public static string Chu(Enum giaTri) => Ten.TryGetValue(giaTri, out var t) ? t : giaTri.ToString();
}

/// <summary>Converter XAML: enum → chữ tiếng Việt.</summary>
public sealed class EnumSangChu : IValueConverter
{
    public object Convert(object value, Type targetType, object parameter, CultureInfo culture) =>
        value is Enum e ? HienThi.Chu(e) : value?.ToString() ?? "";

    public object ConvertBack(object value, Type targetType, object parameter, CultureInfo culture) =>
        throw new NotSupportedException();
}
