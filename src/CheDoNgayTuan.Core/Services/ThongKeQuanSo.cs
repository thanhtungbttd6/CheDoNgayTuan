using CheDoNgayTuan.Core.DomainModel;

namespace CheDoNgayTuan.Core.Services;

public sealed record SoLieuQuanSo(
    Guid DonViId,
    string TenDonVi,
    CapDonVi Cap,
    DateOnly Ngay,
    int TongQuanSo,
    int CoMat,
    IReadOnlyDictionary<LyDoVangMat, int> VangTheoLyDo)
{
    public int VangMat => TongQuanSo - CoMat;
    public double TyLeCoMat => TongQuanSo == 0 ? 0 : (double)CoMat / TongQuanSo;
    public double PhanTramCoMat => TyLeCoMat * 100;
}

/// <summary>
/// Tính quân số có mặt / vắng mặt theo ngày cho một đơn vị (gồm cả cấp dưới).
/// Thuần tính toán trên dữ liệu đầu vào để dễ kiểm thử; lớp Data chịu trách nhiệm nạp dữ liệu.
/// </summary>
public sealed class ThongKeQuanSo(CayDonVi cay)
{
    public SoLieuQuanSo Tinh(Guid donViId, DateOnly ngay, IEnumerable<QuanNhan> quanNhans, IEnumerable<VangMat> vangMats)
    {
        var donVi = cay.Tim(donViId) ?? throw new ArgumentException($"Không tìm thấy đơn vị {donViId}");
        var phamVi = cay.IdDonViVaCapDuoi(donViId);

        var dsQuanNhan = quanNhans.Where(q => phamVi.Contains(q.DonViId) && q.ThuocQuanSo(ngay)).ToList();
        var idQuanNhan = dsQuanNhan.Select(q => q.Id).ToHashSet();

        // Mỗi quân nhân chỉ tính vắng một lần / ngày (lấy bản ghi vắng mặt bắt đầu sớm nhất).
        var vangTrongNgay = vangMats
            .Where(v => idQuanNhan.Contains(v.QuanNhanId) && v.BaoPhu(ngay))
            .GroupBy(v => v.QuanNhanId)
            .Select(g => g.OrderBy(v => v.TuNgay).First())
            .ToList();

        var theoLyDo = vangTrongNgay.GroupBy(v => v.LyDo).ToDictionary(g => g.Key, g => g.Count());

        return new SoLieuQuanSo(donVi.Id, donVi.TenDonVi, donVi.Cap, ngay,
            dsQuanNhan.Count, dsQuanNhan.Count - vangTrongNgay.Count, theoLyDo);
    }

    /// <summary>Bảng tổng hợp: đơn vị và từng cấp dưới trực tiếp.</summary>
    public IReadOnlyList<SoLieuQuanSo> TongHopTheoCapDuoi(Guid donViId, DateOnly ngay, IReadOnlyCollection<QuanNhan> quanNhans, IReadOnlyCollection<VangMat> vangMats)
    {
        var ketQua = new List<SoLieuQuanSo> { Tinh(donViId, ngay, quanNhans, vangMats) };
        ketQua.AddRange(cay.CapDuoiTrucTiep(donViId).Select(c => Tinh(c.Id, ngay, quanNhans, vangMats)));
        return ketQua;
    }
}
