namespace CheDoNgayTuan.Core.DomainModel;

/// <summary>
/// Nội dung chế độ ngày / tuần theo kế hoạch (mẫu). Đơn vị cấp trên lập, áp dụng cho
/// đơn vị mình và toàn bộ cấp dưới.
/// </summary>
public class CheDoMau : ThucTheDongBo
{
    public string TenCheDo { get; set; } = "";
    public LoaiCheDo Loai { get; set; }
    public TimeOnly GioBatDau { get; set; }
    public TimeOnly GioKetThuc { get; set; }
    /// <summary>Chỉ dùng với chế độ tuần: thứ trong tuần thực hiện.</summary>
    public DayOfWeek? ThuTrongTuan { get; set; }
    public int ThuTu { get; set; }
    public bool DangApDung { get; set; } = true;
    public string? MoTa { get; set; }

    /// <summary>Chế độ có phải thực hiện vào ngày <paramref name="ngay"/> không.</summary>
    public bool ApDungVaoNgay(DateOnly ngay) =>
        DangApDung && !DaXoa && (Loai == LoaiCheDo.Ngay || ThuTrongTuan == ngay.DayOfWeek);
}

/// <summary>Kết quả thực hiện một chế độ của một đơn vị trong một ngày.</summary>
public class KetQuaCheDo : ThucTheDongBo
{
    public Guid DonViId { get; set; }
    public Guid CheDoMauId { get; set; }
    public DateOnly Ngay { get; set; }
    public TrangThaiThucHien TrangThai { get; set; }
    public int? QuanSoThamGia { get; set; }
    public string? NoiDungCanKhacPhuc { get; set; }
    public string? GhiChu { get; set; }
    public bool DaXacNhan { get; set; }
    public string? NguoiXacNhan { get; set; }
}
