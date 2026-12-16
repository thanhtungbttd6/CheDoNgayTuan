using System.Collections.ObjectModel;
using CheDoNgayTuan.Data;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using Microsoft.EntityFrameworkCore;

namespace CheDoNgayTuan.App.ViewModels;

public sealed partial class DongBoViewModel : ViewModelCoBan
{
    private readonly DichVuDongBoNen _dongBo;

    [ObservableProperty] private string _trangThai;

    public string ThongTinMay { get; }
    public ObservableCollection<BanGhiThayDoi> LichSu { get; } = [];

    public DongBoViewModel(PhienLamViec phien, DichVuDongBoNen dongBo) : base(phien)
    {
        _dongBo = dongBo;
        _trangThai = dongBo.TrangThai;
        var n = phien.Nut;
        ThongTinMay = $"Mã máy: {n.MaMay}\nĐơn vị: {phien.DonViMinh?.TenDonVi}\n"
                    + $"Cấp trên: {(string.IsNullOrWhiteSpace(n.DiaChiCapTren) ? "(không có)" : n.DiaChiCapTren)}\n"
                    + $"Máy chủ cho cấp dưới: {(n.BatMayChu ? $"bật, {n.DiaChiLangNghe}:{n.CongLangNghe}" : "tắt")}\n"
                    + $"Khoá đồng bộ: {(string.IsNullOrWhiteSpace(n.KhoaBiMat) ? "CHƯA CẤU HÌNH" : "đã cấu hình")}";
        _ = TaiLichSuAsync();
    }

    [RelayCommand]
    private async Task DongBoNgayAsync()
    {
        TrangThai = "Đang đồng bộ...";
        TrangThai = await _dongBo.DongBoNgayAsync();
        await TaiLichSuAsync();
    }

    [RelayCommand]
    private Task TaiLichSuAsync() => ChayAsync(async () =>
    {
        await using var db = Phien.TaoDb();
        var ds = await db.NhatKyThayDoi.AsNoTracking().OrderByDescending(b => b.SoThuTu).Take(200).ToListAsync();
        LichSu.Clear();
        foreach (var b in ds) LichSu.Add(b);
    });
}
