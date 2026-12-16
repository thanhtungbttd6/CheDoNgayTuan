using System.Net;
using CheDoNgayTuan.Sync.BaoMat;
using CheDoNgayTuan.Sync.GiaoThuc;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.Logging;

namespace CheDoNgayTuan.Sync;

/// <summary>
/// Máy chủ đồng bộ chạy nhúng trong ứng dụng (Kestrel) trên máy cấp Đại đội / Tiểu đoàn.
/// - Chỉ nghe trên IP được cấu hình, chỉ nhận kết nối từ IP nội bộ.
/// - Mọi nội dung mã hoá AES-GCM bằng khoá chung của Tiểu đoàn.
/// </summary>
public sealed class MayChuHttpLan : IAsyncDisposable
{
    private const long KichThuocGoiToiDa = 64 * 1024 * 1024;
    private readonly WebApplication _app;

    public MayChuHttpLan(MayChuDongBo xuLy, MaHoaGoiTin maHoa, ILoggerProvider? log = null)
    {
        var cauHinh = xuLy.CauHinh;
        var builder = WebApplication.CreateSlimBuilder();
        builder.Logging.ClearProviders();
        if (log is not null) builder.Logging.AddProvider(log);
        builder.WebHost.ConfigureKestrel(k =>
        {
            k.Limits.MaxRequestBodySize = KichThuocGoiToiDa;
            k.Listen(IPAddress.Parse(cauHinh.DiaChiLangNghe), cauHinh.CongLangNghe);
        });

        _app = builder.Build();

        // Chốt chặn: chỉ nhận kết nối từ IP nội bộ.
        _app.Use(async (ctx, next) =>
        {
            var ip = ctx.Connection.RemoteIpAddress;
            if (ip is null || !BaoVeMangNoiBo.LaDiaChiNoiBo(ip))
            {
                ctx.Response.StatusCode = StatusCodes.Status403Forbidden;
                return;
            }
            await next();
        });

        _app.MapGet(PhienBanGiaoThuc.DuongDanKiemTra, () => Results.Text($"CDNT/{PhienBanGiaoThuc.HienTai}"));

        _app.MapPost(PhienBanGiaoThuc.DuongDanDongBo, async (HttpContext ctx) =>
        {
            using var ms = new MemoryStream();
            await ctx.Request.Body.CopyToAsync(ms, ctx.RequestAborted);
            try
            {
                var yc = maHoa.GiaiMa<YeuCauDongBo>(ms.ToArray());
                var ph = await xuLy.XuLyAsync(yc, ctx.RequestAborted);
                return Results.Bytes(maHoa.MaHoa(ph), "application/octet-stream");
            }
            catch (LoiDongBo ex)
            {
                return Results.Text(ex.Message, statusCode: StatusCodes.Status400BadRequest);
            }
        });
    }

    public IEnumerable<string> DiaChi => _app.Urls;

    public Task BatDauAsync(CancellationToken ct = default) => _app.StartAsync(ct);

    public Task DungAsync(CancellationToken ct = default) => _app.StopAsync(ct);

    public async ValueTask DisposeAsync() => await _app.DisposeAsync();
}
