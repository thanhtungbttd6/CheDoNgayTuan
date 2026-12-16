using System.Collections.ObjectModel;
using CheDoNgayTuan.Core.DomainModel;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using Microsoft.EntityFrameworkCore;

namespace CheDoNgayTuan.App.ViewModels;

/// <summary>Một dòng chế độ trong ngày, kèm kết quả của đơn vị.</summary>
public sealed partial class DongCheDo(CheDoMau cheDo) : ObservableObject
{
    public CheDoMau CheDo { get; } = cheDo;
    public Guid? KetQuaId { get; set; }
    [ObservableProperty] private TrangThaiThucHien _trangThai;
    [ObservableProperty] private int? _quanSoThamGia;
    [ObservableProperty] private string? _noiDungCanKhacPhuc;
    [ObservableProperty] private bool _daXacNhan;
}

public sealed partial class CheDoViewModel : ViewModelCoBan
{
    public Array DsTrangThai { get; } = Enum.GetValues<TrangThaiThucHien>();
    public IReadOnlyList<DonVi> DsDonVi { get; }

    [ObservableProperty] private DateTime _ngay = DateTime.Today;
    [ObservableProperty] private DonVi? _donViChon;

    public ObservableCollection<DongCheDo> DanhSach { get; } = [];

    public CheDoViewModel(PhienLamViec phien) : base(phien)
    {
        DsDonVi = phien.Cay.DonViVaCapDuoi(phien.Nut.DonViId).ToList();
        DonViChon = DsDonVi.FirstOrDefault();
    }

    partial void OnNgayChanged(DateTime value) => _ = TaiAsync();
    partial void OnDonViChonChanged(DonVi? value) => _ = TaiAsync();

    [RelayCommand]
    private Task TaiAsync() => ChayAsync(async () =>
    {
        if (DonViChon is null) return;
        var ngay = DateOnly.FromDateTime(Ngay);
        await using var db = Phien.TaoDb();
        var cheDos = (await db.CheDoMaus.AsNoTracking().Where(c => !c.DaXoa && c.DangApDung).ToListAsync())
            .Where(c => c.ApDungVaoNgay(ngay)).OrderBy(c => c.GioBatDau).ThenBy(c => c.ThuTu);
        var ketQuas = await db.KetQuaCheDos.AsNoTracking()
            .Where(k => k.DonViId == DonViChon.Id && k.Ngay == ngay && !k.DaXoa).ToListAsync();

        DanhSach.Clear();
        foreach (var c in cheDos)
        {
            var k = ketQuas.FirstOrDefault(x => x.CheDoMauId == c.Id);
            DanhSach.Add(new DongCheDo(c)
            {
                KetQuaId = k?.Id, TrangThai = k?.TrangThai ?? TrangThaiThucHien.ChuaCapNhat,
                QuanSoThamGia = k?.QuanSoThamGia, NoiDungCanKhacPhuc = k?.NoiDungCanKhacPhuc, DaXacNhan = k?.DaXacNhan ?? false,
            });
        }
    });

    [RelayCommand]
    private Task LuuAsync() => ChayAsync(async () =>
    {
        YeuCauQuyen(DonViChon is not null && Phien.PhanQuyen.DuocGhiChoDonVi(Phien.NguoiDung!, DonViChon.Id),
            "cập nhật kết quả cho đơn vị này (chỉ đơn vị mình)");
        var ngay = DateOnly.FromDateTime(Ngay);
        await using var db = Phien.TaoDb();
        var soDong = 0;
        foreach (var d in DanhSach.Where(d => d.TrangThai != TrangThaiThucHien.ChuaCapNhat))
        {
            var k = d.KetQuaId is { } id ? await db.KetQuaCheDos.FindAsync(id) : null;
            if (k is null)
            {
                k = new KetQuaCheDo { DonViId = DonViChon!.Id, DonViSoHuuId = DonViChon.Id, CheDoMauId = d.CheDo.Id, Ngay = ngay };
                db.KetQuaCheDos.Add(k);
                d.KetQuaId = k.Id;
            }
            if (k.TrangThai == d.TrangThai && k.QuanSoThamGia == d.QuanSoThamGia && k.NoiDungCanKhacPhuc == d.NoiDungCanKhacPhuc) continue;
            k.TrangThai = d.TrangThai;
            k.QuanSoThamGia = d.QuanSoThamGia;
            k.NoiDungCanKhacPhuc = d.NoiDungCanKhacPhuc;
            k.DaXacNhan = false; // sửa kết quả thì phải xác nhận lại
            soDong++;
        }
        await db.SaveChangesAsync();
        await TaiAsync();
        ThongBao = $"Đã lưu {soDong} nội dung.";
    });

    [RelayCommand]
    private Task XacNhanAsync() => ChayAsync(async () =>
    {
        // Phiên bản 1: chỉ huy xác nhận kết quả của chính đơn vị mình (bản ghi thuộc sở hữu đơn vị).
        // Cấp trên xác nhận cho cấp dưới cần bản ghi xác nhận riêng – xem docs/04-KE-HOACH-PHIEN-BAN-1.md.
        var nd = Phien.NguoiDung!;
        YeuCauQuyen(DonViChon?.Id == nd.DonViId && Phien.PhanQuyen.DuocXacNhan(nd, nd.DonViId), "xác nhận kết quả");
        var ngay = DateOnly.FromDateTime(Ngay);
        await using var db = Phien.TaoDb();
        var ds = await db.KetQuaCheDos.Where(k => k.DonViId == nd.DonViId && k.Ngay == ngay && !k.DaXacNhan && !k.DaXoa).ToListAsync();
        foreach (var k in ds) { k.DaXacNhan = true; k.NguoiXacNhan = nd.HoTen; }
        await db.SaveChangesAsync();
        await TaiAsync();
        ThongBao = $"Đã xác nhận {ds.Count} nội dung.";
    });
}
