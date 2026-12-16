namespace CheDoNgayTuan.Core.DomainModel;

/// <summary>
/// Danh sách các loại bản ghi được đồng bộ. Thêm thực thể mới cần đồng bộ: kế thừa
/// <see cref="ThucTheDongBo"/>, đăng ký ở đây và thêm DbSet trong AppDbContext.
/// Tên loại là khoá ổn định trong giao thức – KHÔNG đổi tên sau khi đã triển khai.
/// </summary>
public static class DanhSachThucTheDongBo
{
    private static readonly Dictionary<string, Type> TheoTen = new()
    {
        ["DonVi"] = typeof(DonVi),
        ["QuanNhan"] = typeof(QuanNhan),
        ["VangMat"] = typeof(VangMat),
        ["BienDongQuanSo"] = typeof(BienDongQuanSo),
        ["XacNhanQuanSo"] = typeof(XacNhanQuanSo),
        ["CheDoMau"] = typeof(CheDoMau),
        ["KetQuaCheDo"] = typeof(KetQuaCheDo),
        ["NhiemVu"] = typeof(NhiemVu),
        ["TienDoNhiemVu"] = typeof(TienDoNhiemVu),
    };

    private static readonly Dictionary<Type, string> TheoKieu = TheoTen.ToDictionary(kv => kv.Value, kv => kv.Key);

    public static IReadOnlyDictionary<string, Type> TatCa => TheoTen;

    public static Type? TimKieu(string ten) => TheoTen.GetValueOrDefault(ten);

    public static string TenLoai(Type kieu) =>
        TheoKieu.TryGetValue(kieu, out var ten) ? ten : throw new InvalidOperationException($"{kieu.Name} chưa đăng ký đồng bộ");

    public static bool DaDangKy(Type kieu) => TheoKieu.ContainsKey(kieu);
}
