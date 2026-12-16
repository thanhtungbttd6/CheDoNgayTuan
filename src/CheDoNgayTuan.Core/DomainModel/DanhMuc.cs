namespace CheDoNgayTuan.Core.DomainModel;

/// <summary>Cấp đơn vị. Phiên bản 1 hỗ trợ từ Tiểu đoàn trở xuống.</summary>
public enum CapDonVi
{
    TrungDoi = 1,
    DaiDoi = 2,
    TieuDoan = 3,
    // Dự phòng mở rộng: TrungDoan = 4, SuDoan = 5
}

public enum DoiTuongQuanNhan
{
    SiQuan = 1,
    QuanNhanChuyenNghiep = 2,
    HaSiQuanBinhSi = 3,
    CongNhanVienChucQuocPhong = 4,
}

public enum CapBac
{
    BinhNhi = 1, BinhNhat, HaSi, TrungSi, ThuongSi,
    ThieuUy, TrungUy, ThuongUy, DaiUy,
    ThieuTa, TrungTa, ThuongTa, DaiTa,
    ThieuUyQNCN = 20, TrungUyQNCN, ThuongUyQNCN, DaiUyQNCN, ThieuTaQNCN, TrungTaQNCN, ThuongTaQNCN,
    KhongCo = 99,
}

public enum TrangThaiQuanNhan
{
    DangCongTac = 1,
    DaChuyenDi = 2,
    DaRaQuan = 3,
}

public enum LyDoVangMat
{
    Phep = 1,
    Om = 2,
    DiVien = 3,
    CongTac = 4,
    HocTap = 5,
    TranhThu = 6,
    Khac = 99,
}

public enum LoaiBienDong
{
    ChuyenDen = 1,
    ChuyenDi = 2,
    NhapNgu = 3,
    RaQuan = 4,
    DieuChinhThongTin = 5,
}

public enum LoaiCheDo
{
    Ngay = 1,
    Tuan = 2,
}

public enum TrangThaiThucHien
{
    ChuaCapNhat = 0,
    HoanThanh = 1,
    ChuaHoanThanh = 2,
    KhongThucHien = 3,
}

public enum TrangThaiNhiemVu
{
    MoiGiao = 0,
    DaNhan = 1,
    DangThucHien = 2,
    HoanThanh = 3,
    KhongHoanThanh = 4,
    Huy = 5,
}

public enum MucDoUuTien
{
    Thap = 1,
    BinhThuong = 2,
    Cao = 3,
    KhanCap = 4,
}

/// <summary>Vai trò người dùng, quyết định quyền thao tác trong phạm vi đơn vị của họ.</summary>
public enum VaiTro
{
    /// <summary>Chỉ xem số liệu đơn vị mình và cấp dưới.</summary>
    NguoiXem = 1,
    /// <summary>Cán bộ quản lý trực tiếp: cập nhật quân số, kết quả chế độ của đơn vị mình.</summary>
    CanBoQuanLy = 2,
    /// <summary>Người chỉ huy: như cán bộ quản lý + xác nhận kết quả, giao nhiệm vụ cho cấp dưới.</summary>
    ChiHuy = 3,
    /// <summary>Quản trị hệ thống tại máy: quản lý tài khoản, cấu hình đồng bộ.</summary>
    QuanTri = 4,
}
