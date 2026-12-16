namespace CheDoNgayTuan.Core.DomainModel;

/// <summary>
/// Nhiệm vụ do cấp trên giao cho cấp dưới. Đơn vị giao là đơn vị sở hữu;
/// chỉ đồng bộ xuống đơn vị được giao (<see cref="PhamViNhanId"/>).
/// Tiến độ do cấp dưới báo cáo bằng bản ghi <see cref="TienDoNhiemVu"/> riêng (cấp dưới sở hữu),
/// nhờ đó không bao giờ có hai nơi cùng sửa một bản ghi.
/// </summary>
public class NhiemVu : ThucTheDongBo
{
    public string TieuDe { get; set; } = "";
    public string NoiDung { get; set; } = "";
    public Guid DonViGiaoId { get; set; }
    public Guid DonViNhanId { get; set; }
    public DateTime HanHoanThanh { get; set; }
    public MucDoUuTien UuTien { get; set; } = MucDoUuTien.BinhThuong;
    public string NguoiGiao { get; set; } = "";

    public override Guid? PhamViNhanId => DonViNhanId;
}

public class TienDoNhiemVu : ThucTheDongBo
{
    public Guid NhiemVuId { get; set; }
    public Guid DonViId { get; set; }
    public TrangThaiNhiemVu TrangThai { get; set; }
    public int PhanTramHoanThanh { get; set; }
    public string? BaoCao { get; set; }
}
