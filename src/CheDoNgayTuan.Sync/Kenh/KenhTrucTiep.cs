using CheDoNgayTuan.Sync.BaoMat;
using CheDoNgayTuan.Sync.GiaoThuc;

namespace CheDoNgayTuan.Sync.Kenh;

/// <summary>
/// Kênh gọi thẳng máy chủ trong cùng tiến trình – dùng cho kiểm thử và giả lập khi không có mạng LAN.
/// Vẫn mã hoá / giải mã đủ hai chiều để kiểm tra đúng như khi truyền qua mạng.
/// </summary>
public sealed class KenhTrucTiep(MayChuDongBo mayChu, MaHoaGoiTin maHoaKhach, MaHoaGoiTin maHoaChu) : IKenhDongBo
{
    public async Task<PhanHoiDongBo> TraoDoiAsync(YeuCauDongBo yeuCau, CancellationToken ct = default)
    {
        var goiDi = maHoaKhach.MaHoa(yeuCau);
        var ycNhan = maHoaChu.GiaiMa<YeuCauDongBo>(goiDi);
        var ph = await mayChu.XuLyAsync(ycNhan, ct);
        return maHoaKhach.GiaiMa<PhanHoiDongBo>(maHoaChu.MaHoa(ph));
    }
}
