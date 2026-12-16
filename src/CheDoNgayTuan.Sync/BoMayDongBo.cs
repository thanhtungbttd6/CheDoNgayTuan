using System.Text.Json;
using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Core.Services;
using CheDoNgayTuan.Data;
using CheDoNgayTuan.Sync.GiaoThuc;
using Microsoft.EntityFrameworkCore;

namespace CheDoNgayTuan.Sync;

/// <summary>
/// Lõi đồng bộ, không phụ thuộc kênh truyền (LAN HTTP, thư mục chia sẻ, USB...).
///
/// Quy tắc:
/// - Chiều LÊN (cấp dưới → cấp trên): gửi mọi thay đổi có đơn vị sở hữu thuộc đơn vị mình hoặc cấp dưới
///   (kể cả thay đổi nhận chuyển tiếp từ cấp dưới nữa). Cấp trên chỉ nhận khi chủ sở hữu nằm trong nhánh của bên gửi.
/// - Chiều XUỐNG (cấp trên → cấp dưới): gửi thay đổi do cấp trên (hoặc cấp trên nữa) sở hữu, có phạm vi nhận
///   rỗng hoặc nằm trong nhánh của cấp dưới.
/// - Áp dụng: chỉ ghi khi phiên bản nhận được lớn hơn phiên bản đang có (mỗi bản ghi chỉ có một nơi ghi nên
///   không có xung đột thực sự; nhận trùng / nhận lại là vô hại).
/// </summary>
public static class BoMayDongBo
{
    public const string KhoaConTroGuiLen = "dong-bo:con-tro-gui-len";
    public const string KhoaConTroNhanXuong = "dong-bo:con-tro-nhan-xuong";
    public const string KhoaLanCuoiThanhCong = "dong-bo:lan-cuoi-thanh-cong";

    public sealed record LoThayDoi(IReadOnlyList<ThayDoi> ThayDois, long ConTroMoi, bool ConDuLieu);

    /// <summary>Lấy lô thay đổi gửi lên cấp trên, bắt đầu sau <paramref name="tuSoThuTu"/>.</summary>
    public static Task<LoThayDoi> LayLoGuiLenAsync(AppDbContext db, CayDonVi cay, Guid donViMinh, long tuSoThuTu, int kichThuoc, CancellationToken ct = default)
    {
        var nhanhMinh = cay.IdDonViVaCapDuoi(donViMinh);
        return QuetNhatKyAsync(db, tuSoThuTu, kichThuoc, b => nhanhMinh.Contains(b.DonViSoHuuId), ct);
    }

    /// <summary>Lấy lô thay đổi gửi xuống cho đơn vị cấp dưới trực tiếp <paramref name="donViCapDuoi"/>.</summary>
    public static Task<LoThayDoi> LayLoGuiXuongAsync(AppDbContext db, CayDonVi cay, Guid donViMinh, Guid donViCapDuoi, long tuSoThuTu, int kichThuoc, CancellationToken ct = default)
    {
        var capTren = cay.DonViVaCapTren(donViMinh).Select(d => d.Id).ToHashSet();
        var nhanhCapDuoi = cay.IdDonViVaCapDuoi(donViCapDuoi);
        return QuetNhatKyAsync(db, tuSoThuTu, kichThuoc,
            b => capTren.Contains(b.DonViSoHuuId) && (b.PhamViNhanId is null || nhanhCapDuoi.Contains(b.PhamViNhanId.Value)), ct);
    }

    private static async Task<LoThayDoi> QuetNhatKyAsync(AppDbContext db, long tuSoThuTu, int kichThuoc, Func<BanGhiThayDoi, bool> loc, CancellationToken ct)
    {
        // Quét theo trang; con trỏ tiến qua cả các dòng bị lọc bỏ để không quét lại.
        var trang = await db.NhatKyThayDoi.AsNoTracking()
            .Where(b => b.SoThuTu > tuSoThuTu)
            .OrderBy(b => b.SoThuTu)
            .Take(kichThuoc)
            .ToListAsync(ct);

        var ketQua = trang.Where(loc).Select(ChuyenDoi).ToList();
        var conTro = trang.Count > 0 ? trang[^1].SoThuTu : tuSoThuTu;
        return new LoThayDoi(ketQua, conTro, trang.Count == kichThuoc);
    }

