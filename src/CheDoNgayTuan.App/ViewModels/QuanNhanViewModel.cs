using System.Collections.ObjectModel;
using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Core.Services;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using Microsoft.EntityFrameworkCore;

namespace CheDoNgayTuan.App.ViewModels;

public sealed partial class QuanNhanViewModel : ViewModelCoBan
{
    public IReadOnlyList<DonVi> DsDonVi { get; }
    public Array DsCapBac { get; } = Enum.GetValues<CapBac>();
    public Array DsDoiTuong { get; } = Enum.GetValues<DoiTuongQuanNhan>();
    public Array DsLyDo { get; } = Enum.GetValues<LyDoVangMat>();

    [ObservableProperty] private DonVi? _donViChon;
    [ObservableProperty] private string _timKiem = "";
    [ObservableProperty] private QuanNhan? _quanNhanChon;

    // Form thêm mới
    [ObservableProperty] private string _hoTen = "";
    [ObservableProperty] private CapBac _capBac = CapBac.BinhNhi;
    [ObservableProperty] private string _chucVu = "Chiến sĩ";
    [ObservableProperty] private DoiTuongQuanNhan _doiTuong = DoiTuongQuanNhan.HaSiQuanBinhSi;

    // Form vắng mặt
    [ObservableProperty] private LyDoVangMat _lyDo = LyDoVangMat.Phep;
    [ObservableProperty] private DateTime _tuNgay = DateTime.Today;
    [ObservableProperty] private DateTime? _denNgay;

    public ObservableCollection<QuanNhan> DanhSach { get; } = [];
    public ObservableCollection<VangMat> VangMatHienTai { get; } = [];

    public bool DuocSua => DonViChon is not null && Phien.PhanQuyen.DuocGhiChoDonVi(Phien.NguoiDung!, DonViChon.Id);

    public QuanNhanViewModel(PhienLamViec phien) : base(phien)
    {
        DsDonVi = phien.Cay.DonViVaCapDuoi(phien.Nut.DonViId).ToList();
        DonViChon = DsDonVi.FirstOrDefault();
    }

    partial void OnDonViChonChanged(DonVi? value)
    {
        OnPropertyChanged(nameof(DuocSua));
        _ = TaiAsync();
    }

    partial void OnTimKiemChanged(string value) => _ = TaiAsync();

    [RelayCommand]
    private Task TaiAsync() => ChayAsync(async () =>
    {
        if (DonViChon is null) return;
        var phamVi = Phien.Cay.IdDonViVaCapDuoi(DonViChon.Id).ToList();
        await using var db = Phien.TaoDb();
        var q = db.QuanNhans.AsNoTracking().Where(x => phamVi.Contains(x.DonViId) && !x.DaXoa);
        if (!string.IsNullOrWhiteSpace(TimKiem)) q = q.Where(x => x.HoTen.Contains(TimKiem));
        var ds = await q.OrderBy(x => x.DonViId).ThenBy(x => x.HoTen).ToListAsync();
        DanhSach.Clear();
        foreach (var x in ds) DanhSach.Add(x);

        var homNay = DateOnly.FromDateTime(DateTime.Today);
        var ids = ds.Select(x => x.Id).ToList();
        var vang = await db.VangMats.AsNoTracking()
            .Where(v => ids.Contains(v.QuanNhanId) && !v.DaXoa && v.TuNgay <= homNay && (v.DenNgay == null || v.DenNgay >= homNay))
            .ToListAsync();
        VangMatHienTai.Clear();
        foreach (var v in vang) VangMatHienTai.Add(v);
    });

    [RelayCommand]
    private Task ThemAsync() => ChayAsync(async () =>
    {
        YeuCauQuyen(DuocSua, "thêm quân nhân cho đơn vị này (chỉ đơn vị mình mới được cập nhật)");
        if (string.IsNullOrWhiteSpace(HoTen)) throw new ArgumentException("Nhập họ và tên.");
        await using var db = Phien.TaoDb();
        db.QuanNhans.Add(new QuanNhan
        {
            HoTen = HoTen.Trim(), CapBac = CapBac, ChucVu = ChucVu.Trim(), DoiTuong = DoiTuong,
            DonViId = DonViChon!.Id, DonViSoHuuId = DonViChon.Id, NgayVeDonVi = DateOnly.FromDateTime(DateTime.Today),
        });
        await db.SaveChangesAsync();
        HoTen = "";
        await TaiAsync();
        ThongBao = "Đã thêm quân nhân.";
    });

    [RelayCommand]
    private Task GhiVangMatAsync() => ChayAsync(async () =>
    {
        if (QuanNhanChon is null) throw new ArgumentException("Chọn quân nhân trong danh sách.");
        YeuCauQuyen(Phien.PhanQuyen.DuocGhi(Phien.NguoiDung!, QuanNhanChon), "cập nhật quân nhân thuộc đơn vị khác");
        await using var db = Phien.TaoDb();
        db.VangMats.Add(new VangMat
        {
            QuanNhanId = QuanNhanChon.Id, DonViSoHuuId = QuanNhanChon.DonViSoHuuId, LyDo = LyDo,
            TuNgay = DateOnly.FromDateTime(TuNgay), DenNgay = DenNgay is { } d ? DateOnly.FromDateTime(d) : null,
        });
        await db.SaveChangesAsync();
        await TaiAsync();
        ThongBao = $"Đã ghi vắng mặt: {QuanNhanChon?.HoTen}.";
    });

    [RelayCommand]
    private Task ChotQuanSoAsync() => ChayAsync(async () =>
    {
        var nd = Phien.NguoiDung!;
        YeuCauQuyen(Phien.PhanQuyen.DuocGhiChoDonVi(nd, nd.DonViId), "chốt quân số");
        var ngay = DateOnly.FromDateTime(DateTime.Today);
        await using var db = Phien.TaoDb();
        var cay = Phien.Cay;
        var phamVi = cay.IdDonViVaCapDuoi(nd.DonViId).ToList();
        var qn = await db.QuanNhans.AsNoTracking().Where(x => phamVi.Contains(x.DonViId)).ToListAsync();
        var ids = qn.Select(x => x.Id).ToList();
        var vm = await db.VangMats.AsNoTracking().Where(v => ids.Contains(v.QuanNhanId)).ToListAsync();
        var s = new ThongKeQuanSo(cay).Tinh(nd.DonViId, ngay, qn, vm);

        var cu = await db.XacNhanQuanSos.FirstOrDefaultAsync(x => x.DonViId == nd.DonViId && x.Ngay == ngay && !x.DaXoa);
        var xn = cu ?? db.XacNhanQuanSos.Add(new XacNhanQuanSo { DonViId = nd.DonViId, DonViSoHuuId = nd.DonViId, Ngay = ngay }).Entity;
        xn.TongQuanSo = s.TongQuanSo;
        xn.CoMat = s.CoMat;
        xn.VangMat = s.VangMat;
        xn.NguoiXacNhan = nd.HoTen;
        xn.XacNhanLucUtc = DateTime.UtcNow;
        await db.SaveChangesAsync();
        ThongBao = $"Đã chốt quân số {ngay:dd/MM/yyyy}: tổng {s.TongQuanSo}, có mặt {s.CoMat}, vắng {s.VangMat}.";
    });

    public string TenDonVi(Guid id) => Phien.Cay.Tim(id)?.TenDonVi ?? "";
}
