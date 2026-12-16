using System.Windows.Threading;
using CheDoNgayTuan.Sync;
using CheDoNgayTuan.Sync.BaoMat;
using CheDoNgayTuan.Sync.Kenh;

namespace CheDoNgayTuan.App;

/// <summary>
/// Chạy nền: (1) máy chủ đồng bộ cho cấp dưới nếu được bật, (2) tự động đồng bộ lên cấp trên theo chu kỳ.
/// Không có cấu hình khoá / địa chỉ thì không làm gì – phần mềm vẫn dùng được hoàn toàn độc lập.
/// </summary>
public sealed class DichVuDongBoNen(PhienLamViec phien) : IAsyncDisposable
{
    private MayChuHttpLan? _mayChu;
    private KenhHttpLan? _kenh;
    private MayKhachDongBo? _mayKhach;
    private DispatcherTimer? _henGio;
    private int _dangChay;

    public event Action<string>? CoThongBao;
    public string TrangThai { get; private set; } = "Chưa cấu hình đồng bộ";
    public bool CoCapTren => _mayKhach is not null;

    public async Task KhoiDongAsync()
    {
        var nut = phien.Nut;
        if (string.IsNullOrWhiteSpace(nut.KhoaBiMat)) { TrangThai = "Chưa có khoá đồng bộ – đang chạy độc lập"; return; }
        MaHoaGoiTin maHoa;
        try { maHoa = new MaHoaGoiTin(nut.KhoaBiMat); }
        catch (ArgumentException ex) { TrangThai = $"Khoá đồng bộ không hợp lệ ({ex.Message}) – đang chạy độc lập"; return; }

        if (nut.BatMayChu)
        {
            try
            {
                _mayChu = new MayChuHttpLan(new MayChuDongBo(phien.TaoDb, nut), maHoa);
                await _mayChu.BatDauAsync();
                TrangThai = $"Máy chủ đồng bộ đang nghe {nut.DiaChiLangNghe}:{nut.CongLangNghe}";
            }
            catch (Exception ex) when (ex is System.IO.IOException or FormatException or System.Net.Sockets.SocketException)
            {
                // Sai IP / cổng bị chiếm: vẫn cho dùng phần mềm, báo lỗi trên thanh trạng thái.
                _mayChu = null;
                TrangThai = $"Không mở được máy chủ đồng bộ {nut.DiaChiLangNghe}:{nut.CongLangNghe}: {ex.Message}";
            }
        }

        if (!string.IsNullOrWhiteSpace(nut.DiaChiCapTren))
        {
            _kenh = new KenhHttpLan(nut.DiaChiCapTren, maHoa);
            _mayKhach = new MayKhachDongBo(phien.TaoDb, nut, _kenh);
            if (nut.ChuKyDongBoGiay > 0)
            {
                _henGio = new DispatcherTimer { Interval = TimeSpan.FromSeconds(nut.ChuKyDongBoGiay) };
                _henGio.Tick += async (_, _) => await DongBoNgayAsync();
                _henGio.Start();
            }
        }
    }

    public async Task<string> DongBoNgayAsync()
    {
        if (_mayKhach is null) return "Máy này không có cấp trên để đồng bộ";
        if (Interlocked.Exchange(ref _dangChay, 1) == 1) return "Đang đồng bộ...";
        try
        {
            var kq = await Task.Run(() => _mayKhach.DongBoAsync());
            TrangThai = $"Đồng bộ lúc {kq.KetThucLucUtc.ToLocalTime():HH:mm:ss}: gửi {kq.DaGuiLen}, nhận {kq.DaNhanXuong}"
                        + (kq.TuChoi.Count > 0 ? $", {kq.TuChoi.Count} bản ghi bị từ chối" : "");
        }
        catch (Exception ex) when (ex is LoiDongBo or HttpRequestException or TaskCanceledException)
        {
            TrangThai = $"Lỗi đồng bộ ({DateTime.Now:HH:mm:ss}): {ex.Message}";
        }
        finally
        {
            Interlocked.Exchange(ref _dangChay, 0);
        }
        CoThongBao?.Invoke(TrangThai);
        return TrangThai;
    }

    public async ValueTask DisposeAsync()
    {
        _henGio?.Stop();
        _kenh?.Dispose();
        if (_mayChu is not null) await _mayChu.DisposeAsync();
    }
}
