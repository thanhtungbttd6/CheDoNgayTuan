using System.Security.Cryptography;
using System.Text;
using System.Text.Json;

namespace CheDoNgayTuan.Sync.BaoMat;

/// <summary>
/// Mã hoá + xác thực gói tin bằng AES-256-GCM với khoá dẫn xuất (HKDF-SHA256) từ khoá bí mật dùng chung.
/// Gói tin bị sửa hoặc dùng sai khoá sẽ giải mã thất bại → bị từ chối.
/// Định dạng: [1 byte phiên bản][12 byte nonce][16 byte tag][ciphertext].
/// </summary>
public sealed class MaHoaGoiTin
{
    private const byte PhienBan = 1;
    private static readonly byte[] Aad = "CDNT/1"u8.ToArray();
    private readonly byte[] _khoa;

    public static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web);

    public MaHoaGoiTin(string khoaBiMatBase64)
    {
        byte[] khoaGoc;
        try { khoaGoc = Convert.FromBase64String(khoaBiMatBase64); }
        catch (FormatException) { throw new ArgumentException("Khoá bí mật không phải Base64 hợp lệ"); }
        if (khoaGoc.Length < 32) throw new ArgumentException("Khoá bí mật phải dài tối thiểu 32 byte");
        _khoa = HKDF.DeriveKey(HashAlgorithmName.SHA256, khoaGoc, 32, info: Encoding.UTF8.GetBytes("CheDoNgayTuan/dong-bo/v1"));
    }

    /// <summary>Sinh khoá bí mật mới (Base64) cho một Tiểu đoàn.</summary>
    public static string SinhKhoaMoi() => Convert.ToBase64String(RandomNumberGenerator.GetBytes(32));

    public byte[] MaHoa<T>(T doiTuong)
    {
        var duLieu = JsonSerializer.SerializeToUtf8Bytes(doiTuong, Json);
        var ketQua = new byte[1 + 12 + 16 + duLieu.Length];
        ketQua[0] = PhienBan;
        var nonce = ketQua.AsSpan(1, 12);
        RandomNumberGenerator.Fill(nonce);
        using var aes = new AesGcm(_khoa, 16);
        aes.Encrypt(nonce, duLieu, ketQua.AsSpan(29), ketQua.AsSpan(13, 16), Aad);
        return ketQua;
    }

    public T GiaiMa<T>(ReadOnlySpan<byte> goi)
    {
        if (goi.Length < 29 || goi[0] != PhienBan) throw new LoiDongBo("Gói tin sai định dạng");
        var duLieu = new byte[goi.Length - 29];
        try
        {
            using var aes = new AesGcm(_khoa, 16);
            aes.Decrypt(goi.Slice(1, 12), goi[29..], goi.Slice(13, 16), duLieu, Aad);
        }
        catch (CryptographicException)
        {
            throw new LoiDongBo("Không giải mã được gói tin (sai khoá hoặc dữ liệu bị sửa đổi)");
        }
        return JsonSerializer.Deserialize<T>(duLieu, Json) ?? throw new LoiDongBo("Gói tin rỗng");
    }
}

public sealed class LoiDongBo(string thongDiep) : Exception(thongDiep);
