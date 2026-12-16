namespace CheDoNgayTuan.Core.DomainModel;

/// <summary>Hồ sơ quân nhân. Đơn vị sở hữu = đơn vị đang quản lý quân nhân.</summary>
public class QuanNhan : ThucTheDongBo
{
    public string HoTen { get; set; } = "";
    public CapBac CapBac { get; set; }
    public string ChucVu { get; set; } = "";
    public DoiTuongQuanNhan DoiTuong { get; set; }
    public Guid DonViId { get; set; }
    public DateOnly? NgaySinh { get; set; }
    public DateOnly? NgayNhapNgu { get; set; }
    public DateOnly? NgayVeDonVi { get; set; }
    public DateOnly? NgayRoiDonVi { get; set; }
    public TrangThaiQuanNhan TrangThai { get; set; } = TrangThaiQuanNhan.DangCongTac;
    public string? QueQuan { get; set; }
    public string? GhiChu { get; set; }

    /// <summary>Quân nhân có thuộc quân số đơn vị vào ngày <paramref name="ngay"/> hay không.</summary>
    public bool ThuocQuanSo(DateOnly ngay) =>
        !DaXoa
        && (NgayVeDonVi is null || NgayVeDonVi <= ngay)
        && (NgayRoiDonVi is null || NgayRoiDonVi > ngay)
        && (TrangThai == TrangThaiQuanNhan.DangCongTac || (NgayRoiDonVi is not null && NgayRoiDonVi > ngay));
}

/// <summary>Một lần vắng mặt của quân nhân (phép, ốm, công tác...).</summary>
public class VangMat : ThucTheDongBo
{
    public Guid QuanNhanId { get; set; }
    public LyDoVangMat LyDo { get; set; }
    public DateOnly TuNgay { get; set; }
    /// <summary>null = chưa xác định ngày về.</summary>
    public DateOnly? DenNgay { get; set; }
    public string? GhiChu { get; set; }

    public bool BaoPhu(DateOnly ngay) => !DaXoa && TuNgay <= ngay && (DenNgay is null || DenNgay >= ngay);
}

/// <summary>Biến động quân số (chuyển đến, chuyển đi, ra quân...). Phục vụ tra cứu lịch sử và cảnh báo.</summary>
public class BienDongQuanSo : ThucTheDongBo
{
    public Guid QuanNhanId { get; set; }
    public LoaiBienDong Loai { get; set; }
    public DateOnly Ngay { get; set; }
    public string? NoiDung { get; set; }
    public bool DaXacMinh { get; set; }
}

/// <summary>Đơn vị xác nhận đã chốt báo cáo quân số trong ngày.</summary>
public class XacNhanQuanSo : ThucTheDongBo
{
    public Guid DonViId { get; set; }
    public DateOnly Ngay { get; set; }
    public int TongQuanSo { get; set; }
    public int CoMat { get; set; }
    public int VangMat { get; set; }
    public string NguoiXacNhan { get; set; } = "";
    public DateTime XacNhanLucUtc { get; set; }
    public string? GhiChu { get; set; }
}
