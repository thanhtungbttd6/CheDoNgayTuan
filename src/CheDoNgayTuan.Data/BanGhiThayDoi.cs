namespace CheDoNgayTuan.Data;

/// <summary>
/// Nhật ký thay đổi (change log). Mỗi lần một bản ghi đồng bộ được thêm / sửa / xoá sinh ra một dòng.
/// Vai trò kép: (1) hàng đợi gửi đi khi đồng bộ, (2) lịch sử cập nhật dữ liệu phục vụ kiểm tra.
/// </summary>
public class BanGhiThayDoi
{
    /// <summary>Số thứ tự tăng dần trên máy này. Con trỏ đồng bộ dựa vào cột này.</summary>
    public long SoThuTu { get; set; }
    public string LoaiThucThe { get; set; } = "";
    public Guid ThucTheId { get; set; }
    public Guid DonViSoHuuId { get; set; }
    public Guid? PhamViNhanId { get; set; }
    public long PhienBan { get; set; }
    public bool DaXoa { get; set; }
    /// <summary>Nội dung đầy đủ bản ghi tại phiên bản này (JSON).</summary>
    public string DuLieuJson { get; set; } = "";
    /// <summary>Mã máy đã tạo ra thay đổi gốc.</summary>
    public string MayNguon { get; set; } = "";
    public string? CapNhatBoi { get; set; }
    public DateTime CapNhatLucUtc { get; set; }
    /// <summary>Thời điểm dòng nhật ký được ghi vào máy này.</summary>
    public DateTime GhiLucUtc { get; set; }
}

/// <summary>Bảng khoá - giá trị lưu trạng thái đồng bộ (con trỏ gửi / nhận...).</summary>
public class TrangThaiDongBo
{
    public string Khoa { get; set; } = "";
    public string GiaTri { get; set; } = "";
}
