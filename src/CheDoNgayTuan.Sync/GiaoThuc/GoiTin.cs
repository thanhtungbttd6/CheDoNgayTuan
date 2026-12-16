namespace CheDoNgayTuan.Sync.GiaoThuc;

/// <summary>Phiên bản giao thức. Tăng khi thay đổi cấu trúc gói tin không tương thích ngược.</summary>
public static class PhienBanGiaoThuc
{
    public const int HienTai = 1;
    public const string DuongDanDongBo = "/cdnt/v1/dong-bo";
    public const string DuongDanKiemTra = "/cdnt/v1/kiem-tra";
}

/// <summary>Một thay đổi truyền trên mạng (bản sao của một dòng nhật ký thay đổi).</summary>
public sealed record ThayDoi(
    string LoaiThucThe,
    Guid ThucTheId,
    Guid DonViSoHuuId,
    Guid? PhamViNhanId,
    long PhienBan,
    bool DaXoa,
    string DuLieuJson,
    string MayNguon,
    string? CapNhatBoi,
    DateTime CapNhatLucUtc);

/// <summary>
/// Yêu cầu từ máy cấp dưới gửi lên cấp trên. Cấp dưới luôn là bên chủ động kết nối,
/// nên cấp trên không cần biết địa chỉ của cấp dưới.
/// </summary>
public sealed record YeuCauDongBo
{
    public int PhienBanGiaoThuc { get; init; } = GiaoThuc.PhienBanGiaoThuc.HienTai;
    public Guid MaYeuCau { get; init; } = Guid.NewGuid();
    public required string MaMay { get; init; }
    public required Guid DonViId { get; init; }
    public DateTime ThoiDiemUtc { get; init; } = DateTime.UtcNow;
    /// <summary>Các thay đổi gửi lên (thuộc đơn vị mình và cấp dưới).</summary>
    public IReadOnlyList<ThayDoi> GuiLen { get; init; } = [];
    /// <summary>Số thứ tự nhật ký cấp trên đã nhận đến (con trỏ chiều xuống).</summary>
    public long ConTroNhanXuong { get; init; }
}

public sealed record PhanHoiDongBo
{
    public int PhienBanGiaoThuc { get; init; } = GiaoThuc.PhienBanGiaoThuc.HienTai;
    public Guid MaYeuCau { get; init; }
    public required string MaMayChu { get; init; }
    public required Guid DonViId { get; init; }
    public int SoDaApDung { get; init; }
    public IReadOnlyList<string> TuChoi { get; init; } = [];
    public IReadOnlyList<ThayDoi> GuiXuong { get; init; } = [];
    /// <summary>Con trỏ mới cho chiều xuống – cấp dưới gửi lại ở lần sau.</summary>
    public long ConTroNhanXuongMoi { get; init; }
    /// <summary>true nếu cấp trên còn dữ liệu chưa gửi hết trong lượt này.</summary>
    public bool ConDuLieu { get; init; }
}
