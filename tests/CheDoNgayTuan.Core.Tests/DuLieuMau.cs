using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Core.Services;

namespace CheDoNgayTuan.Core.Tests;

/// <summary>Tiểu đoàn 1 → Đại đội 1, 2 → mỗi đại đội 2 trung đội.</summary>
internal static class DuLieuMau
{
    public static readonly DonVi TieuDoan = new() { TenDonVi = "Tiểu đoàn 1", Cap = CapDonVi.TieuDoan };
    public static readonly DonVi DaiDoi1 = new() { TenDonVi = "Đại đội 1", Cap = CapDonVi.DaiDoi, DonViChaId = TieuDoan.Id, ThuTu = 1 };
    public static readonly DonVi DaiDoi2 = new() { TenDonVi = "Đại đội 2", Cap = CapDonVi.DaiDoi, DonViChaId = TieuDoan.Id, ThuTu = 2 };
    public static readonly DonVi TrungDoi1 = new() { TenDonVi = "Trung đội 1", Cap = CapDonVi.TrungDoi, DonViChaId = DaiDoi1.Id, ThuTu = 1 };
    public static readonly DonVi TrungDoi2 = new() { TenDonVi = "Trung đội 2", Cap = CapDonVi.TrungDoi, DonViChaId = DaiDoi1.Id, ThuTu = 2 };
    public static readonly DonVi TrungDoi3 = new() { TenDonVi = "Trung đội 3", Cap = CapDonVi.TrungDoi, DonViChaId = DaiDoi2.Id, ThuTu = 1 };

    public static CayDonVi Cay() => new([TieuDoan, DaiDoi1, DaiDoi2, TrungDoi1, TrungDoi2, TrungDoi3]);

    public static QuanNhan QuanNhan(DonVi dv, string ten) => new() { HoTen = ten, DonViId = dv.Id, DonViSoHuuId = dv.Id, CapBac = CapBac.BinhNhat };
}
