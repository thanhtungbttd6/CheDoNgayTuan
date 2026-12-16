using CheDoNgayTuan.Sync.GiaoThuc;

namespace CheDoNgayTuan.Sync.Kenh;

/// <summary>
/// Kênh truyền giữa máy cấp dưới và máy cấp trên. Thêm kênh mới (thư mục chia sẻ, USB...) bằng cách
/// cài đặt interface này – lõi đồng bộ không cần sửa.
/// </summary>
public interface IKenhDongBo
{
    Task<PhanHoiDongBo> TraoDoiAsync(YeuCauDongBo yeuCau, CancellationToken ct = default);
}
