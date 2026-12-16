using System.Text.Json;
using CheDoNgayTuan.Core.DomainModel;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.ChangeTracking;

namespace CheDoNgayTuan.Data;

/// <summary>
/// CSDL cục bộ (SQLite) của một máy. Mỗi máy (mỗi đơn vị) có một file CSDL riêng,
/// chạy hoàn toàn offline; đồng bộ với cấp trên qua lớp Sync.
/// </summary>
public class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options)
{
    public static readonly JsonSerializerOptions JsonOptions = new(JsonSerializerDefaults.Web);

    public DbSet<DonVi> DonVis => Set<DonVi>();
    public DbSet<QuanNhan> QuanNhans => Set<QuanNhan>();
    public DbSet<VangMat> VangMats => Set<VangMat>();
    public DbSet<BienDongQuanSo> BienDongQuanSos => Set<BienDongQuanSo>();
    public DbSet<XacNhanQuanSo> XacNhanQuanSos => Set<XacNhanQuanSo>();
    public DbSet<CheDoMau> CheDoMaus => Set<CheDoMau>();
    public DbSet<KetQuaCheDo> KetQuaCheDos => Set<KetQuaCheDo>();
    public DbSet<NhiemVu> NhiemVus => Set<NhiemVu>();
    public DbSet<TienDoNhiemVu> TienDoNhiemVus => Set<TienDoNhiemVu>();
    public DbSet<NguoiDung> NguoiDungs => Set<NguoiDung>();
    public DbSet<BanGhiThayDoi> NhatKyThayDoi => Set<BanGhiThayDoi>();
    public DbSet<TrangThaiDongBo> TrangThaiDongBos => Set<TrangThaiDongBo>();

    /// <summary>Mã máy hiện tại, ghi vào nhật ký thay đổi. Đặt từ cấu hình khi khởi động.</summary>
    public string MaMay { get; set; } = Environment.MachineName;

    /// <summary>Người dùng đang thao tác, ghi vào trường CapNhatBoi.</summary>
    public string? NguoiDungHienTai { get; set; }

    /// <summary>
    /// true khi lớp Sync đang ghi dữ liệu nhận từ máy khác: giữ nguyên phiên bản / người sửa
    /// của bản ghi gốc thay vì tăng phiên bản.
    /// </summary>
    public bool DangApDungTuXa { get; set; }

    /// <summary>Máy nguồn của dữ liệu đang áp dụng từ xa (khi <see cref="DangApDungTuXa"/>).</summary>
    public string? MayNguonTuXa { get; set; }

    protected override void OnModelCreating(ModelBuilder b)
    {
        b.Entity<DonVi>(e =>
        {
            e.HasIndex(x => x.MaDonVi);
            e.HasIndex(x => x.DonViChaId);
        });
        b.Entity<QuanNhan>(e =>
        {
            e.HasIndex(x => x.DonViId);
            e.HasIndex(x => x.HoTen);
        });
        b.Entity<VangMat>().HasIndex(x => new { x.QuanNhanId, x.TuNgay });
        b.Entity<BienDongQuanSo>().HasIndex(x => x.QuanNhanId);
        b.Entity<XacNhanQuanSo>().HasIndex(x => new { x.DonViId, x.Ngay });
        b.Entity<KetQuaCheDo>().HasIndex(x => new { x.DonViId, x.Ngay, x.CheDoMauId });
        b.Entity<NhiemVu>().HasIndex(x => x.DonViNhanId);
        b.Entity<TienDoNhiemVu>().HasIndex(x => x.NhiemVuId);
        b.Entity<NguoiDung>().HasIndex(x => x.TenDangNhap).IsUnique();
        b.Entity<BanGhiThayDoi>(e =>
        {
            e.HasKey(x => x.SoThuTu);
            e.Property(x => x.SoThuTu).ValueGeneratedOnAdd();
            e.HasIndex(x => new { x.ThucTheId, x.PhienBan });
            e.HasIndex(x => x.DonViSoHuuId);
        });
        b.Entity<TrangThaiDongBo>().HasKey(x => x.Khoa);
    }

    public override int SaveChanges(bool acceptAllChangesOnSuccess)
    {
        GhiNhatKyThayDoi();
        return base.SaveChanges(acceptAllChangesOnSuccess);
    }

    public override Task<int> SaveChangesAsync(bool acceptAllChangesOnSuccess, CancellationToken ct = default)
    {
        GhiNhatKyThayDoi();
        return base.SaveChangesAsync(acceptAllChangesOnSuccess, ct);
    }

    private void GhiNhatKyThayDoi()
    {
        var bayGio = DateTime.UtcNow;
        var thayDoi = ChangeTracker.Entries<ThucTheDongBo>()
            .Where(e => e.State is EntityState.Added or EntityState.Modified or EntityState.Deleted)
            .ToList();

        foreach (var entry in thayDoi)
        {
            if (entry.State == EntityState.Deleted)
            {
                // Không xoá cứng: chuyển thành xoá mềm để lan truyền việc xoá sang máy khác.
                entry.State = EntityState.Modified;
                entry.Entity.DaXoa = true;
            }

            if (!DangApDungTuXa)
            {
                entry.Entity.PhienBan = entry.State == EntityState.Added && entry.Entity.PhienBan == 0
                    ? 1
                    : LayPhienBanGoc(entry) + 1;
                entry.Entity.CapNhatLucUtc = bayGio;
                entry.Entity.CapNhatBoi = NguoiDungHienTai ?? entry.Entity.CapNhatBoi;
            }

            NhatKyThayDoi.Add(TaoBanGhi(entry.Entity, DangApDungTuXa ? MayNguonTuXa ?? "?" : MaMay, bayGio));
        }
    }

    private static long LayPhienBanGoc(EntityEntry<ThucTheDongBo> entry) =>
        entry.State == EntityState.Added ? entry.Entity.PhienBan : entry.Property(x => x.PhienBan).OriginalValue;

    public static BanGhiThayDoi TaoBanGhi(ThucTheDongBo tt, string mayNguon, DateTime ghiLucUtc) => new()
    {
        LoaiThucThe = DanhSachThucTheDongBo.TenLoai(tt.GetType()),
        ThucTheId = tt.Id,
        DonViSoHuuId = tt.DonViSoHuuId,
        PhamViNhanId = tt.PhamViNhanId,
        PhienBan = tt.PhienBan,
        DaXoa = tt.DaXoa,
        DuLieuJson = JsonSerializer.Serialize(tt, tt.GetType(), JsonOptions),
        MayNguon = mayNguon,
        CapNhatBoi = tt.CapNhatBoi,
        CapNhatLucUtc = tt.CapNhatLucUtc,
        GhiLucUtc = ghiLucUtc,
    };

    public async Task<string?> DocTrangThaiAsync(string khoa, CancellationToken ct = default) =>
        (await TrangThaiDongBos.FindAsync([khoa], ct))?.GiaTri;

    public async Task GhiTrangThaiAsync(string khoa, string giaTri, CancellationToken ct = default)
    {
        var ban = await TrangThaiDongBos.FindAsync([khoa], ct);
        if (ban is null) TrangThaiDongBos.Add(new TrangThaiDongBo { Khoa = khoa, GiaTri = giaTri });
        else ban.GiaTri = giaTri;
    }
}
