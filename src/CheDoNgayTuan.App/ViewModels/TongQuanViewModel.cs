using System.Collections.ObjectModel;
using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Core.Services;
using CheDoNgayTuan.Data.DichVu;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;

namespace CheDoNgayTuan.App.ViewModels;

public sealed partial class TongQuanViewModel : ViewModelCoBan
{
    [ObservableProperty] private DateTime _ngay = DateTime.Today;

    // Ô số liệu
    [ObservableProperty] private int _tongQuanSo;
    [ObservableProperty] private int _coMat;
    [ObservableProperty] private int _vangMat;
    [ObservableProperty] private double _tyLeCoMat;
    [ObservableProperty] private string _chiTietVang = "";
    [ObservableProperty] private int _soCanhBao;

    /// <summary>Hàng 0: đơn vị mình; các hàng sau: cấp dưới trực tiếp (dùng cho biểu đồ).</summary>
    public ObservableCollection<SoLieuQuanSo> BangQuanSo { get; } = [];
    public ObservableCollection<SoLieuQuanSo> QuanSoCapDuoi { get; } = [];
    public ObservableCollection<MucNhacViec> NhacViec { get; } = [];
    public ObservableCollection<KetQuaCheDoDonVi> KetQuaCheDoTuan { get; } = [];

    public TongQuanViewModel(PhienLamViec phien) : base(phien) => _ = LamMoiAsync();

    partial void OnNgayChanged(DateTime value) => _ = LamMoiAsync();

    [RelayCommand]
    private Task LamMoiAsync() => ChayAsync(async () =>
    {
        var ngay = DateOnly.FromDateTime(Ngay);
        await using var db = Phien.TaoDb();

        var bang = await DichVuThongKe.QuanSoTheoNgayAsync(db, Phien.Nut.DonViId, ngay);
        BangQuanSo.Clear();
        QuanSoCapDuoi.Clear();
        foreach (var s in bang) BangQuanSo.Add(s);
        foreach (var s in bang.Skip(1)) QuanSoCapDuoi.Add(s);

        var minh = bang[0];
        TongQuanSo = minh.TongQuanSo;
        CoMat = minh.CoMat;
        VangMat = minh.VangMat;
        TyLeCoMat = minh.TyLeCoMat;
        ChiTietVang = minh.VangTheoLyDo.Count == 0
            ? "Không có quân nhân vắng"
            : string.Join(" · ", minh.VangTheoLyDo.OrderByDescending(kv => kv.Value).Select(kv => $"{HienThi.Chu(kv.Key)} {kv.Value}"));

        NhacViec.Clear();
        foreach (var m in await DichVuThongKe.NhacViecAsync(db, Phien.Nut.DonViId, DateTime.Now, Phien.CauHinhNhacViec)) NhacViec.Add(m);
        SoCanhBao = NhacViec.Count(m => m.CanhBao);

        // Tuần bắt đầu từ thứ Hai.
        var dauTuan = ngay.AddDays(-(((int)ngay.DayOfWeek + 6) % 7));
        KetQuaCheDoTuan.Clear();
        foreach (var k in await DichVuThongKe.KetQuaCheDoAsync(db, Phien.Nut.DonViId, dauTuan, dauTuan.AddDays(6))) KetQuaCheDoTuan.Add(k);
    });
}
