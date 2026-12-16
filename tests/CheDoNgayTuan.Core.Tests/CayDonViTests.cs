using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Core.Services;
using static CheDoNgayTuan.Core.Tests.DuLieuMau;

namespace CheDoNgayTuan.Core.Tests;

public class CayDonViTests
{
    [Fact]
    public void DonViVaCapDuoi_CuaTieuDoan_GomToanBo()
    {
        Assert.Equal(6, Cay().DonViVaCapDuoi(TieuDoan.Id).Count());
    }

    [Fact]
    public void DonViVaCapDuoi_CuaDaiDoi_ChiGomNhanhMinh()
    {
        var ids = Cay().IdDonViVaCapDuoi(DaiDoi1.Id);
        Assert.Equal([DaiDoi1.Id, TrungDoi1.Id, TrungDoi2.Id], ids.OrderBy(x => x == DaiDoi1.Id ? 0 : 1).ThenBy(x => x == TrungDoi1.Id ? 0 : 1));
        Assert.DoesNotContain(TrungDoi3.Id, ids);
    }

    [Fact]
    public void DonViVaCapTren_TuTrungDoi_LenDenTieuDoan()
    {
        var ds = Cay().DonViVaCapTren(TrungDoi1.Id).Select(d => d.Cap).ToList();
        Assert.Equal([CapDonVi.TrungDoi, CapDonVi.DaiDoi, CapDonVi.TieuDoan], ds);
    }

    [Fact]
    public void PhanQuyen_ChiHuyDaiDoi_XemDuocTrungDoiCuaMinh_KhongXemDuocDaiDoiKhac()
    {
        var pq = new PhanQuyen(Cay());
        var chiHuy = new NguoiDung { VaiTro = VaiTro.ChiHuy, DonViId = DaiDoi1.Id };
        Assert.True(pq.DuocXem(chiHuy, TrungDoi1.Id));
        Assert.False(pq.DuocXem(chiHuy, TrungDoi3.Id));
        Assert.False(pq.DuocXem(chiHuy, TieuDoan.Id));
        Assert.True(pq.DuocGiaoNhiemVu(chiHuy, TrungDoi2.Id));
        Assert.False(pq.DuocGiaoNhiemVu(chiHuy, DaiDoi1.Id));
    }

    [Fact]
    public void PhanQuyen_CapTren_KhongSuaDuocSoLieuCapDuoi()
    {
        var pq = new PhanQuyen(Cay());
        var chiHuyTd = new NguoiDung { VaiTro = VaiTro.ChiHuy, DonViId = TieuDoan.Id };
        Assert.False(pq.DuocGhi(chiHuyTd, QuanNhan(TrungDoi1, "A")));
        Assert.True(pq.DuocXacNhan(chiHuyTd, TrungDoi1.Id));
    }
}
