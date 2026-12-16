using CheDoNgayTuan.Core.DomainModel;

namespace CheDoNgayTuan.Core.Services;

/// <summary>Cây đơn vị trong bộ nhớ, dùng để tra cấp trên / cấp dưới nhanh.</summary>
public sealed class CayDonVi
{
    private readonly Dictionary<Guid, DonVi> _theoId;
    private readonly ILookup<Guid?, DonVi> _theoCha;

    public CayDonVi(IEnumerable<DonVi> donVis)
    {
        var danhSach = donVis.Where(d => !d.DaXoa).ToList();
        _theoId = danhSach.ToDictionary(d => d.Id);
        _theoCha = danhSach.ToLookup(d => d.DonViChaId);
    }

    public IReadOnlyCollection<DonVi> TatCa => _theoId.Values;

    public DonVi? Tim(Guid id) => _theoId.GetValueOrDefault(id);

    public DonVi? Goc => _theoCha[null].FirstOrDefault();

    public IEnumerable<DonVi> CapDuoiTrucTiep(Guid id) => _theoCha[id].OrderBy(d => d.ThuTu).ThenBy(d => d.TenDonVi);

    /// <summary>Đơn vị và toàn bộ cấp dưới (mọi tầng).</summary>
    public IEnumerable<DonVi> DonViVaCapDuoi(Guid id)
    {
        if (!_theoId.TryGetValue(id, out var goc)) yield break;
        var hangDoi = new Queue<DonVi>();
        hangDoi.Enqueue(goc);
        while (hangDoi.Count > 0)
        {
            var dv = hangDoi.Dequeue();
            yield return dv;
            foreach (var con in _theoCha[dv.Id]) hangDoi.Enqueue(con);
        }
    }

    public HashSet<Guid> IdDonViVaCapDuoi(Guid id) => DonViVaCapDuoi(id).Select(d => d.Id).ToHashSet();

    /// <summary>Đơn vị và toàn bộ cấp trên, từ dưới lên.</summary>
    public IEnumerable<DonVi> DonViVaCapTren(Guid id)
    {
        var hienTai = Tim(id);
        var daQua = new HashSet<Guid>();
        while (hienTai is not null && daQua.Add(hienTai.Id))
        {
            yield return hienTai;
            hienTai = hienTai.DonViChaId is { } cha ? Tim(cha) : null;
        }
    }

    public bool LaCapDuoiHoacChinhNo(Guid donViId, Guid capTrenId) =>
        DonViVaCapTren(donViId).Any(d => d.Id == capTrenId);

    public bool LaCapDuoiTrucTiep(Guid donViId, Guid capTrenId) =>
        Tim(donViId)?.DonViChaId == capTrenId;
}
