using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Data;
using CheDoNgayTuan.Data.DichVu;
using CheDoNgayTuan.Sync.BaoMat;
using CheDoNgayTuan.Sync.Kenh;

namespace CheDoNgayTuan.Sync.Tests;

/// <summary>
/// Dựng 4 "máy" trên ổ đĩa tạm, mỗi máy một file SQLite riêng:
/// Tiểu đoàn ← Đại đội 1 ← Trung đội 1, Trung đội 2. Kết nối bằng kênh trực tiếp (không cần LAN).
/// </summary>
public sealed class MoiTruongBaCap : IAsyncDisposable
{
    public static readonly NutCauTruc CauTruc = new()
    {
        Id = Guid.Parse("10000000-0000-0000-0000-000000000001"), Ma = "TD1", Ten = "Tiểu đoàn 1", Cap = CapDonVi.TieuDoan,
        CapDuoi =
        [
            new()
            {
                Id = Guid.Parse("20000000-0000-0000-0000-000000000001"), Ma = "DD1", Ten = "Đại đội 1", Cap = CapDonVi.DaiDoi,
                CapDuoi =
                [
                    new() { Id = Guid.Parse("30000000-0000-0000-0000-000000000001"), Ma = "B1", Ten = "Trung đội 1", Cap = CapDonVi.TrungDoi },
                    new() { Id = Guid.Parse("30000000-0000-0000-0000-000000000002"), Ma = "B2", Ten = "Trung đội 2", Cap = CapDonVi.TrungDoi },
                ],
            },
        ],
    };

    public static Guid IdTieuDoan => CauTruc.Id;
    public static Guid IdDaiDoi1 => CauTruc.CapDuoi[0].Id;
    public static Guid IdTrungDoi1 => CauTruc.CapDuoi[0].CapDuoi[0].Id;
    public static Guid IdTrungDoi2 => CauTruc.CapDuoi[0].CapDuoi[1].Id;

    public string ThuMuc { get; } = Path.Combine(Path.GetTempPath(), "cdnt-test-" + Guid.NewGuid().ToString("N"));
    public string Khoa { get; } = MaHoaGoiTin.SinhKhoaMoi();

    public Nut TieuDoan { get; private set; } = null!;
    public Nut DaiDoi1 { get; private set; } = null!;
    public Nut TrungDoi1 { get; private set; } = null!;
    public Nut TrungDoi2 { get; private set; } = null!;

    public static async Task<MoiTruongBaCap> TaoAsync()
    {
        var mt = new MoiTruongBaCap();
        Directory.CreateDirectory(mt.ThuMuc);
        mt.TieuDoan = await mt.TaoNutAsync("TD1", IdTieuDoan, null);
        mt.DaiDoi1 = await mt.TaoNutAsync("DD1", IdDaiDoi1, mt.TieuDoan);
        mt.TrungDoi1 = await mt.TaoNutAsync("B1", IdTrungDoi1, mt.DaiDoi1);
        mt.TrungDoi2 = await mt.TaoNutAsync("B2", IdTrungDoi2, mt.DaiDoi1);
        await using (var db = mt.TieuDoan.TaoDb())
            await DichVuKhoiTao.TaoCheDoMacDinhAsync(db, IdTieuDoan);
        return mt;
    }

    private async Task<Nut> TaoNutAsync(string ma, Guid donViId, Nut? capTren)
    {
        var duongDan = Path.Combine(ThuMuc, ma + ".db");
        await using (var db = await TaoCsdl.MoVaCapNhatAsync(duongDan, ma))
            await DichVuKhoiTao.NapCauTrucAsync(db, CauTruc);

        var cauHinh = new CauHinhNut { MaMay = ma, DonViId = donViId, KhoaBiMat = Khoa, KichThuocLo = 7 };
        var nut = new Nut(ma, duongDan, cauHinh);
        if (capTren is not null)
            nut.KetNoi(new KenhTrucTiep(capTren.MayChu, new MaHoaGoiTin(Khoa), new MaHoaGoiTin(Khoa)));
        return nut;
    }

    public async ValueTask DisposeAsync()
    {
        Microsoft.Data.Sqlite.SqliteConnection.ClearAllPools();
        await Task.Yield();
        try { Directory.Delete(ThuMuc, true); } catch (IOException) { }
    }

    public sealed class Nut(string ma, string duongDan, CauHinhNut cauHinh)
    {
        public string Ma => ma;
        public CauHinhNut CauHinh => cauHinh;
        public AppDbContext TaoDb() => new(TaoCsdl.TuyChon(duongDan)) { MaMay = ma, NguoiDungHienTai = "test@" + ma };
        public MayChuDongBo MayChu => new(TaoDb, cauHinh);
        public MayKhachDongBo? MayKhach { get; private set; }
        public void KetNoi(IKenhDongBo kenh) => MayKhach = new MayKhachDongBo(TaoDb, cauHinh, kenh);
        public Task<KetQuaPhienDongBo> DongBoAsync() => MayKhach!.DongBoAsync();
    }
}
