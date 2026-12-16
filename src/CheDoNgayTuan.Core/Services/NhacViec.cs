using CheDoNgayTuan.Core.DomainModel;

namespace CheDoNgayTuan.Core.Services;

public enum LoaiNhacViec
{
    CheDoSapDenGio = 1,
    CheDoChuaCapNhatKetQua = 2,
    ChuaChotQuanSo = 3,
    NhiemVuSapDenHan = 4,
    NhiemVuQuaHan = 5,
    BienDongChuaXacMinh = 6,
}

public sealed record MucNhacViec(LoaiNhacViec Loai, Guid DonViId, string NoiDung, DateTime ThoiDiem, bool CanhBao);

public sealed record DuLieuNhacViec(
    IReadOnlyCollection<CheDoMau> CheDoMaus,
    IReadOnlyCollection<KetQuaCheDo> KetQuas,
    IReadOnlyCollection<XacNhanQuanSo> XacNhanQuanSos,
    IReadOnlyCollection<NhiemVu> NhiemVus,
    IReadOnlyCollection<TienDoNhiemVu> TienDos,
    IReadOnlyCollection<BienDongQuanSo> BienDongs);

public sealed class CauHinhNhacViec
{
    /// <summary>Nhắc trước giờ bắt đầu chế độ bao nhiêu phút.</summary>
    public int NhacTruocPhut { get; set; } = 15;
    /// <summary>Sau giờ kết thúc bao nhiêu phút mà chưa có kết quả thì cảnh báo.</summary>
    public int CanhBaoSauPhut { get; set; } = 30;
    /// <summary>Giờ chốt quân số hằng ngày.</summary>
    public TimeOnly GioChotQuanSo { get; set; } = new(7, 30);
    /// <summary>Nhắc nhiệm vụ trước hạn bao nhiêu giờ.</summary>
    public int NhacNhiemVuTruocGio { get; set; } = 24;
}

/// <summary>
/// Tính danh sách nhắc việc / cảnh báo cho một đơn vị tại thời điểm <c>bayGio</c> (giờ địa phương).
/// Không phụ thuộc giao diện: App gọi định kỳ rồi hiển thị thông báo.
/// </summary>
public sealed class NhacViec(CauHinhNhacViec cauHinh)
{
    public IReadOnlyList<MucNhacViec> Tinh(Guid donViId, DateTime bayGio, DuLieuNhacViec dl)
    {
        var ketQua = new List<MucNhacViec>();
        var homNay = DateOnly.FromDateTime(bayGio);

        foreach (var cd in dl.CheDoMaus.Where(c => c.ApDungVaoNgay(homNay)).OrderBy(c => c.GioBatDau))
        {
            var batDau = homNay.ToDateTime(cd.GioBatDau);
            var ketThuc = homNay.ToDateTime(cd.GioKetThuc);
            var daCo = dl.KetQuas.Any(k => k.DonViId == donViId && k.CheDoMauId == cd.Id && k.Ngay == homNay
                                         && k.TrangThai != TrangThaiThucHien.ChuaCapNhat && !k.DaXoa);
            if (bayGio < batDau && bayGio >= batDau.AddMinutes(-cauHinh.NhacTruocPhut))
                ketQua.Add(new(LoaiNhacViec.CheDoSapDenGio, donViId, $"Sắp đến giờ: {cd.TenCheDo} ({cd.GioBatDau:HH\\:mm})", batDau, false));
            else if (!daCo && bayGio > ketThuc.AddMinutes(cauHinh.CanhBaoSauPhut))
                ketQua.Add(new(LoaiNhacViec.CheDoChuaCapNhatKetQua, donViId, $"Chưa cập nhật kết quả: {cd.TenCheDo}", ketThuc, true));
        }

        var gioChot = homNay.ToDateTime(cauHinh.GioChotQuanSo);
        if (bayGio > gioChot && !dl.XacNhanQuanSos.Any(x => x.DonViId == donViId && x.Ngay == homNay && !x.DaXoa))
            ketQua.Add(new(LoaiNhacViec.ChuaChotQuanSo, donViId, "Chưa chốt báo cáo quân số hôm nay", gioChot, true));

        var tienDoMoiNhat = dl.TienDos.Where(t => !t.DaXoa).GroupBy(t => t.NhiemVuId)
            .ToDictionary(g => g.Key, g => g.OrderByDescending(t => t.CapNhatLucUtc).First());
        foreach (var nv in dl.NhiemVus.Where(n => n.DonViNhanId == donViId && !n.DaXoa))
        {
            var trangThai = tienDoMoiNhat.TryGetValue(nv.Id, out var td) ? td.TrangThai : TrangThaiNhiemVu.MoiGiao;
            if (trangThai is TrangThaiNhiemVu.HoanThanh or TrangThaiNhiemVu.Huy or TrangThaiNhiemVu.KhongHoanThanh) continue;
            if (bayGio > nv.HanHoanThanh)
                ketQua.Add(new(LoaiNhacViec.NhiemVuQuaHan, donViId, $"Nhiệm vụ quá hạn: {nv.TieuDe}", nv.HanHoanThanh, true));
            else if (bayGio >= nv.HanHoanThanh.AddHours(-cauHinh.NhacNhiemVuTruocGio))
                ketQua.Add(new(LoaiNhacViec.NhiemVuSapDenHan, donViId, $"Nhiệm vụ sắp đến hạn: {nv.TieuDe}", nv.HanHoanThanh, false));
        }

        foreach (var bd in dl.BienDongs.Where(b => !b.DaXacMinh && !b.DaXoa && b.DonViSoHuuId == donViId))
            ketQua.Add(new(LoaiNhacViec.BienDongChuaXacMinh, donViId, $"Biến động quân số chưa xác minh ({bd.Loai}, {bd.Ngay:dd/MM})", bd.Ngay.ToDateTime(TimeOnly.MinValue), true));

        return ketQua.OrderByDescending(m => m.CanhBao).ThenBy(m => m.ThoiDiem).ToList();
    }
}
