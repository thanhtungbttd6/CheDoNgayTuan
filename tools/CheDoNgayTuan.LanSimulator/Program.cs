// =====================================================================================
// GIẢ LẬP MẠNG LAN 3 CẤP TRÊN MỘT MÁY
// Mỗi "máy" là một file SQLite riêng + máy chủ HTTP riêng trên 127.0.0.1 (cổng khác nhau).
// Đồng bộ đi qua đúng mã nguồn dùng thật (KenhHttpLan / MayChuHttpLan, mã hoá AES-GCM),
// chỉ khác là địa chỉ loopback thay cho IP mạng LAN.
//
//   dotnet run --project tools/CheDoNgayTuan.LanSimulator -- [--thu-muc sim-data] [--giu-may-chu]
// =====================================================================================
using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Data;
using CheDoNgayTuan.Data.DichVu;
using CheDoNgayTuan.Sync;
using CheDoNgayTuan.Sync.BaoMat;
using CheDoNgayTuan.Sync.Kenh;
using Microsoft.EntityFrameworkCore;

Console.OutputEncoding = System.Text.Encoding.UTF8;
var thuMuc = Path.GetFullPath(LayThamSo("--thu-muc") ?? "sim-data");
var giuMayChu = args.Contains("--giu-may-chu");

if (Directory.Exists(thuMuc)) Directory.Delete(thuMuc, true);
Directory.CreateDirectory(thuMuc);

var cauTruc = DichVuKhoiTao.DocCauTruc(Path.Combine(AppContext.BaseDirectory, "cau-truc-don-vi.json"));
var khoa = MaHoaGoiTin.SinhKhoaMoi();
var maHoa = new MaHoaGoiTin(khoa);
var ngauNhien = new Random(2026);

// Chọn: Tiểu đoàn, 2 Đại đội đầu, mỗi Đại đội 2 Trung đội đầu.
var nutTd = await TaoNutAsync(cauTruc, null, 5301);
var dsDd = new List<Nut>();
var dsB = new List<Nut>();
var cong = 5302;
foreach (var dd in cauTruc.CapDuoi.Take(2))
{
    var nutDd = await TaoNutAsync(dd, nutTd, cong++);
    dsDd.Add(nutDd);
    foreach (var b in dd.CapDuoi.Take(2)) dsB.Add(await TaoNutAsync(b, nutDd, 0));
}
var tatCa = new[] { nutTd }.Concat(dsDd).Concat(dsB).ToList();

var dsMayChu = new List<MayChuHttpLan>();
foreach (var n in tatCa.Where(n => n.CauHinh.BatMayChu))
{
    var mc = new MayChuHttpLan(new MayChuDongBo(n.TaoDb, n.CauHinh), maHoa);
    await mc.BatDauAsync();
    dsMayChu.Add(mc);
    Console.WriteLine($"[{n.Ma}] máy chủ đồng bộ: http://127.0.0.1:{n.CauHinh.CongLangNghe}");
}

// ---- Dữ liệu mẫu ----
await using (var db = nutTd.TaoDb())
{
    await DichVuKhoiTao.TaoCheDoMacDinhAsync(db, nutTd.CauHinh.DonViId);
    db.NhiemVus.Add(new NhiemVu
    {
        TieuDe = "Chuẩn bị kiểm tra điều lệnh", NoiDung = "Hoàn thành sắp xếp nội vụ, vệ sinh doanh trại",
        DonViGiaoId = nutTd.CauHinh.DonViId, DonViSoHuuId = nutTd.CauHinh.DonViId,
        DonViNhanId = dsB[0].CauHinh.DonViId, HanHoanThanh = DateTime.Today.AddDays(2).AddHours(17), NguoiGiao = "Tiểu đoàn trưởng",
    });
    await db.SaveChangesAsync();
}
var homNay = DateOnly.FromDateTime(DateTime.Today);
foreach (var b in dsB)
{
    await using var db = b.TaoDb();
    var soLuong = ngauNhien.Next(25, 33);
    var dsQn = Enumerable.Range(1, soLuong).Select(i => new QuanNhan
    {
        HoTen = $"Chiến sĩ {b.Ma}-{i:00}", CapBac = CapBac.BinhNhat, ChucVu = i == 1 ? "Trung đội trưởng" : "Chiến sĩ",
        DoiTuong = i == 1 ? DoiTuongQuanNhan.SiQuan : DoiTuongQuanNhan.HaSiQuanBinhSi,
        DonViId = b.CauHinh.DonViId, DonViSoHuuId = b.CauHinh.DonViId,
    }).ToList();
    db.QuanNhans.AddRange(dsQn);
    foreach (var qn in dsQn.Where(_ => ngauNhien.NextDouble() < 0.1))
        db.VangMats.Add(new VangMat { QuanNhanId = qn.Id, DonViSoHuuId = qn.DonViSoHuuId, LyDo = (LyDoVangMat)ngauNhien.Next(1, 6), TuNgay = homNay });
    await db.SaveChangesAsync();
}

