namespace CheDoNgayTuan.Core.DomainModel;

/// <summary>
/// Đơn vị (Tiểu đoàn / Đại đội / Trung đội). Cây đơn vị do cấp cao nhất (Tiểu đoàn) lập
/// nên mọi bản ghi DonVi thuộc sở hữu của đơn vị gốc và được đồng bộ xuống toàn bộ cấp dưới.
/// </summary>
public class DonVi : ThucTheDongBo
{
    public string MaDonVi { get; set; } = "";
    public string TenDonVi { get; set; } = "";
    public CapDonVi Cap { get; set; }
    public Guid? DonViChaId { get; set; }
    public int ThuTu { get; set; }

    public override string ToString() => TenDonVi;
}
