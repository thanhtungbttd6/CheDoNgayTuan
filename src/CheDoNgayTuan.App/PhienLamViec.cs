using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Core.Services;
using CheDoNgayTuan.Data;
using CheDoNgayTuan.Sync;

namespace CheDoNgayTuan.App;

/// <summary>Trạng thái dùng chung của ứng dụng sau khi khởi động / đăng nhập.</summary>
public sealed class PhienLamViec(string duongDanCsdl, CauHinhNut nut, CauHinhNhacViec nhacViec)
{
    public CauHinhNut Nut { get; } = nut;
    public CauHinhNhacViec CauHinhNhacViec { get; } = nhacViec;
    public NguoiDung? NguoiDung { get; set; }
    public CayDonVi Cay { get; set; } = new([]);
    public PhanQuyen PhanQuyen => new(Cay);
    public DonVi? DonViMinh => Cay.Tim(Nut.DonViId);

    public AppDbContext TaoDb() =>
        new(TaoCsdl.TuyChon(duongDanCsdl)) { MaMay = Nut.MaMay, NguoiDungHienTai = NguoiDung?.TenDangNhap };
}
