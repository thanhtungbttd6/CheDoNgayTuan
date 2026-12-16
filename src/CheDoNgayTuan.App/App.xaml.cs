using System.IO;
using System.Windows;
using CheDoNgayTuan.Core.Services;
using CheDoNgayTuan.Data;
using CheDoNgayTuan.Data.DichVu;
using CheDoNgayTuan.Sync;
using CheDoNgayTuan.App.Views;
using Microsoft.Extensions.Configuration;

namespace CheDoNgayTuan.App;

public partial class App : Application
{
    /// <summary>Hiển thị ngày giờ, số theo kiểu Việt Nam (dd/MM/yyyy) trên mọi điều khiển.</summary>
    static App()
    {
        var vi = new System.Globalization.CultureInfo("vi-VN");
        System.Globalization.CultureInfo.DefaultThreadCurrentCulture = vi;
        System.Globalization.CultureInfo.DefaultThreadCurrentUICulture = vi;
        System.Globalization.CultureInfo.CurrentCulture = vi;
        System.Globalization.CultureInfo.CurrentUICulture = vi;
        FrameworkElement.LanguageProperty.OverrideMetadata(typeof(FrameworkElement),
            new FrameworkPropertyMetadata(System.Windows.Markup.XmlLanguage.GetLanguage(vi.IetfLanguageTag)));
    }

    private DichVuDongBoNen? _dongBo;

    protected override async void OnStartup(StartupEventArgs e)
    {
        base.OnStartup(e);
        try
        {
            var goc = AppContext.BaseDirectory;
            var cfg = new ConfigurationBuilder()
                .SetBasePath(goc)
                .AddJsonFile("appsettings.json", optional: false)
                .AddJsonFile("appsettings.Local.json", optional: true) // cấu hình riêng từng máy, không đưa lên git
                .Build();

            var nut = cfg.GetSection("Nut").Get<CauHinhNut>() ?? new CauHinhNut();
            var nhacViec = cfg.GetSection("NhacViec").Get<CauHinhNhacViec>() ?? new CauHinhNhacViec();
            var thuMuc = Path.GetFullPath(Path.Combine(goc, cfg["DuLieu:ThuMuc"] ?? "data"));
            var duongDanCsdl = Path.Combine(thuMuc, "chedongaytuan.db");

            await using (var db = await TaoCsdl.MoVaCapNhatAsync(duongDanCsdl, nut.MaMay))
            {
                var fileCauTruc = Path.Combine(goc, cfg["DuLieu:FileCauTruc"] ?? "cau-truc-don-vi.json");
                if (File.Exists(fileCauTruc))
                {
                    var cauTruc = DichVuKhoiTao.DocCauTruc(fileCauTruc);
                    await DichVuKhoiTao.NapCauTrucAsync(db, cauTruc);
                    if (cauTruc.Id == nut.DonViId)
                        await DichVuKhoiTao.TaoCheDoMacDinhAsync(db, nut.DonViId);
                }
                await DichVuKhoiTao.TaoQuanTriDauTienAsync(db, nut.DonViId, cfg["DuLieu:MatKhauQuanTriBanDau"] ?? "Doimatkhau@1");
            }

            var phien = new PhienLamViec(duongDanCsdl, nut, nhacViec);
            await using (var db = phien.TaoDb())
                phien.Cay = await DichVuKhoiTao.TaiCayDonViAsync(db);
            if (phien.DonViMinh is null)
            {
                MessageBox.Show("Đơn vị của máy (Nut:DonViId) không có trong cấu trúc đơn vị. Kiểm tra appsettings.json và file cấu trúc.",
                    "Cấu hình chưa đúng", MessageBoxButton.OK, MessageBoxImage.Error);
                Shutdown(1);
                return;
            }

            var dangNhap = new DangNhapWindow(phien);
            if (dangNhap.ShowDialog() != true) { Shutdown(0); return; }

            _dongBo = new DichVuDongBoNen(phien);
            await _dongBo.KhoiDongAsync();

            var main = new MainWindow(phien, _dongBo);
            MainWindow = main;
            main.Closed += (_, _) => Shutdown(0);
            main.Show();
        }
        catch (Exception ex)
        {
            MessageBox.Show(ex.ToString(), "Lỗi khởi động", MessageBoxButton.OK, MessageBoxImage.Error);
            Shutdown(1);
        }
    }

    protected override async void OnExit(ExitEventArgs e)
    {
        if (_dongBo is not null) await _dongBo.DisposeAsync();
        base.OnExit(e);
    }
}
