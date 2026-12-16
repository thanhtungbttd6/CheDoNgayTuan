namespace CheDoNgayTuan.Sync;

/// <summary>
/// Cấu hình đồng bộ của một máy (một "nút"). Đọc từ mục "Nut" trong appsettings.json.
/// </summary>
public sealed class CauHinhNut
{
    /// <summary>Mã định danh máy, duy nhất trong mạng. Ví dụ "TD1-MAY01".</summary>
    public string MaMay { get; set; } = Environment.MachineName;

    /// <summary>Đơn vị mà máy này phục vụ.</summary>
    public Guid DonViId { get; set; }

    /// <summary>
    /// Khoá bí mật dùng chung toàn Tiểu đoàn (Base64, 32 byte), cấp phát cùng gói cài đặt.
    /// Dùng để mã hoá + xác thực mọi gói tin đồng bộ (AES-256-GCM).
    /// </summary>
    public string KhoaBiMat { get; set; } = "";

    /// <summary>Địa chỉ máy chủ đồng bộ của đơn vị cấp trên, ví dụ "http://192.168.10.5:5300". Rỗng = máy cấp cao nhất.</summary>
    public string? DiaChiCapTren { get; set; }

    /// <summary>Bật máy chủ đồng bộ để cấp dưới kết nối vào (máy Đại đội, Tiểu đoàn).</summary>
    public bool BatMayChu { get; set; }

    /// <summary>IP lắng nghe. Nên đặt đúng IP card mạng LAN nội bộ; "0.0.0.0" = mọi card (vẫn chặn IP ngoài dải nội bộ).</summary>
    public string DiaChiLangNghe { get; set; } = "0.0.0.0";

    public int CongLangNghe { get; set; } = 5300;

    /// <summary>Chu kỳ tự động đồng bộ lên cấp trên (giây). 0 = chỉ đồng bộ thủ công.</summary>
    public int ChuKyDongBoGiay { get; set; } = 60;

    /// <summary>Số bản ghi tối đa trong một lượt trao đổi.</summary>
    public int KichThuocLo { get; set; } = 500;

    /// <summary>Độ lệch thời gian tối đa chấp nhận giữa hai máy (giờ). Máy trong đơn vị thường không đồng bộ giờ chuẩn.</summary>
    public int DoLechGioToiDa { get; set; } = 48;
}
