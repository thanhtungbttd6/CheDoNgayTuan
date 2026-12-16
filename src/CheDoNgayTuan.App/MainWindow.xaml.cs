using System.Globalization;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Threading;
using CheDoNgayTuan.App.ViewModels;
using CheDoNgayTuan.App.Views;

namespace CheDoNgayTuan.App;

public partial class MainWindow : Window
{
    private static readonly CultureInfo TiengViet = new("vi-VN");
    private readonly PhienLamViec _phien;
    private readonly DichVuDongBoNen _dongBo;
    private readonly DispatcherTimer _dongHo = new() { Interval = TimeSpan.FromSeconds(1) };

    public MainWindow(PhienLamViec phien, DichVuDongBoNen dongBo)
    {
        InitializeComponent();
        _phien = phien;
        _dongBo = dongBo;
        TxtTieuDe.Text = phien.DonViMinh?.TenDonVi ?? "";
        TxtCapDonVi.Text = $"Cấp {HienThi.Chu(phien.DonViMinh!.Cap).ToLower(TiengViet)} · Máy {phien.Nut.MaMay}";
        TxtNguoiDung.Text = phien.NguoiDung?.HoTen ?? "";
        TxtVaiTro.Text = HienThi.Chu(phien.NguoiDung!.VaiTro);
        TxtTrangThaiDongBo.Text = dongBo.TrangThai;
        TxtTrangThaiDongBo.ToolTip = dongBo.TrangThai;
        dongBo.CoThongBao += tb => Dispatcher.Invoke(() => { TxtTrangThaiDongBo.Text = tb; TxtTrangThaiDongBo.ToolTip = tb; });

        CapNhatDongHo();
        _dongHo.Tick += (_, _) => CapNhatDongHo();
        _dongHo.Start();
        Closed += (_, _) => _dongHo.Stop();

        DsChucNang.SelectedIndex = 0;
    }

    private void CapNhatDongHo()
    {
        var bayGio = DateTime.Now;
        TxtGio.Text = bayGio.ToString("HH:mm:ss", TiengViet);
        TxtNgay.Text = bayGio.ToString("dddd, dd/MM/yyyy", TiengViet);
    }

    private void DsChucNang_SelectionChanged(object sender, SelectionChangedEventArgs e)
    {
        if (DsChucNang.SelectedItem is not ListBoxItem { Tag: string ma }) return;
        NoiDung.Content = ma switch
        {
            "TongQuan" => new TongQuanView { DataContext = new TongQuanViewModel(_phien) },
            "QuanNhan" => new QuanNhanView { DataContext = new QuanNhanViewModel(_phien) },
            "CheDo" => new CheDoView { DataContext = new CheDoViewModel(_phien) },
            "NhiemVu" => new NhiemVuView { DataContext = new NhiemVuViewModel(_phien) },
            "DongBo" => new DongBoView { DataContext = new DongBoViewModel(_phien, _dongBo) },
            _ => null,
        };
    }
}
