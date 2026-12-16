using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Data.DichVu;
using CheDoNgayTuan.Sync.BaoMat;
using CheDoNgayTuan.Sync.GiaoThuc;
using CheDoNgayTuan.Sync.Kenh;
using Microsoft.EntityFrameworkCore;
using static CheDoNgayTuan.Sync.Tests.MoiTruongBaCap;

namespace CheDoNgayTuan.Sync.Tests;

public class DongBoBaCapTests
{
    private static async Task ThemQuanNhanAsync(Nut nut, Guid donViId, int soLuong)
    {
        await using var db = nut.TaoDb();
        for (var i = 1; i <= soLuong; i++)
            db.QuanNhans.Add(new QuanNhan { HoTen = $"Chiến sĩ {nut.Ma}-{i}", DonViId = donViId, DonViSoHuuId = donViId, CapBac = CapBac.BinhNhat });
        await db.SaveChangesAsync();
    }

    [Fact]
    public async Task DuLieuTrungDoi_LenDenTieuDoan_QuaDaiDoi()
    {
        await using var mt = await TaoAsync();
        await ThemQuanNhanAsync(mt.TrungDoi1, IdTrungDoi1, 10); // > KichThuocLo để kiểm tra chia lô
        await ThemQuanNhanAsync(mt.TrungDoi2, IdTrungDoi2, 3);

        await using (var db = mt.TrungDoi1.TaoDb())
        {
            var qn = await db.QuanNhans.FirstAsync();
            db.VangMats.Add(new VangMat { QuanNhanId = qn.Id, DonViSoHuuId = IdTrungDoi1, LyDo = LyDoVangMat.Phep, TuNgay = DateOnly.FromDateTime(DateTime.Today) });
            await db.SaveChangesAsync();
        }

        await mt.TrungDoi1.DongBoAsync();
        await mt.TrungDoi2.DongBoAsync();
        var kq = await mt.DaiDoi1.DongBoAsync();
        Assert.Empty(kq.TuChoi);

        await using var dbTd = mt.TieuDoan.TaoDb();
        var soLieu = await DichVuThongKe.QuanSoTheoNgayAsync(dbTd, IdTieuDoan, DateOnly.FromDateTime(DateTime.Today));
        Assert.Equal(13, soLieu[0].TongQuanSo);
        Assert.Equal(12, soLieu[0].CoMat);
    }

    [Fact]
    public async Task CheDoVaNhiemVu_TuTieuDoan_XuongDungTrungDoiDuocGiao()
    {
        await using var mt = await TaoAsync();
        await using (var db = mt.TieuDoan.TaoDb())
        {
            db.NhiemVus.Add(new NhiemVu
            {
                TieuDe = "Chuẩn bị hội thao", DonViGiaoId = IdTieuDoan, DonViNhanId = IdTrungDoi1,
                DonViSoHuuId = IdTieuDoan, HanHoanThanh = DateTime.Today.AddDays(3), NguoiGiao = "TĐT",
            });
            await db.SaveChangesAsync();
        }

        await mt.DaiDoi1.DongBoAsync();
        await mt.TrungDoi1.DongBoAsync();
        await mt.TrungDoi2.DongBoAsync();

        await using (var db = mt.TrungDoi1.TaoDb())
        {
            Assert.Equal(15, await db.CheDoMaus.CountAsync());
            var nv = await db.NhiemVus.SingleAsync();
            db.TienDoNhiemVus.Add(new TienDoNhiemVu { NhiemVuId = nv.Id, DonViId = IdTrungDoi1, DonViSoHuuId = IdTrungDoi1, TrangThai = TrangThaiNhiemVu.HoanThanh, PhanTramHoanThanh = 100 });
            await db.SaveChangesAsync();
        }
        await using (var db = mt.TrungDoi2.TaoDb())
        {
            Assert.Equal(15, await db.CheDoMaus.CountAsync());
            Assert.Equal(0, await db.NhiemVus.CountAsync()); // không được giao thì không nhận
        }

        await mt.TrungDoi1.DongBoAsync();
        await mt.DaiDoi1.DongBoAsync();
        await using (var db = mt.TieuDoan.TaoDb())
            Assert.Equal(TrangThaiNhiemVu.HoanThanh, (await db.TienDoNhiemVus.SingleAsync()).TrangThai);
    }

    [Fact]
    public async Task SuaVaXoa_LanTruyenPhienBanMoiNhat_DongBoLaiKhongTrung()
    {
        await using var mt = await TaoAsync();
        await ThemQuanNhanAsync(mt.TrungDoi1, IdTrungDoi1, 2);
        await mt.TrungDoi1.DongBoAsync();

        await using (var db = mt.TrungDoi1.TaoDb())
        {
            var ds = await db.QuanNhans.OrderBy(q => q.HoTen).ToListAsync();
            ds[0].ChucVu = "Tiểu đội trưởng";
            db.QuanNhans.Remove(ds[1]);
            await db.SaveChangesAsync();
        }
        await mt.TrungDoi1.DongBoAsync();
        var lan2 = await mt.TrungDoi1.DongBoAsync();
        Assert.Equal(0, lan2.DaGuiLen);

        await using var dbDd = mt.DaiDoi1.TaoDb();
        var dsDd = await dbDd.QuanNhans.OrderBy(q => q.HoTen).ToListAsync();
        Assert.Equal("Tiểu đội trưởng", dsDd[0].ChucVu);
        Assert.Equal(2, dsDd[0].PhienBan);
        Assert.True(dsDd[1].DaXoa);
    }