    private static ThayDoi ChuyenDoi(BanGhiThayDoi b) => new(
        b.LoaiThucThe, b.ThucTheId, b.DonViSoHuuId, b.PhamViNhanId, b.PhienBan, b.DaXoa,
        b.DuLieuJson, b.MayNguon, b.CapNhatBoi, b.CapNhatLucUtc);

    public sealed record KetQuaApDung(int DaApDung, int BoQua, IReadOnlyList<string> TuChoi);

    /// <summary>
    /// Áp dụng các thay đổi nhận được. <paramref name="duocPhepSoHuu"/> trả về true nếu bên gửi
    /// có quyền gửi thay đổi của đơn vị sở hữu đó (chặn máy cấp dưới giả mạo dữ liệu đơn vị khác).
    /// </summary>
    public static async Task<KetQuaApDung> ApDungAsync(AppDbContext db, IEnumerable<ThayDoi> thayDois, Func<Guid, bool> duocPhepSoHuu, CancellationToken ct = default)
    {
        int apDung = 0, boQua = 0;
        var tuChoi = new List<string>();

        await using var giaoDich = await db.Database.BeginTransactionAsync(ct);
        db.DangApDungTuXa = true;
        try
        {
            foreach (var td in thayDois)
            {
                var kieu = DanhSachThucTheDongBo.TimKieu(td.LoaiThucThe);
                if (kieu is null) { tuChoi.Add($"{td.LoaiThucThe}/{td.ThucTheId}: loại dữ liệu không hỗ trợ"); continue; }
                if (!duocPhepSoHuu(td.DonViSoHuuId)) { tuChoi.Add($"{td.LoaiThucThe}/{td.ThucTheId}: bên gửi không có quyền với đơn vị sở hữu {td.DonViSoHuuId}"); continue; }

                ThucTheDongBo? moi;
                try { moi = (ThucTheDongBo?)JsonSerializer.Deserialize(td.DuLieuJson, kieu, AppDbContext.JsonOptions); }
                catch (JsonException) { moi = null; }
                if (moi is null || moi.Id != td.ThucTheId || moi.DonViSoHuuId != td.DonViSoHuuId || moi.PhienBan != td.PhienBan)
                {
                    tuChoi.Add($"{td.LoaiThucThe}/{td.ThucTheId}: dữ liệu không khớp phần đầu");
                    continue;
                }

                var hienCo = (ThucTheDongBo?)await db.FindAsync(kieu, [td.ThucTheId], ct);
                if (hienCo is not null)
                {
                    if (hienCo.PhienBan >= td.PhienBan) { boQua++; continue; }
                    if (hienCo.DonViSoHuuId != td.DonViSoHuuId && !duocPhepSoHuu(hienCo.DonViSoHuuId))
                    {
                        tuChoi.Add($"{td.LoaiThucThe}/{td.ThucTheId}: không được đổi chủ sở hữu bản ghi");
                        continue;
                    }
                    db.Entry(hienCo).CurrentValues.SetValues(moi);
                }
                else
                {
                    db.Add(moi);
                }

                db.MayNguonTuXa = td.MayNguon;
                await db.SaveChangesAsync(ct);
                apDung++;
            }
            await giaoDich.CommitAsync(ct);
        }
        finally
        {
            db.DangApDungTuXa = false;
            db.MayNguonTuXa = null;
            db.ChangeTracker.Clear();
        }
        return new KetQuaApDung(apDung, boQua, tuChoi);
    }
}
