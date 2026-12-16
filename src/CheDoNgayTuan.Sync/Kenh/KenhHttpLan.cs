using System.Net.Http.Headers;
using CheDoNgayTuan.Sync.BaoMat;
using CheDoNgayTuan.Sync.GiaoThuc;

namespace CheDoNgayTuan.Sync.Kenh;

/// <summary>
/// Kênh đồng bộ qua mạng LAN nội bộ (HTTP, nội dung mã hoá AES-GCM).
/// Từ chối mọi địa chỉ đích ngoài dải IP nội bộ. Không dùng proxy hệ thống.
/// </summary>
public sealed class KenhHttpLan : IKenhDongBo, IDisposable
{
    private readonly Uri _diaChi;
    private readonly MaHoaGoiTin _maHoa;
    private readonly HttpClient _http;

    public KenhHttpLan(string diaChiCapTren, MaHoaGoiTin maHoa, TimeSpan? thoiGianCho = null)
    {
        _diaChi = new Uri(new Uri(diaChiCapTren.TrimEnd('/') + "/"), PhienBanGiaoThuc.DuongDanDongBo.TrimStart('/'));
        _maHoa = maHoa;
        _http = new HttpClient(new SocketsHttpHandler { UseProxy = false, AllowAutoRedirect = false })
        {
            Timeout = thoiGianCho ?? TimeSpan.FromSeconds(30),
        };
    }

    public async Task<PhanHoiDongBo> TraoDoiAsync(YeuCauDongBo yeuCau, CancellationToken ct = default)
    {
        await BaoVeMangNoiBo.KiemTraDiaChiDichAsync(_diaChi, ct);

        using var noiDung = new ByteArrayContent(_maHoa.MaHoa(yeuCau));
        noiDung.Headers.ContentType = new MediaTypeHeaderValue("application/octet-stream");
        using var phanHoi = await _http.PostAsync(_diaChi, noiDung, ct);
        var duLieu = await phanHoi.Content.ReadAsByteArrayAsync(ct);

        if (!phanHoi.IsSuccessStatusCode)
            throw new LoiDongBo($"Máy cấp trên từ chối ({(int)phanHoi.StatusCode}): {System.Text.Encoding.UTF8.GetString(duLieu)}");

        return _maHoa.GiaiMa<PhanHoiDongBo>(duLieu);
    }

    public void Dispose() => _http.Dispose();
}
