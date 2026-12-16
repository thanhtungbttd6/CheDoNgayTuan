using System.Globalization;
using CheDoNgayTuan.Data;
using CheDoNgayTuan.Data.DichVu;
using CheDoNgayTuan.Sync.BaoMat;
using CheDoNgayTuan.Sync.GiaoThuc;
using CheDoNgayTuan.Sync.Kenh;

namespace CheDoNgayTuan.Sync;

public sealed record KetQuaPhienDongBo(int SoLuot, int DaGuiLen, int DaNhanXuong, IReadOnlyList<string> TuChoi, DateTime KetThucLucUtc);

/// <summary>
/// Chạy trên máy cấp dưới: chủ động gửi thay đổi lên cấp trên và nhận thay đổi gửi xuống,
/// lặp lại cho tới khi cả hai chiều hết dữ liệu.
/// </summary>
public sealed class MayKhachDongBo(Func<AppDbContext> taoDb, CauHinhNut cauHinh, IKenhDongBo kenh)
{
    private const int SoLuotToiDa = 1000;

    public async Task<KetQuaPhienDongBo> DongBoAsync(CancellationToken ct = default)
    {
        int soLuot = 0, guiLen = 0, nhanXuong = 0;
        var tuChoi = new List<string>();

        while (soLuot++ < SoLuotToiDa)
        {
            await using var db = taoDb();
            var cay = await DichVuKhoiTao.TaiCayDonViAsync(db, ct);
            var donViMinh = cay.Tim(cauHinh.DonViId) ?? throw new LoiDongBo("Máy chưa được gán đơn vị hợp lệ");
            var donViCapTren = donViMinh.DonViChaId ?? throw new LoiDongBo("Đơn vị cấp cao nhất không có cấp trên để đồng bộ");

            var conTroGui = await DocSoAsync(db, BoMayDongBo.KhoaConTroGuiLen, ct);
            var conTroNhan = await DocSoAsync(db, BoMayDongBo.KhoaConTroNhanXuong, ct);
            var lo = await BoMayDongBo.LayLoGuiLenAsync(db, cay, cauHinh.DonViId, conTroGui, cauHinh.KichThuocLo, ct);

            var yc = new YeuCauDongBo
            {
                MaMay = cauHinh.MaMay,
                DonViId = cauHinh.DonViId,
                GuiLen = lo.ThayDois,
                ConTroNhanXuong = conTroNhan,
            };
            var ph = await kenh.TraoDoiAsync(yc, ct);
            if (ph.MaYeuCau != yc.MaYeuCau) throw new LoiDongBo("Phản hồi không khớp yêu cầu");
            if (ph.DonViId != donViCapTren) throw new LoiDongBo("Máy chủ trả lời không phải đơn vị cấp trên của máy này");
            tuChoi.AddRange(ph.TuChoi);

            // Chiều xuống: chỉ nhận dữ liệu do cấp trên (và cấp trên nữa) sở hữu.
            var capTren = cay.DonViVaCapTren(donViCapTren).Select(d => d.Id).ToHashSet();
            var apDung = await BoMayDongBo.ApDungAsync(db, ph.GuiXuong, capTren.Contains, ct);
            tuChoi.AddRange(apDung.TuChoi);

            guiLen += lo.ThayDois.Count;
            nhanXuong += apDung.DaApDung;

            await db.GhiTrangThaiAsync(BoMayDongBo.KhoaConTroGuiLen, lo.ConTroMoi.ToString(CultureInfo.InvariantCulture), ct);
            await db.GhiTrangThaiAsync(BoMayDongBo.KhoaConTroNhanXuong, ph.ConTroNhanXuongMoi.ToString(CultureInfo.InvariantCulture), ct);
            await db.GhiTrangThaiAsync(BoMayDongBo.KhoaLanCuoiThanhCong, DateTime.UtcNow.ToString("O"), ct);
            await db.SaveChangesAsync(ct);

            if (!lo.ConDuLieu && !ph.ConDuLieu) break;
        }

        return new KetQuaPhienDongBo(soLuot, guiLen, nhanXuong, tuChoi, DateTime.UtcNow);
    }

    private static async Task<long> DocSoAsync(AppDbContext db, string khoa, CancellationToken ct) =>
        long.TryParse(await db.DocTrangThaiAsync(khoa, ct), NumberStyles.Integer, CultureInfo.InvariantCulture, out var v) ? v : 0;
}
