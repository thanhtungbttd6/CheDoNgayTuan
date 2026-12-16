namespace CheDoNgayTuan.Core.DomainModel;

/// <summary>
/// Tài khoản đăng nhập. Phiên bản 1: tài khoản chỉ lưu trên máy cục bộ, KHÔNG đồng bộ qua mạng
/// (giảm bề mặt rủi ro lộ thông tin xác thực).
/// </summary>
public class NguoiDung
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public string TenDangNhap { get; set; } = "";
    public string HoTen { get; set; } = "";
    public string MatKhauHash { get; set; } = "";
    public VaiTro VaiTro { get; set; }
    public Guid DonViId { get; set; }
    public bool BiKhoa { get; set; }
    public bool PhaiDoiMatKhau { get; set; }
    public DateTime TaoLucUtc { get; set; } = DateTime.UtcNow;
}
