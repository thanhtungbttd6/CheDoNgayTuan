using System.Security.Cryptography;

namespace CheDoNgayTuan.Core.Security;

/// <summary>Băm mật khẩu bằng PBKDF2-SHA256 (thư viện chuẩn .NET, không cần gói ngoài).</summary>
public static class MatKhau
{
    private const int SoVong = 210_000;
    private const int DoDaiSalt = 16;
    private const int DoDaiHash = 32;

    public static string Bam(string matKhau)
    {
        var salt = RandomNumberGenerator.GetBytes(DoDaiSalt);
        var hash = Rfc2898DeriveBytes.Pbkdf2(matKhau, salt, SoVong, HashAlgorithmName.SHA256, DoDaiHash);
        return $"pbkdf2-sha256${SoVong}${Convert.ToBase64String(salt)}${Convert.ToBase64String(hash)}";
    }

    public static bool KiemTra(string matKhau, string chuoiDaBam)
    {
        var phan = chuoiDaBam.Split('$');
        if (phan.Length != 4 || phan[0] != "pbkdf2-sha256" || !int.TryParse(phan[1], out var soVong)) return false;
        var salt = Convert.FromBase64String(phan[2]);
        var mong = Convert.FromBase64String(phan[3]);
        var thuc = Rfc2898DeriveBytes.Pbkdf2(matKhau, salt, soVong, HashAlgorithmName.SHA256, mong.Length);
        return CryptographicOperations.FixedTimeEquals(thuc, mong);
    }
}
