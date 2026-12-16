using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json.Serialization;

namespace CheDoNgayTuan.Core.DomainModel;

/// <summary>
/// Lớp cơ sở cho mọi bản ghi được đồng bộ giữa các máy qua mạng LAN.
/// Nguyên tắc "một đơn vị sở hữu - một nơi ghi": chỉ máy của đơn vị sở hữu
/// (<see cref="DonViSoHuuId"/>) được sửa bản ghi; cấp trên chỉ đọc bản sao.
/// </summary>
public abstract class ThucTheDongBo
{
    public Guid Id { get; set; } = Guid.NewGuid();

    /// <summary>Đơn vị có quyền ghi bản ghi này.</summary>
    public Guid DonViSoHuuId { get; set; }

    /// <summary>Số phiên bản, tăng 1 sau mỗi lần sửa. Dùng để quyết định bản nào mới hơn khi đồng bộ.</summary>
    public long PhienBan { get; set; }

    public DateTime CapNhatLucUtc { get; set; }

    public string? CapNhatBoi { get; set; }

    /// <summary>Xoá mềm: bản ghi bị xoá vẫn phải đồng bộ để máy khác biết mà xoá theo.</summary>
    public bool DaXoa { get; set; }

    /// <summary>
    /// Phạm vi nhận khi đồng bộ xuống cấp dưới. null = toàn bộ đơn vị cấp dưới của đơn vị sở hữu.
    /// Ví dụ: nhiệm vụ chỉ gửi xuống đơn vị được giao.
    /// </summary>
    [NotMapped, JsonIgnore]
    public virtual Guid? PhamViNhanId => null;
}
