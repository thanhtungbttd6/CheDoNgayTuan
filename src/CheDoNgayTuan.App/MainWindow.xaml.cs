using System.Windows;
using System.Windows.Controls;
using CheDoNgayTuan.App.ViewModels;
using CheDoNgayTuan.App.Views;

namespace CheDoNgayTuan.App;

public partial class MainWindow : Window
{
    private readonly PhienLamViec _phien;
    private readonly DichVuDongBoNen _dongBo;

    public MainWindow(PhienLamViec phien, DichVuDongBoNen dongBo)
    {
        InitializeComponent();
        _phien = phien;
        _dongBo = dongBo;
        TxtTieuDe.Text = $"{phien.DonViMinh?.TenDonVi} ({HienThi.Chu(phien.DonViMinh!.Cap)})";
        TxtNguoiDung.Text = $"{phien.NguoiDung?.HoTen} – {HienThi.Chu(phien.NguoiDung!.VaiTro)}";
        TxtTrangThaiDongBo.Text = dongBo.TrangThai;
        dongBo.CoThongBao += tb => Dispatcher.Invoke(() => TxtTrangThaiDongBo.Text = tb);
        DsChucNang.SelectedIndex = 0;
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
