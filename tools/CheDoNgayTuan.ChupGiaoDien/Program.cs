// Chụp ảnh giao diện không cần đăng nhập / không cần màn hình thật:
//   dotnet run --project tools/CheDoNgayTuan.ChupGiaoDien -- <thư mục ảnh>
// Dựng CSDL mẫu tạm, mở từng màn hình, vẽ ra PNG. Lỗi XAML lúc chạy sẽ làm công cụ báo lỗi (mã thoát khác 0).
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using CheDoNgayTuan.App;
using CheDoNgayTuan.App.Views;
using CheDoNgayTuan.Core.DomainModel;
using CheDoNgayTuan.Core.Services;
using CheDoNgayTuan.Data;
using CheDoNgayTuan.Data.DichVu;
using CheDoNgayTuan.Sync;
using Microsoft.EntityFrameworkCore;

namespace CheDoNgayTuan.ChupGiaoDien;

public static class Program
{
    [STAThread]
    public static int Main(string[] args)
    {
        var thuMucAnh = Path.GetFullPath(args.Length > 0 ? args[0] : "anh-giao-dien");
        Directory.CreateDirectory(thuMucAnh);
        // Chốt an toàn: không bao giờ treo CI quá 2 phút.
        new Thread(() => { Thread.Sleep(120_000); Console.Error.WriteLine("Quá thời gian chụp ảnh"); Environment.Exit(2); }) { IsBackground = true }.Start();
        try
        {
            Console.WriteLine("Khởi tạo ứng dụng...");
            var app = new App.App();
            app.InitializeComponent();
            Console.WriteLine("Dựng dữ liệu mẫu...");
            var phien = Task.Run(DungDuLieuMauAsync).GetAwaiter().GetResult();
            Console.WriteLine("Chụp màn hình đăng nhập...");

            Chup(new DangNhapWindow(phien), Path.Combine(thuMucAnh, "01-dang-nhap.png"), 860, 520);

            var main = new MainWindow(phien, new DichVuDongBoNen(phien));
            var ds = (ListBox)main.FindName("DsChucNang");
            string[] ten = ["02-tong-quan", "03-quan-nhan", "04-che-do", "05-giao-viec", "06-dong-bo"];
            for (var i = 0; i < ten.Length; i++)
            {
                Console.WriteLine($"Chụp {ten[i]}...");
                ds.SelectedIndex = i;
                ChoGiaoDien(1500);
                Chup(main, Path.Combine(thuMucAnh, ten[i] + ".png"), 1440, 900);
            }
            Console.WriteLine($"Đã chụp vào {thuMucAnh}");
            return 0;
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine(ex);
            return 1;
        }
    }

    private static void Chup(Window w, string file, int rong, int cao)
    {
        var goc = (FrameworkElement)w.Content;
        var nen = new Border { Background = w.Background, Child = null };
        w.Content = null;
        nen.Child = goc;
        TextElementHelper(nen, w);
        nen.Measure(new Size(rong, cao));
        nen.Arrange(new Rect(0, 0, rong, cao));
        nen.UpdateLayout();
        ChoGiaoDien(800);
        nen.UpdateLayout();

        var bmp = new RenderTargetBitmap(rong, cao, 96, 96, PixelFormats.Pbgra32);
        bmp.Render(nen);
        var enc = new PngBitmapEncoder();
        enc.Frames.Add(BitmapFrame.Create(bmp));
        using (var fs = File.Create(file)) enc.Save(fs);

        nen.Child = null;
        w.Content = goc;
    }

    private static void TextElementHelper(Border nen, Window w)
    {
        System.Windows.Documents.TextElement.SetFontFamily(nen, w.FontFamily);
        System.Windows.Documents.TextElement.SetFontSize(nen, w.FontSize);
        System.Windows.Documents.TextElement.SetForeground(nen, w.Foreground);
    }

    /// <summary>Bơm hàng đợi giao diện để các tác vụ async (nạp dữ liệu) chạy xong.</summary>
    private static void ChoGiaoDien(int ms)
    {
        var het = DateTime.UtcNow.AddMilliseconds(ms);
        while (DateTime.UtcNow < het)
        {
            var frame = new DispatcherFrame();
            Dispatcher.CurrentDispatcher.BeginInvoke(DispatcherPriority.Background, new Action(() => frame.Continue = false));
            Dispatcher.PushFrame(frame);
            Thread.Sleep(20);
        }
    }

