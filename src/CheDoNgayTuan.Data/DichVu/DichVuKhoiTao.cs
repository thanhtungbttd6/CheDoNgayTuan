using System.Text.Json;
using System.Text.Json.Serialization;
using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Core.Security;
using CheDoNgayTuan.Core.Services;
using Microsoft.EntityFrameworkCore;

namespace CheDoNgayTuan.Data.DichVu;

/// <summary>Một nút trong file cấu trúc đơn vị (cau-truc-don-vi.json) do cấp Tiểu đoàn lập và phát cho các máy.</summary>
public sealed class NutCauTruc
{
    public Guid Id { get; set; }
    public string Ma { get; set; } = "";
    public string Ten { get; set; } = "";
    public CapDonVi Cap { get; set; }
    public List<NutCauTruc> CapDuoi { get; set; } = [];

    public IEnumerable<NutCauTruc> TatCa() => CapDuoi.SelectMany(c => c.TatCa()).Prepend(this);
}

/// <summary>Khởi tạo dữ liệu ban đầu cho một máy: cây đơn vị, danh mục chế độ, tài khoản quản trị.</summary>
public static class DichVuKhoiTao
{
    public static readonly JsonSerializerOptions JsonCauTruc = new(JsonSerializerDefaults.Web)
    {
        Converters = { new JsonStringEnumConverter() },
        WriteIndented = true,
    };

    public static NutCauTruc DocCauTruc(string duongDan) =>
        JsonSerializer.Deserialize<NutCauTruc>(File.ReadAllText(duongDan), JsonCauTruc)
        ?? throw new InvalidDataException("File cấu trúc đơn vị rỗng");

    /// <summary>
    /// Nạp cây đơn vị. Cây thuộc sở hữu đơn vị gốc (Tiểu đoàn); các máy cấp dưới
    /// cũng nạp cùng file để làm việc được ngay khi chưa đồng bộ lần nào (cùng Id, cùng phiên bản 1
    /// nên không gây xung đột khi đồng bộ sau này).
    /// </summary>
    public static async Task NapCauTrucAsync(AppDbContext db, NutCauTruc goc, CancellationToken ct = default)
    {
        if (await db.DonVis.AnyAsync(ct)) return;

        var dangApDung = db.DangApDungTuXa;
        db.DangApDungTuXa = true; // giữ phiên bản = 1 trên mọi máy
        db.MayNguonTuXa = "cau-truc";
        try
        {
            void Them(NutCauTruc nut, Guid? cha, int thuTu)
            {
                db.DonVis.Add(new DonVi
                {
                    Id = nut.Id, MaDonVi = nut.Ma, TenDonVi = nut.Ten, Cap = nut.Cap,
                    DonViChaId = cha, ThuTu = thuTu, DonViSoHuuId = goc.Id,
                    PhienBan = 1, CapNhatLucUtc = DateTime.UnixEpoch, CapNhatBoi = "cau-truc",
                });
                for (var i = 0; i < nut.CapDuoi.Count; i++) Them(nut.CapDuoi[i], nut.Id, i + 1);
            }
            Them(goc, null, 1);
            await db.SaveChangesAsync(ct);
        }
        finally
        {
            db.DangApDungTuXa = dangApDung;
            db.MayNguonTuXa = null;
        }
    }

    /// <summary>Tạo danh mục chế độ ngày, tuần mặc định (chỉ máy cấp cao nhất nên chạy).</summary>
    public static async Task TaoCheDoMacDinhAsync(AppDbContext db, Guid donViSoHuuId, CancellationToken ct = default)
    {
        if (await db.CheDoMaus.AnyAsync(c => c.DonViSoHuuId == donViSoHuuId, ct)) return;
        db.CheDoMaus.AddRange(DanhMucCheDoMacDinh.Tao(donViSoHuuId));
        await db.SaveChangesAsync(ct);
    }

    /// <summary>
    /// Tạo tài khoản quản trị đầu tiên nếu máy chưa có tài khoản nào.
    /// Bắt buộc đổi mật khẩu ở lần đăng nhập đầu.
    /// </summary>
    public static async Task<bool> TaoQuanTriDauTienAsync(AppDbContext db, Guid donViId, string matKhauTam, CancellationToken ct = default)
    {
        if (await db.NguoiDungs.AnyAsync(ct)) return false;
        db.NguoiDungs.Add(new NguoiDung
        {
            TenDangNhap = "quantri",
            HoTen = "Quản trị hệ thống",
            MatKhauHash = MatKhau.Bam(matKhauTam),
            VaiTro = VaiTro.QuanTri,
            DonViId = donViId,
            PhaiDoiMatKhau = true,
        });
        await db.SaveChangesAsync(ct);
        return true;
    }

    public static async Task<CayDonVi> TaiCayDonViAsync(AppDbContext db, CancellationToken ct = default) =>
        new(await db.DonVis.AsNoTracking().ToListAsync(ct));
}
