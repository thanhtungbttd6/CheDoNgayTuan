using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Core.Security;
using Microsoft.EntityFrameworkCore;

namespace CheDoNgayTuan.Data.DichVu;

public static class DichVuXacThuc
{
    public static async Task<NguoiDung?> DangNhapAsync(AppDbContext db, string tenDangNhap, string matKhau, CancellationToken ct = default)
    {
        var nd = await db.NguoiDungs.FirstOrDefaultAsync(x => x.TenDangNhap == tenDangNhap, ct);
        if (nd is null || nd.BiKhoa || !MatKhau.KiemTra(matKhau, nd.MatKhauHash)) return null;
        return nd;
    }

    public static async Task DoiMatKhauAsync(AppDbContext db, Guid nguoiDungId, string matKhauMoi, CancellationToken ct = default)
    {
        if (matKhauMoi.Length < 8) throw new ArgumentException("Mật khẩu tối thiểu 8 ký tự");
        var nd = await db.NguoiDungs.FindAsync([nguoiDungId], ct) ?? throw new InvalidOperationException("Không tìm thấy tài khoản");
        nd.MatKhauHash = MatKhau.Bam(matKhauMoi);
        nd.PhaiDoiMatKhau = false;
        await db.SaveChangesAsync(ct);
    }
}
