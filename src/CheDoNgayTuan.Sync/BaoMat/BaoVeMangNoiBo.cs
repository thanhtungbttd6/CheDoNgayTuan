using System.Net;
using System.Net.Sockets;

namespace CheDoNgayTuan.Sync.BaoMat;

/// <summary>
/// Chốt chặn "chỉ mạng nội bộ": phần mềm KHÔNG BAO GIỜ kết nối tới hoặc nhận kết nối từ
/// địa chỉ ngoài các dải IP riêng (RFC 1918), loopback, link-local.
/// Áp dụng cả ở phía gửi (kênh HTTP) và phía nhận (máy chủ).
/// </summary>
public static class BaoVeMangNoiBo
{
    public static bool LaDiaChiNoiBo(IPAddress ip)
    {
        if (ip.IsIPv4MappedToIPv6) ip = ip.MapToIPv4();
        if (IPAddress.IsLoopback(ip)) return true;

        if (ip.AddressFamily == AddressFamily.InterNetwork)
        {
            var b = ip.GetAddressBytes();
            return b[0] == 10
                || (b[0] == 172 && b[1] >= 16 && b[1] <= 31)
                || (b[0] == 192 && b[1] == 168)
                || (b[0] == 169 && b[1] == 254);
        }

        if (ip.AddressFamily == AddressFamily.InterNetworkV6)
            return ip.IsIPv6LinkLocal || ip.IsIPv6SiteLocal || (ip.GetAddressBytes()[0] & 0xFE) == 0xFC; // fc00::/7

        return false;
    }

    /// <summary>
    /// Kiểm tra địa chỉ máy cấp trên. Chỉ chấp nhận http:// tới IP nội bộ (khuyến nghị ghi trực tiếp IP)
    /// hoặc tên máy phân giải ra toàn IP nội bộ.
    /// </summary>
    public static async Task KiemTraDiaChiDichAsync(Uri dich, CancellationToken ct = default)
    {
        if (dich.Scheme is not ("http" or "https"))
            throw new LoiDongBo($"Giao thức không hợp lệ: {dich.Scheme}");

        IPAddress[] dsIp = IPAddress.TryParse(dich.Host, out var ip)
            ? [ip]
            : await Dns.GetHostAddressesAsync(dich.DnsSafeHost, ct);

        if (dsIp.Length == 0 || dsIp.Any(x => !LaDiaChiNoiBo(x)))
            throw new LoiDongBo($"Từ chối kết nối: {dich.Host} không thuộc mạng nội bộ");
    }
}