    private static async Task<PhienLamViec> DungDuLieuMauAsync()
    {
        var file = Path.Combine(Path.GetTempPath(), $"cdnt-chup-{Guid.NewGuid():N}.db");
        var cauTruc = DichVuKhoiTao.DocCauTruc(Path.Combine(AppContext.BaseDirectory, "cau-truc-don-vi.json"));
        var nut = new CauHinhNut { MaMay = "TD1-MAY01", DonViId = cauTruc.Id };
        var homNay = DateOnly.FromDateTime(DateTime.Today);
        var rnd = new Random(7);

        await using (var db = await TaoCsdl.MoVaCapNhatAsync(file, nut.MaMay))
        {
            await DichVuKhoiTao.NapCauTrucAsync(db, cauTruc);
            await DichVuKhoiTao.TaoCheDoMacDinhAsync(db, cauTruc.Id);
            await DichVuKhoiTao.TaoQuanTriDauTienAsync(db, cauTruc.Id, "Doimatkhau@1");

            string[] ho = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi"];
            string[] dem = ["Văn", "Đức", "Minh", "Quang", "Hữu", "Thành"];
            string[] ten = ["An", "Bình", "Cường", "Dũng", "Hải", "Hùng", "Long", "Nam", "Phong", "Sơn", "Tuấn", "Việt"];
            foreach (var dd in cauTruc.CapDuoi)
            foreach (var b in dd.CapDuoi)
            {
                var soLuong = rnd.Next(26, 33);
                for (var i = 0; i < soLuong; i++)
                {
                    var qn = new QuanNhan
                    {
                        HoTen = $"{ho[rnd.Next(ho.Length)]} {dem[rnd.Next(dem.Length)]} {ten[rnd.Next(ten.Length)]}",
                        CapBac = i == 0 ? CapBac.ThieuUy : (CapBac)rnd.Next(1, 5),
                        ChucVu = i == 0 ? "Trung đội trưởng" : i < 4 ? "Tiểu đội trưởng" : "Chiến sĩ",
                        DoiTuong = i == 0 ? DoiTuongQuanNhan.SiQuan : DoiTuongQuanNhan.HaSiQuanBinhSi,
                        DonViId = b.Id, DonViSoHuuId = b.Id, NgayVeDonVi = homNay.AddDays(-rnd.Next(30, 400)),
                    };
                    db.QuanNhans.Add(qn);
                    if (rnd.NextDouble() < 0.09)
                        db.VangMats.Add(new VangMat { QuanNhanId = qn.Id, DonViSoHuuId = b.Id, LyDo = (LyDoVangMat)rnd.Next(1, 7), TuNgay = homNay.AddDays(-1) });
                }
            }
            await db.SaveChangesAsync();

            var cheDos = await db.CheDoMaus.ToListAsync();
            foreach (var dd in cauTruc.CapDuoi)
                for (var d = 0; d < 3; d++)
                    foreach (var c in cheDos.Where(c => c.ApDungVaoNgay(homNay.AddDays(-d))).Take(rnd.Next(5, 10)))
                        db.KetQuaCheDos.Add(new KetQuaCheDo
                        {
                            DonViId = dd.Id, DonViSoHuuId = dd.Id, CheDoMauId = c.Id, Ngay = homNay.AddDays(-d),
                            TrangThai = rnd.NextDouble() < 0.85 ? TrangThaiThucHien.HoanThanh : TrangThaiThucHien.ChuaHoanThanh,
                        });
            foreach (var c in cheDos.Where(c => c.ApDungVaoNgay(homNay)).Take(4))
                db.KetQuaCheDos.Add(new KetQuaCheDo { DonViId = cauTruc.Id, DonViSoHuuId = cauTruc.Id, CheDoMauId = c.Id, Ngay = homNay, TrangThai = TrangThaiThucHien.HoanThanh, QuanSoThamGia = 25, DaXacNhan = true });

            var nv1 = new NhiemVu { TieuDe = "Chuẩn bị kiểm tra điều lệnh quý IV", DonViGiaoId = cauTruc.Id, DonViSoHuuId = cauTruc.Id, DonViNhanId = cauTruc.CapDuoi[0].Id, HanHoanThanh = DateTime.Today.AddDays(2).AddHours(17), UuTien = MucDoUuTien.Cao, NguoiGiao = "Tiểu đoàn trưởng" };
            var nv2 = new NhiemVu { TieuDe = "Bảo dưỡng vũ khí, trang bị", DonViGiaoId = cauTruc.Id, DonViSoHuuId = cauTruc.Id, DonViNhanId = cauTruc.CapDuoi[1].Id, HanHoanThanh = DateTime.Today.AddDays(-1).AddHours(17), NguoiGiao = "Tiểu đoàn trưởng" };
            var nv3 = new NhiemVu { TieuDe = "Tổng vệ sinh doanh trại", DonViGiaoId = cauTruc.Id, DonViSoHuuId = cauTruc.Id, DonViNhanId = cauTruc.CapDuoi[2].Id, HanHoanThanh = DateTime.Today.AddDays(5).AddHours(11), NguoiGiao = "Tiểu đoàn trưởng" };
            db.NhiemVus.AddRange(nv1, nv2, nv3);
            db.TienDoNhiemVus.Add(new TienDoNhiemVu { NhiemVuId = nv1.Id, DonViId = nv1.DonViNhanId, DonViSoHuuId = nv1.DonViNhanId, TrangThai = TrangThaiNhiemVu.DangThucHien, PhanTramHoanThanh = 60, BaoCao = "Đã hoàn thành nội vụ, đang luyện tập đội ngũ" });
            db.TienDoNhiemVus.Add(new TienDoNhiemVu { NhiemVuId = nv3.Id, DonViId = nv3.DonViNhanId, DonViSoHuuId = nv3.DonViNhanId, TrangThai = TrangThaiNhiemVu.HoanThanh, PhanTramHoanThanh = 100, BaoCao = "Hoàn thành" });
            await db.SaveChangesAsync();
        }

        var phien = new PhienLamViec(file, nut, new CauHinhNhacViec());
        await using (var db = phien.TaoDb())
        {
            phien.Cay = await DichVuKhoiTao.TaiCayDonViAsync(db);
            phien.NguoiDung = await db.NguoiDungs.FirstAsync();
            phien.NguoiDung.HoTen = "Đại úy Nguyễn Văn A";
            phien.NguoiDung.VaiTro = VaiTro.ChiHuy;
        }
        return phien;
    }
}