// ---- Đồng bộ: từ dưới lên rồi từ trên xuống ----
Console.WriteLine();
for (var vong = 1; vong <= 2; vong++)
{
    Console.WriteLine($"== Vòng đồng bộ {vong} ==");
    foreach (var n in dsB.Concat(dsDd))
    {
        var kq = await n.MayKhach!.DongBoAsync();
        Console.WriteLine($"  {n.Ma,-8} gửi lên {kq.DaGuiLen,4} | nhận xuống {kq.DaNhanXuong,4} | từ chối {kq.TuChoi.Count}");
    }
    foreach (var n in dsDd.Concat(dsB))
    {
        var kq = await n.MayKhach!.DongBoAsync();
        if (kq.DaGuiLen + kq.DaNhanXuong > 0)
            Console.WriteLine($"  {n.Ma,-8} gửi lên {kq.DaGuiLen,4} | nhận xuống {kq.DaNhanXuong,4}");
    }
}

// Trung đội được giao nhiệm vụ báo cáo tiến độ → lên Tiểu đoàn.
await using (var db = dsB[0].TaoDb())
{
    var nv = await db.NhiemVus.SingleAsync();
    db.TienDoNhiemVus.Add(new TienDoNhiemVu
    {
        NhiemVuId = nv.Id, DonViId = dsB[0].CauHinh.DonViId, DonViSoHuuId = dsB[0].CauHinh.DonViId,
        TrangThai = TrangThaiNhiemVu.DangThucHien, PhanTramHoanThanh = 60, BaoCao = "Đã xong nội vụ, đang vệ sinh doanh trại",
    });
    await db.SaveChangesAsync();
    Console.WriteLine($"\n[{dsB[0].Ma}] nhận nhiệm vụ \"{nv.TieuDe}\" và báo cáo tiến độ 60%");
}
await dsB[0].MayKhach!.DongBoAsync();
await dsDd[0].MayKhach!.DongBoAsync();

// ---- Kết quả tại Tiểu đoàn ----
await using (var db = nutTd.TaoDb())
{
    Console.WriteLine($"\n== Bảng quân số tại máy Tiểu đoàn ({homNay:dd/MM/yyyy}) ==");
    foreach (var dv in new[] { nutTd }.Concat(dsDd).Concat(dsB))
    {
        var s = (await DichVuThongKe.QuanSoTheoNgayAsync(db, dv.CauHinh.DonViId, homNay))[0];
        Console.WriteLine($"  {s.TenDonVi,-14} tổng {s.TongQuanSo,4} | có mặt {s.CoMat,4} | vắng {s.VangMat,3}");
    }
    var td = await db.TienDoNhiemVus.SingleOrDefaultAsync();
    Console.WriteLine($"\nTiến độ nhiệm vụ Tiểu đoàn nhận được: {(td is null ? "(chưa có)" : $"{td.PhanTramHoanThanh}% – {td.BaoCao}")}");
}

Console.WriteLine($"\nDữ liệu từng máy nằm trong: {thuMuc}");
if (giuMayChu)
{
    Console.WriteLine($"Khoá đồng bộ (dán vào appsettings.Local.json để nối ứng dụng thật vào giả lập): {khoa}");
    Console.WriteLine("Máy chủ vẫn chạy. Nhấn Enter để dừng.");
    Console.ReadLine();
}
foreach (var mc in dsMayChu) await mc.DisposeAsync();
Microsoft.Data.Sqlite.SqliteConnection.ClearAllPools();
return 0;

async Task<Nut> TaoNutAsync(NutCauTruc dv, Nut? capTren, int congMayChu)
{
    var duongDan = Path.Combine(thuMuc, dv.Ma + ".db");
    await using (var db = await TaoCsdl.MoVaCapNhatAsync(duongDan, "SIM-" + dv.Ma))
        await DichVuKhoiTao.NapCauTrucAsync(db, cauTruc);
    var cauHinh = new CauHinhNut
    {
        MaMay = "SIM-" + dv.Ma, DonViId = dv.Id, KhoaBiMat = khoa,
        BatMayChu = congMayChu > 0, DiaChiLangNghe = "127.0.0.1", CongLangNghe = congMayChu,
        DiaChiCapTren = capTren is null ? null : $"http://127.0.0.1:{capTren.CauHinh.CongLangNghe}",
    };
    var nut = new Nut(dv.Ma, duongDan, cauHinh);
    if (cauHinh.DiaChiCapTren is not null)
        nut.MayKhach = new MayKhachDongBo(nut.TaoDb, cauHinh, new KenhHttpLan(cauHinh.DiaChiCapTren, maHoa));
    return nut;
}

string? LayThamSo(string ten)
{
    var i = Array.IndexOf(args, ten);
    return i >= 0 && i + 1 < args.Length ? args[i + 1] : null;
}

sealed class Nut(string ma, string duongDan, CauHinhNut cauHinh)
{
    public string Ma => ma;
    public CauHinhNut CauHinh => cauHinh;
    public MayKhachDongBo? MayKhach { get; set; }
    public AppDbContext TaoDb() => new(TaoCsdl.TuyChon(duongDan)) { MaMay = cauHinh.MaMay, NguoiDungHienTai = "gia-lap" };
}
