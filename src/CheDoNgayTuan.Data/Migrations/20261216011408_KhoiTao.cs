using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace CheDoNgayTuan.Data.Migrations
{
    /// <inheritdoc />
    public partial class KhoiTao : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "BienDongQuanSos",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "TEXT", nullable: false),
                    QuanNhanId = table.Column<Guid>(type: "TEXT", nullable: false),
                    Loai = table.Column<int>(type: "INTEGER", nullable: false),
                    Ngay = table.Column<DateOnly>(type: "TEXT", nullable: false),
                    NoiDung = table.Column<string>(type: "TEXT", nullable: true),
                    DaXacMinh = table.Column<bool>(type: "INTEGER", nullable: false),
                    DonViSoHuuId = table.Column<Guid>(type: "TEXT", nullable: false),
                    PhienBan = table.Column<long>(type: "INTEGER", nullable: false),
                    CapNhatLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false),
                    CapNhatBoi = table.Column<string>(type: "TEXT", nullable: true),
                    DaXoa = table.Column<bool>(type: "INTEGER", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_BienDongQuanSos", x => x.Id);
                });

            migrationBuilder.CreateTable(
                name: "CheDoMaus",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "TEXT", nullable: false),
                    TenCheDo = table.Column<string>(type: "TEXT", nullable: false),
                    Loai = table.Column<int>(type: "INTEGER", nullable: false),
                    GioBatDau = table.Column<TimeOnly>(type: "TEXT", nullable: false),
                    GioKetThuc = table.Column<TimeOnly>(type: "TEXT", nullable: false),
                    ThuTrongTuan = table.Column<int>(type: "INTEGER", nullable: true),
                    ThuTu = table.Column<int>(type: "INTEGER", nullable: false),
                    DangApDung = table.Column<bool>(type: "INTEGER", nullable: false),
                    MoTa = table.Column<string>(type: "TEXT", nullable: true),
                    DonViSoHuuId = table.Column<Guid>(type: "TEXT", nullable: false),
                    PhienBan = table.Column<long>(type: "INTEGER", nullable: false),
                    CapNhatLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false),
                    CapNhatBoi = table.Column<string>(type: "TEXT", nullable: true),
                    DaXoa = table.Column<bool>(type: "INTEGER", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_CheDoMaus", x => x.Id);
                });

            migrationBuilder.CreateTable(
                name: "DonVis",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "TEXT", nullable: false),
                    MaDonVi = table.Column<string>(type: "TEXT", nullable: false),
                    TenDonVi = table.Column<string>(type: "TEXT", nullable: false),
                    Cap = table.Column<int>(type: "INTEGER", nullable: false),
                    DonViChaId = table.Column<Guid>(type: "TEXT", nullable: true),
                    ThuTu = table.Column<int>(type: "INTEGER", nullable: false),
                    DonViSoHuuId = table.Column<Guid>(type: "TEXT", nullable: false),
                    PhienBan = table.Column<long>(type: "INTEGER", nullable: false),
                    CapNhatLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false),
                    CapNhatBoi = table.Column<string>(type: "TEXT", nullable: true),
                    DaXoa = table.Column<bool>(type: "INTEGER", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_DonVis", x => x.Id);
                });

            migrationBuilder.CreateTable(
                name: "KetQuaCheDos",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "TEXT", nullable: false),
                    DonViId = table.Column<Guid>(type: "TEXT", nullable: false),
                    CheDoMauId = table.Column<Guid>(type: "TEXT", nullable: false),
                    Ngay = table.Column<DateOnly>(type: "TEXT", nullable: false),
                    TrangThai = table.Column<int>(type: "INTEGER", nullable: false),
                    QuanSoThamGia = table.Column<int>(type: "INTEGER", nullable: true),
                    NoiDungCanKhacPhuc = table.Column<string>(type: "TEXT", nullable: true),
                    GhiChu = table.Column<string>(type: "TEXT", nullable: true),
                    DaXacNhan = table.Column<bool>(type: "INTEGER", nullable: false),
                    NguoiXacNhan = table.Column<string>(type: "TEXT", nullable: true),
                    DonViSoHuuId = table.Column<Guid>(type: "TEXT", nullable: false),
                    PhienBan = table.Column<long>(type: "INTEGER", nullable: false),
                    CapNhatLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false),
                    CapNhatBoi = table.Column<string>(type: "TEXT", nullable: true),
                    DaXoa = table.Column<bool>(type: "INTEGER", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_KetQuaCheDos", x => x.Id);
                });

            migrationBuilder.CreateTable(
                name: "NguoiDungs",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "TEXT", nullable: false),
                    TenDangNhap = table.Column<string>(type: "TEXT", nullable: false),
                    HoTen = table.Column<string>(type: "TEXT", nullable: false),
                    MatKhauHash = table.Column<string>(type: "TEXT", nullable: false),
                    VaiTro = table.Column<int>(type: "INTEGER", nullable: false),
                    DonViId = table.Column<Guid>(type: "TEXT", nullable: false),
                    BiKhoa = table.Column<bool>(type: "INTEGER", nullable: false),
                    PhaiDoiMatKhau = table.Column<bool>(type: "INTEGER", nullable: false),
                    TaoLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_NguoiDungs", x => x.Id);
                });

            migrationBuilder.CreateTable(
                name: "NhatKyThayDoi",
                columns: table => new
                {
                    SoThuTu = table.Column<long>(type: "INTEGER", nullable: false)
                        .Annotation("Sqlite:Autoincrement", true),
                    LoaiThucThe = table.Column<string>(type: "TEXT", nullable: false),
                    ThucTheId = table.Column<Guid>(type: "TEXT", nullable: false),
                    DonViSoHuuId = table.Column<Guid>(type: "TEXT", nullable: false),
                    PhamViNhanId = table.Column<Guid>(type: "TEXT", nullable: true),
                    PhienBan = table.Column<long>(type: "INTEGER", nullable: false),
                    DaXoa = table.Column<bool>(type: "INTEGER", nullable: false),
                    DuLieuJson = table.Column<string>(type: "TEXT", nullable: false),
                    MayNguon = table.Column<string>(type: "TEXT", nullable: false),
                    CapNhatBoi = table.Column<string>(type: "TEXT", nullable: true),
                    CapNhatLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false),
                    GhiLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_NhatKyThayDoi", x => x.SoThuTu);
                });

            migrationBuilder.CreateTable(
                name: "NhiemVus",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "TEXT", nullable: false),
                    TieuDe = table.Column<string>(type: "TEXT", nullable: false),
                    NoiDung = table.Column<string>(type: "TEXT", nullable: false),
                    DonViGiaoId = table.Column<Guid>(type: "TEXT", nullable: false),
                    DonViNhanId = table.Column<Guid>(type: "TEXT", nullable: false),
                    HanHoanThanh = table.Column<DateTime>(type: "TEXT", nullable: false),
                    UuTien = table.Column<int>(type: "INTEGER", nullable: false),
                    NguoiGiao = table.Column<string>(type: "TEXT", nullable: false),
                    DonViSoHuuId = table.Column<Guid>(type: "TEXT", nullable: false),
                    PhienBan = table.Column<long>(type: "INTEGER", nullable: false),
                    CapNhatLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false),
                    CapNhatBoi = table.Column<string>(type: "TEXT", nullable: true),
                    DaXoa = table.Column<bool>(type: "INTEGER", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_NhiemVus", x => x.Id);
                });

            migrationBuilder.CreateTable(
                name: "QuanNhans",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "TEXT", nullable: false),
                    HoTen = table.Column<string>(type: "TEXT", nullable: false),
                    CapBac = table.Column<int>(type: "INTEGER", nullable: false),
                    ChucVu = table.Column<string>(type: "TEXT", nullable: false),
                    DoiTuong = table.Column<int>(type: "INTEGER", nullable: false),
                    DonViId = table.Column<Guid>(type: "TEXT", nullable: false),
                    NgaySinh = table.Column<DateOnly>(type: "TEXT", nullable: true),
                    NgayNhapNgu = table.Column<DateOnly>(type: "TEXT", nullable: true),
                    NgayVeDonVi = table.Column<DateOnly>(type: "TEXT", nullable: true),
                    NgayRoiDonVi = table.Column<DateOnly>(type: "TEXT", nullable: true),
                    TrangThai = table.Column<int>(type: "INTEGER", nullable: false),
                    QueQuan = table.Column<string>(type: "TEXT", nullable: true),
                    GhiChu = table.Column<string>(type: "TEXT", nullable: true),
                    DonViSoHuuId = table.Column<Guid>(type: "TEXT", nullable: false),
                    PhienBan = table.Column<long>(type: "INTEGER", nullable: false),
                    CapNhatLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false),
                    CapNhatBoi = table.Column<string>(type: "TEXT", nullable: true),
                    DaXoa = table.Column<bool>(type: "INTEGER", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_QuanNhans", x => x.Id);
                });

            migrationBuilder.CreateTable(
                name: "TienDoNhiemVus",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "TEXT", nullable: false),
                    NhiemVuId = table.Column<Guid>(type: "TEXT", nullable: false),
                    DonViId = table.Column<Guid>(type: "TEXT", nullable: false),
                    TrangThai = table.Column<int>(type: "INTEGER", nullable: false),
                    PhanTramHoanThanh = table.Column<int>(type: "INTEGER", nullable: false),
                    BaoCao = table.Column<string>(type: "TEXT", nullable: true),
                    DonViSoHuuId = table.Column<Guid>(type: "TEXT", nullable: false),
                    PhienBan = table.Column<long>(type: "INTEGER", nullable: false),
                    CapNhatLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false),
                    CapNhatBoi = table.Column<string>(type: "TEXT", nullable: true),
                    DaXoa = table.Column<bool>(type: "INTEGER", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_TienDoNhiemVus", x => x.Id);
                });

            migrationBuilder.CreateTable(
                name: "TrangThaiDongBos",
                columns: table => new
                {
                    Khoa = table.Column<string>(type: "TEXT", nullable: false),
                    GiaTri = table.Column<string>(type: "TEXT", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_TrangThaiDongBos", x => x.Khoa);
                });

            migrationBuilder.CreateTable(
                name: "VangMats",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "TEXT", nullable: false),
                    QuanNhanId = table.Column<Guid>(type: "TEXT", nullable: false),
                    LyDo = table.Column<int>(type: "INTEGER", nullable: false),
                    TuNgay = table.Column<DateOnly>(type: "TEXT", nullable: false),
                    DenNgay = table.Column<DateOnly>(type: "TEXT", nullable: true),
                    GhiChu = table.Column<string>(type: "TEXT", nullable: true),
                    DonViSoHuuId = table.Column<Guid>(type: "TEXT", nullable: false),
                    PhienBan = table.Column<long>(type: "INTEGER", nullable: false),
                    CapNhatLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false),
                    CapNhatBoi = table.Column<string>(type: "TEXT", nullable: true),
                    DaXoa = table.Column<bool>(type: "INTEGER", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_VangMats", x => x.Id);
                });

            migrationBuilder.CreateTable(
                name: "XacNhanQuanSos",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "TEXT", nullable: false),
                    DonViId = table.Column<Guid>(type: "TEXT", nullable: false),
                    Ngay = table.Column<DateOnly>(type: "TEXT", nullable: false),
                    TongQuanSo = table.Column<int>(type: "INTEGER", nullable: false),
                    CoMat = table.Column<int>(type: "INTEGER", nullable: false),
                    VangMat = table.Column<int>(type: "INTEGER", nullable: false),
                    NguoiXacNhan = table.Column<string>(type: "TEXT", nullable: false),
                    XacNhanLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false),
                    GhiChu = table.Column<string>(type: "TEXT", nullable: true),
                    DonViSoHuuId = table.Column<Guid>(type: "TEXT", nullable: false),
                    PhienBan = table.Column<long>(type: "INTEGER", nullable: false),
                    CapNhatLucUtc = table.Column<DateTime>(type: "TEXT", nullable: false),
                    CapNhatBoi = table.Column<string>(type: "TEXT", nullable: true),
                    DaXoa = table.Column<bool>(type: "INTEGER", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_XacNhanQuanSos", x => x.Id);
                });

            migrationBuilder.CreateIndex(
                name: "IX_BienDongQuanSos_QuanNhanId",
                table: "BienDongQuanSos",
                column: "QuanNhanId");

            migrationBuilder.CreateIndex(
                name: "IX_DonVis_DonViChaId",
                table: "DonVis",
                column: "DonViChaId");

            migrationBuilder.CreateIndex(
                name: "IX_DonVis_MaDonVi",
                table: "DonVis",
                column: "MaDonVi");

            migrationBuilder.CreateIndex(
                name: "IX_KetQuaCheDos_DonViId_Ngay_CheDoMauId",
                table: "KetQuaCheDos",
                columns: new[] { "DonViId", "Ngay", "CheDoMauId" });

            migrationBuilder.CreateIndex(
                name: "IX_NguoiDungs_TenDangNhap",
                table: "NguoiDungs",
                column: "TenDangNhap",
                unique: true);

            migrationBuilder.CreateIndex(
                name: "IX_NhatKyThayDoi_DonViSoHuuId",
                table: "NhatKyThayDoi",
                column: "DonViSoHuuId");

            migrationBuilder.CreateIndex(
                name: "IX_NhatKyThayDoi_ThucTheId_PhienBan",
                table: "NhatKyThayDoi",
                columns: new[] { "ThucTheId", "PhienBan" });

            migrationBuilder.CreateIndex(
                name: "IX_NhiemVus_DonViNhanId",
                table: "NhiemVus",
                column: "DonViNhanId");

            migrationBuilder.CreateIndex(
                name: "IX_QuanNhans_DonViId",
                table: "QuanNhans",
                column: "DonViId");

            migrationBuilder.CreateIndex(
                name: "IX_QuanNhans_HoTen",
                table: "QuanNhans",
                column: "HoTen");

            migrationBuilder.CreateIndex(
                name: "IX_TienDoNhiemVus_NhiemVuId",
                table: "TienDoNhiemVus",
                column: "NhiemVuId");

            migrationBuilder.CreateIndex(
                name: "IX_VangMats_QuanNhanId_TuNgay",
                table: "VangMats",
                columns: new[] { "QuanNhanId", "TuNgay" });

            migrationBuilder.CreateIndex(
                name: "IX_XacNhanQuanSos_DonViId_Ngay",
                table: "XacNhanQuanSos",
                columns: new[] { "DonViId", "Ngay" });
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "BienDongQuanSos");

            migrationBuilder.DropTable(
                name: "CheDoMaus");

            migrationBuilder.DropTable(
                name: "DonVis");

            migrationBuilder.DropTable(
                name: "KetQuaCheDos");

            migrationBuilder.DropTable(
                name: "NguoiDungs");

            migrationBuilder.DropTable(
                name: "NhatKyThayDoi");

            migrationBuilder.DropTable(
                name: "NhiemVus");

            migrationBuilder.DropTable(
                name: "QuanNhans");

            migrationBuilder.DropTable(
                name: "TienDoNhiemVus");

            migrationBuilder.DropTable(
                name: "TrangThaiDongBos");

            migrationBuilder.DropTable(
                name: "VangMats");

            migrationBuilder.DropTable(
                name: "XacNhanQuanSos");
        }
    }
}
