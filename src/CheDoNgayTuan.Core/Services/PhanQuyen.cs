using CheDoNgayTuan.Core.DomainModel;

namespace CheDoNgayTuan.Core.Services;

/// <summary>
/// Quy tắc phân quyền theo chức trách. Mọi màn hình / dịch vụ phải hỏi lớp này trước khi đọc / ghi.
/// - Xem: đơn vị mình và toàn bộ cấp dưới.
/// - Ghi: chỉ bản ghi thuộc sở hữu đơn vị mình (cấp trên không sửa hộ số liệu cấp dưới).
/// - Xác nhận kết quả: chỉ huy đơn vị mình hoặc cấp trên.
/// - Giao nhiệm vụ: chỉ huy, giao cho đơn vị cấp dưới.
/// </summary>
public sealed class PhanQuyen(CayDonVi cay)
{
    public bool DuocXem(NguoiDung nd, Guid donViId) =>
        !nd.BiKhoa && cay.LaCapDuoiHoacChinhNo(donViId, nd.DonViId);

    public bool DuocGhi(NguoiDung nd, ThucTheDongBo banGhi) =>
        !nd.BiKhoa && nd.VaiTro >= VaiTro.CanBoQuanLy && banGhi.DonViSoHuuId == nd.DonViId;

    public bool DuocGhiChoDonVi(NguoiDung nd, Guid donViId) =>
        !nd.BiKhoa && nd.VaiTro >= VaiTro.CanBoQuanLy && donViId == nd.DonViId;

    public bool DuocXacNhan(NguoiDung nd, Guid donViId) =>
        !nd.BiKhoa && nd.VaiTro >= VaiTro.ChiHuy && cay.LaCapDuoiHoacChinhNo(donViId, nd.DonViId);

    public bool DuocGiaoNhiemVu(NguoiDung nd, Guid donViNhanId) =>
        !nd.BiKhoa && nd.VaiTro >= VaiTro.ChiHuy
        && donViNhanId != nd.DonViId
        && cay.LaCapDuoiHoacChinhNo(donViNhanId, nd.DonViId);

    public bool DuocQuanTri(NguoiDung nd) => !nd.BiKhoa && nd.VaiTro == VaiTro.QuanTri;
}
