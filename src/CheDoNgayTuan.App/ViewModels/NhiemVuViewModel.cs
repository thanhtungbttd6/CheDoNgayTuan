using System.Collections.ObjectModel;
using CheDoNgayTuan.Core.DomainModel;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using Microsoft.EntityFrameworkCore;

namespace CheDoNgayTuan.App.ViewModels;

public sealed record DongNhiemVu(NhiemVu NhiemVu, string DonViNhan, TrangThaiNhiemVu TrangThai, int PhanTram, string? BaoCao)
{
    public bool QuaHan => DateTime.Now > NhiemVu.HanHoanThanh && TrangThai is not (TrangThaiNhiemVu.HoanThanh or TrangThaiNhiemVu.Huy);
}

public sealed partial class NhiemVuViewModel : ViewModelCoBan
{
    public IReadOnlyList<DonVi> DsDonViCapDuoi { get; }
    public Array DsUuTien { get; } = Enum.GetValues<MucDoUuTien>();
    public Array DsTrangThai { get; } = Enum.GetValues<TrangThaiNhiemVu>();

    public ObservableCollection<DongNhiemVu> DaGiao { get; } = [];
    public ObservableCollection<DongNhiemVu> DuocGiao { get; } = [];

    // Giao nhiệm vụ mới
    [ObservableProperty] private DonVi? _donViNhan;
    [ObservableProperty] private string _tieuDe = "";
    [ObservableProperty] private string _noiDung = "";
    [ObservableProperty] private DateTime _han = DateTime.Today.AddDays(1).AddHours(17);
    [ObservableProperty] private MucDoUuTien _uuTien = MucDoUuTien.BinhThuong;

    // Báo cáo tiến độ nhiệm vụ được giao
    [ObservableProperty] private DongNhiemVu? _nhiemVuNhanChon;
    [ObservableProperty] private TrangThaiNhiemVu _trangThaiMoi = TrangThaiNhiemVu.DangThucHien;
    [ObservableProperty] private int _phanTram;
    [ObservableProperty] private string _baoCao = "";

    public NhiemVuViewModel(PhienLamViec phien) : base(phien)
    {
        DsDonViCapDuoi = phien.Cay.DonViVaCapDuoi(phien.Nut.DonViId).Where(d => d.Id != phien.Nut.DonViId).ToList();
        DonViNhan = DsDonViCapDuoi.FirstOrDefault();
        _ = TaiAsync();
    }

    [RelayCommand]
    private Task TaiAsync() => ChayAsync(async () =>
    {
        var minh = Phien.Nut.DonViId;
        await using var db = Phien.TaoDb();
        var nhiemVus = await db.NhiemVus.AsNoTracking()
            .Where(n => !n.DaXoa && (n.DonViGiaoId == minh || n.DonViNhanId == minh))
            .OrderByDescending(n => n.HanHoanThanh).ToListAsync();
        var ids = nhiemVus.Select(n => n.Id).ToList();
        var tienDo = (await db.TienDoNhiemVus.AsNoTracking().Where(t => ids.Contains(t.NhiemVuId) && !t.DaXoa).ToListAsync())
            .GroupBy(t => t.NhiemVuId).ToDictionary(g => g.Key, g => g.OrderByDescending(t => t.CapNhatLucUtc).First());

        DongNhiemVu Dong(NhiemVu n) => tienDo.TryGetValue(n.Id, out var t)
            ? new(n, Phien.Cay.Tim(n.DonViNhanId)?.TenDonVi ?? "", t.TrangThai, t.PhanTramHoanThanh, t.BaoCao)
            : new(n, Phien.Cay.Tim(n.DonViNhanId)?.TenDonVi ?? "", TrangThaiNhiemVu.MoiGiao, 0, null);

        DaGiao.Clear();
        foreach (var n in nhiemVus.Where(n => n.DonViGiaoId == minh)) DaGiao.Add(Dong(n));
        DuocGiao.Clear();
        foreach (var n in nhiemVus.Where(n => n.DonViNhanId == minh)) DuocGiao.Add(Dong(n));
    });

    [RelayCommand]
    private Task GiaoAsync() => ChayAsync(async () =>
    {
        var nd = Phien.NguoiDung!;
        if (DonViNhan is null) throw new ArgumentException("Chọn đơn vị nhận.");
        YeuCauQuyen(Phien.PhanQuyen.DuocGiaoNhiemVu(nd, DonViNhan.Id), "giao nhiệm vụ cho đơn vị này");
        if (string.IsNullOrWhiteSpace(TieuDe)) throw new ArgumentException("Nhập tiêu đề nhiệm vụ.");
        await using var db = Phien.TaoDb();
        db.NhiemVus.Add(new NhiemVu
        {
            TieuDe = TieuDe.Trim(), NoiDung = NoiDung.Trim(), DonViGiaoId = nd.DonViId, DonViNhanId = DonViNhan.Id,
            DonViSoHuuId = nd.DonViId, HanHoanThanh = Han, UuTien = UuTien, NguoiGiao = nd.HoTen,
        });
        await db.SaveChangesAsync();
        TieuDe = NoiDung = "";
        await TaiAsync();
        ThongBao = $"Đã giao nhiệm vụ cho {DonViNhan.TenDonVi}. Nhiệm vụ sẽ đến đơn vị ở lần đồng bộ tới.";
    });

    [RelayCommand]
    private Task BaoCaoTienDoAsync() => ChayAsync(async () =>
    {
        var nd = Phien.NguoiDung!;
        if (NhiemVuNhanChon is null) throw new ArgumentException("Chọn nhiệm vụ được giao.");
        YeuCauQuyen(Phien.PhanQuyen.DuocGhiChoDonVi(nd, nd.DonViId), "báo cáo tiến độ");
        await using var db = Phien.TaoDb();
        db.TienDoNhiemVus.Add(new TienDoNhiemVu
        {
            NhiemVuId = NhiemVuNhanChon.NhiemVu.Id, DonViId = nd.DonViId, DonViSoHuuId = nd.DonViId,
            TrangThai = TrangThaiMoi, PhanTramHoanThanh = Math.Clamp(PhanTram, 0, 100), BaoCao = BaoCao.Trim(),
        });
        await db.SaveChangesAsync();
        BaoCao = "";
        await TaiAsync();
        ThongBao = "Đã ghi tiến độ. Cấp trên nhận được ở lần đồng bộ tới.";
    });
}