    [Fact]
    public async Task TrungDoi_GiaMaoDuLieuDonViKhac_BiTuChoi()
    {
        await using var mt = await TaoAsync();
        var yc = new YeuCauDongBo
        {
            MaMay = "B1", DonViId = IdTrungDoi1,
            GuiLen =
            [
                new ThayDoi("QuanNhan", Guid.NewGuid(), IdTrungDoi2, null, 1, false,
                    "{\"hoTen\":\"Giả\"}", "B1", null, DateTime.UtcNow),
            ],
        };
        var ph = await mt.DaiDoi1.MayChu.XuLyAsync(yc);
        Assert.Single(ph.TuChoi);
        await using var db = mt.DaiDoi1.TaoDb();
        Assert.Equal(0, await db.QuanNhans.CountAsync());
    }

    [Fact]
    public async Task DonViKhongPhaiCapDuoiTrucTiep_BiTuChoi()
    {
        await using var mt = await TaoAsync();
        var yc = new YeuCauDongBo { MaMay = "B1", DonViId = IdTrungDoi1 };
        await Assert.ThrowsAsync<LoiDongBo>(() => mt.TieuDoan.MayChu.XuLyAsync(yc));
    }

    [Fact]
    public void SaiKhoa_KhongGiaiMaDuoc()
    {
        var a = new MaHoaGoiTin(MaHoaGoiTin.SinhKhoaMoi());
        var b = new MaHoaGoiTin(MaHoaGoiTin.SinhKhoaMoi());
        var goi = a.MaHoa(new YeuCauDongBo { MaMay = "x", DonViId = Guid.NewGuid() });
        Assert.Throws<LoiDongBo>(() => b.GiaiMa<YeuCauDongBo>(goi));
        goi[^1] ^= 0xFF;
        Assert.Throws<LoiDongBo>(() => a.GiaiMa<YeuCauDongBo>(goi));
    }

    [Theory]
    [InlineData("127.0.0.1", true)]
    [InlineData("10.1.2.3", true)]
    [InlineData("172.20.0.5", true)]
    [InlineData("192.168.1.10", true)]
    [InlineData("8.8.8.8", false)]
    [InlineData("172.32.0.1", false)]
    [InlineData("::1", true)]
    [InlineData("fd00::1", true)]
    [InlineData("2001:4860::8888", false)]
    public void ChiChapNhanDiaChiNoiBo(string ip, bool mong) =>
        Assert.Equal(mong, BaoVeMangNoiBo.LaDiaChiNoiBo(System.Net.IPAddress.Parse(ip)));

    [Fact]
    public async Task KenhHttp_TuChoiDiaChiNgoaiMangNoiBo()
    {
        using var kenh = new KenhHttpLan("http://8.8.8.8:5300", new MaHoaGoiTin(MaHoaGoiTin.SinhKhoaMoi()));
        await Assert.ThrowsAsync<LoiDongBo>(() => kenh.TraoDoiAsync(new YeuCauDongBo { MaMay = "x", DonViId = Guid.NewGuid() }));
    }

    [Fact]
    public async Task DongBoQuaHttp_TrenLoopback()
    {
        await using var mt = await TaoAsync();
        var cong = LayCongTrong();
        mt.DaiDoi1.CauHinh.DiaChiLangNghe = "127.0.0.1";
        mt.DaiDoi1.CauHinh.CongLangNghe = cong;
        await using var mayChu = new MayChuHttpLan(mt.DaiDoi1.MayChu, new MaHoaGoiTin(mt.Khoa));
        await mayChu.BatDauAsync();

        await ThemQuanNhanAsync(mt.TrungDoi1, IdTrungDoi1, 4);
        using var kenh = new KenhHttpLan($"http://127.0.0.1:{cong}", new MaHoaGoiTin(mt.Khoa));
        mt.TrungDoi1.KetNoi(kenh);
        var kq = await mt.TrungDoi1.DongBoAsync();

        Assert.Equal(4, kq.DaGuiLen);
        await using var db = mt.DaiDoi1.TaoDb();
        Assert.Equal(4, await db.QuanNhans.CountAsync());
        await mayChu.DungAsync();
    }

    private static int LayCongTrong()
    {
        var l = new System.Net.Sockets.TcpListener(System.Net.IPAddress.Loopback, 0);
        l.Start();
        var cong = ((System.Net.IPEndPoint)l.LocalEndpoint).Port;
        l.Stop();
        return cong;
    }
}
