using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Design;

namespace CheDoNgayTuan.Data;

public static class TaoCsdl
{
    public static DbContextOptions<AppDbContext> TuyChon(string duongDanFile) =>
        new DbContextOptionsBuilder<AppDbContext>()
            .UseSqlite($"Data Source={duongDanFile};Foreign Keys=True")
            .Options;

    /// <summary>Mở CSDL và áp dụng migration còn thiếu. Gọi một lần khi ứng dụng khởi động.</summary>
    public static async Task<AppDbContext> MoVaCapNhatAsync(string duongDanFile, string maMay, CancellationToken ct = default)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(duongDanFile))!);
        var db = new AppDbContext(TuyChon(duongDanFile)) { MaMay = maMay };
        await db.Database.MigrateAsync(ct);
        await db.Database.ExecuteSqlRawAsync("PRAGMA journal_mode=WAL;", ct);
        return db;
    }
}

/// <summary>Dùng cho lệnh `dotnet ef migrations add ...` lúc phát triển.</summary>
public sealed class AppDbContextDesignFactory : IDesignTimeDbContextFactory<AppDbContext>
{
    public AppDbContext CreateDbContext(string[] args) => new(TaoCsdl.TuyChon("design-time.db"));
}
