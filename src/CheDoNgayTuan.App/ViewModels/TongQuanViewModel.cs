using System.Collections.ObjectModel;
using CheDoNgayTuan.Core.Services;
using CheDoNgayTuan.Data.DichVu;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;

namespace CheDoNgayTuan.App.ViewModels;

public sealed partial class TongQuanViewModel : ViewModelCoBan
{
    [ObservableProperty] private DateTime _ngay = DateTime.Today;

    public ObservableCollection<SoLieuQuanSo> BangQuanSo { get; } = [];
    public ObservableCollection<MucNhacViec> NhacViec { get; } = [];
    public ObservableCollection<KetQuaCheDoDonVi> KetQuaCheDoTuan { get; } = [];

    public TongQuanViewModel(PhienLamViec phien) : base(phien) => _ = LamMoiAsync();

    partial void OnNgayChanged(DateTime value) => _ = LamMoiAsync();

    [RelayCommand]
    private Task LamMoiAsync() => ChayAsync(async () =>
    {
        var ngay = DateOnly.FromDateTime(Ngay);
        await using var db = Phien.TaoDb();

        BangQuanSo.Clear();
        foreach (var s in await DichVuThongKe.QuanSoTheoNgayAsync(db, Phien.Nut.DonViId, ngay)) BangQuanSo.Add(s);

        NhacViec.Clear();
        foreach (var m in await DichVuThongKe.NhacViecAsync(db, Phien.Nut.DonViId, DateTime.Now, Phien.CauHinhNhacViec)) NhacViec.Add(m);

        // Tuần bắt đầu từ thứ Hai.
        var dauTuan = ngay.AddDays(-(((int)ngay.DayOfWeek + 6) % 7));
        KetQuaCheDoTuan.Clear();
        foreach (var k in await DichVuThongKe.KetQuaCheDoAsync(db, Phien.Nut.DonViId, dauTuan, dauTuan.AddDays(6))) KetQuaCheDoTuan.Add(k);
    });
}
