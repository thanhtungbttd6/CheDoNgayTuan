using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Core.Security;
using CheDoNgayTuan.Core.Services;
using static CheDoNgayTuan.Core.Tests.DuLieuMau;

namespace CheDoNgayTuan.Core.Tests;

public class ThongKeVaNhacViecTests
{
    private static readonly DateOnly Ngay = new(2026, 12, 14); // Thứ Hai

    [Fact]
    public void ThongKe_TongHopTheoCapDuoi_CongDonDung()
    {
        var qn = new[]
        {
            QuanNhan(TrungDoi1, "A"), QuanNhan(TrungDoi1, "B"), QuanNhan(TrungDoi2, "C"),
            QuanNhan(TrungDoi3, "D"), QuanNhan(DaiDoi1, "E"),
        };
        var vang = new[]
        {
            new VangMat { QuanNhanId = qn[0].Id, LyDo = LyDoVangMat.Phep, TuNgay = Ngay.AddDays(-2), DenNgay = Ngay.AddDays(3) },
            new VangMat { QuanNhanId = qn[3].Id, LyDo = LyDoVangMat.Om, TuNgay = Ngay },
            new VangMat { QuanNhanId = qn[2].Id, LyDo = LyDoVangMat.Phep, TuNgay = Ngay.AddDays(-5), DenNgay = Ngay.AddDays(-1) }, // đã về
        };

        var kq = new ThongKeQuanSo(Cay()).TongHopTheoCapDuoi(TieuDoan.Id, Ngay, qn, vang);

        var td = kq[0];
        Assert.Equal(5, td.TongQuanSo);
        Assert.Equal(3, td.CoMat);
        Assert.Equal(1, td.VangTheoLyDo[LyDoVangMat.Phep]);
        Assert.Equal(1, td.VangTheoLyDo[LyDoVangMat.Om]);

        var dd1 = kq.Single(x => x.DonViId == DaiDoi1.Id);
        Assert.Equal(4, dd1.TongQuanSo);
        Assert.Equal(3, dd1.CoMat);
    }

    [Fact]
    public void ThongKe_QuanNhanDaChuyenDi_KhongTinh()
    {
        var a = QuanNhan(TrungDoi1, "A");
        var b = QuanNhan(TrungDoi1, "B");
        b.TrangThai = TrangThaiQuanNhan.DaChuyenDi;
        b.NgayRoiDonVi = Ngay.AddDays(-1);
        var kq = new ThongKeQuanSo(Cay()).Tinh(TrungDoi1.Id, Ngay, [a, b], []);
        Assert.Equal(1, kq.TongQuanSo);
    }

    [Fact]
    public void CheDoTuan_ChiApDungDungThu()
    {
        var chaoCo = DanhMucCheDoMacDinh.Tao(TieuDoan.Id).Single(c => c.TenCheDo == "Chào cờ");
        Assert.True(chaoCo.ApDungVaoNgay(Ngay));
        Assert.False(chaoCo.ApDungVaoNgay(Ngay.AddDays(1)));
    }

    [Fact]
    public void NhacViec_CanhBaoChuaCapNhatKetQua_VaChuaChotQuanSo()
    {
        var cheDo = new CheDoMau { TenCheDo = "Thể dục sáng", Loai = LoaiCheDo.Ngay, GioBatDau = new(5, 35), GioKetThuc = new(6, 0) };
        var nv = new NhiemVu { TieuDe = "Bảo dưỡng vũ khí", DonViNhanId = TrungDoi1.Id, HanHoanThanh = Ngay.ToDateTime(new TimeOnly(17, 0)) };
        var dl = new DuLieuNhacViec([cheDo], [], [], [nv], [], []);

        var ds = new NhacViec(new CauHinhNhacViec()).Tinh(TrungDoi1.Id, Ngay.ToDateTime(new TimeOnly(8, 0)), dl);

        Assert.Contains(ds, m => m.Loai == LoaiNhacViec.CheDoChuaCapNhatKetQua);
        Assert.Contains(ds, m => m.Loai == LoaiNhacViec.ChuaChotQuanSo);
        Assert.Contains(ds, m => m.Loai == LoaiNhacViec.NhiemVuSapDenHan);
    }

    [Fact]
    public void MatKhau_BamVaKiemTra()
    {
        var h = MatKhau.Bam("MatKhau@123");
        Assert.True(MatKhau.KiemTra("MatKhau@123", h));
        Assert.False(MatKhau.KiemTra("sai", h));
    }
}
