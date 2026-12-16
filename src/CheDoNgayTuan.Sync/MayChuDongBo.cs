using CheDoNgayTuan.Data;
using CheDoNgayTuan.Data.DichVu;
using CheDoNgayTuan.Sync.BaoMat;
using CheDoNgayTuan.Sync.GiaoThuc;

namespace CheDoNgayTuan.Sync;

/// <summary>
/// Xử lý yêu cầu đồng bộ từ máy cấp dưới (chạy trên máy cấp trên). Không phụ thuộc kênh truyền:
/// máy chủ HTTP LAN, kênh trực tiếp trong test, hay bộ đọc thư mục chia sẻ đều gọi vào đây.
/// </summary>
public sealed class MayChuDongBo(Func<AppDbContext> taoDb, CauHinhNut cauHinh)
{
    // SQLite chỉ cho một luồng ghi; xử lý tuần tự từng yêu cầu.
    private readonly SemaphoreSlim _khoa = new(1, 1);

    public CauHinhNut CauHinh => cauHinh;

    public async Task<PhanHoiDongBo> XuLyAsync(YeuCauDongBo yc, CancellationToken ct = default)
    {
        if (yc.PhienBanGiaoThuc != PhienBanGiaoThuc.HienTai)
            throw new LoiDongBo($"Phiên bản giao thức {yc.PhienBanGiaoThuc} không tương thích (máy chủ: {PhienBanGiaoThuc.HienTai})");
        if (Math.Abs((DateTime.UtcNow - yc.ThoiDiemUtc).TotalHours) > cauHinh.DoLechGioToiDa)
            throw new LoiDongBo("Thời gian máy gửi lệch quá nhiều, kiểm tra lại đồng hồ máy");

        await _khoa.WaitAsync(ct);
        try
        {
            await using var db = taoDb();
            var cay = await DichVuKhoiTao.TaiCayDonViAsync(db, ct);
            if (!cay.LaCapDuoiTrucTiep(yc.DonViId, cauHinh.DonViId))
                throw new LoiDongBo($"Đơn vị {yc.DonViId} không phải cấp dưới trực tiếp của máy chủ này");

            var nhanhBenGui = cay.IdDonViVaCapDuoi(yc.DonViId);
            var apDung = await BoMayDongBo.ApDungAsync(db, yc.GuiLen, nhanhBenGui.Contains, ct);

            var lo = await BoMayDongBo.LayLoGuiXuongAsync(db, cay, cauHinh.DonViId, yc.DonViId, yc.ConTroNhanXuong, cauHinh.KichThuocLo, ct);
            return new PhanHoiDongBo
            {
                MaYeuCau = yc.MaYeuCau,
                MaMayChu = cauHinh.MaMay,
                DonViId = cauHinh.DonViId,
                SoDaApDung = apDung.DaApDung,
                TuChoi = apDung.TuChoi,
                GuiXuong = lo.ThayDois,
                ConTroNhanXuongMoi = lo.ConTroMoi,
                ConDuLieu = lo.ConDuLieu,
            };
        }
        finally
        {
            _khoa.Release();
        }
    }
}
