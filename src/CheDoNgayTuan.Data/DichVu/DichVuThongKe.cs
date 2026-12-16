using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Core.Services;
using Microsoft.EntityFrameworkCore;

namespace CheDoNgayTuan.Data.DichVu;

public sealed record KetQuaCheDoDonVi(Guid DonViId, string TenDonVi, int TongNoiDung, int HoanThanh)
{
    public double TyLe => TongNoiDung == 0 ? 0 : (double)HoanThanh / TongNoiDung;
    public double PhanTram => TyLe * 100;
}

/// <summary>Nạp dữ liệu từ CSDL cục bộ rồi gọi các bộ tính của Core.</summary>
public static class DichVuThongKe
{
    public static async Task<IReadOnlyList<SoLieuQuanSo>> QuanSoTheoNgayAsync(AppDbContext db, Guid donViId, DateOnly ngay, CancellationToken ct = default)
    {
        var cay = await DichVuKhoiTao.TaiCayDonViAsync(db, ct);
        var phamVi = cay.IdDonViVaCapDuoi(donViId).ToList();
        var quanNhans = await db.QuanNhans.AsNoTracking().Where(q => phamVi.Contains(q.DonViId) && !q.DaXoa).ToListAsync(ct);
        var idQn = quanNhans.Select(q => q.Id).ToList();
        var vangMats = await db.VangMats.AsNoTracking()
            .Where(v => idQn.Contains(v.QuanNhanId) && !v.DaXoa && v.TuNgay <= ngay && (v.DenNgay == null || v.DenNgay >= ngay))
            .ToListAsync(ct);
        return new ThongKeQuanSo(cay).TongHopTheoCapDuoi(donViId, ngay, quanNhans, vangMats);
    }

    /// <summary>Tỷ lệ hoàn thành chế độ của từng đơn vị trong khoảng ngày (phục vụ biểu đồ / báo cáo tuần, tháng).</summary>
    public static async Task<IReadOnlyList<KetQuaCheDoDonVi>> KetQuaCheDoAsync(
        AppDbContext db, Guid donViId, DateOnly tuNgay, DateOnly denNgay, CancellationToken ct = default)
    {
        var cay = await DichVuKhoiTao.TaiCayDonViAsync(db, ct);
        var phamVi = cay.IdDonViVaCapDuoi(donViId).ToList();
        var ketQuas = await db.KetQuaCheDos.AsNoTracking()
            .Where(k => phamVi.Contains(k.DonViId) && !k.DaXoa && k.Ngay >= tuNgay && k.Ngay <= denNgay)
            .ToListAsync(ct);
        return ketQuas.GroupBy(k => k.DonViId)
            .Select(g => new KetQuaCheDoDonVi(g.Key, cay.Tim(g.Key)?.TenDonVi ?? "?", g.Count(),
                g.Count(k => k.TrangThai == TrangThaiThucHien.HoanThanh)))
            .OrderBy(x => x.TenDonVi)
            .ToList();
    }

    public static async Task<IReadOnlyList<MucNhacViec>> NhacViecAsync(AppDbContext db, Guid donViId, DateTime bayGio, CauHinhNhacViec cauHinh, CancellationToken ct = default)
    {
        var homNay = DateOnly.FromDateTime(bayGio);
        var dl = new DuLieuNhacViec(
            await db.CheDoMaus.AsNoTracking().Where(c => !c.DaXoa && c.DangApDung).ToListAsync(ct),
            await db.KetQuaCheDos.AsNoTracking().Where(k => k.DonViId == donViId && k.Ngay == homNay).ToListAsync(ct),
            await db.XacNhanQuanSos.AsNoTracking().Where(x => x.DonViId == donViId && x.Ngay == homNay).ToListAsync(ct),
            await db.NhiemVus.AsNoTracking().Where(n => n.DonViNhanId == donViId && !n.DaXoa).ToListAsync(ct),
            await db.TienDoNhiemVus.AsNoTracking().Where(t => t.DonViId == donViId).ToListAsync(ct),
            await db.BienDongQuanSos.AsNoTracking().Where(b => b.DonViSoHuuId == donViId && !b.DaXacMinh).ToListAsync(ct));
        return new NhacViec(cauHinh).Tinh(donViId, bayGio, dl);
    }
}
