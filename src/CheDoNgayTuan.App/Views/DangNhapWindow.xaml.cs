using System.Windows;
using CheDoNgayTuan.Data.DichVu;

namespace CheDoNgayTuan.App.Views;

public partial class DangNhapWindow : Window
{
    private readonly PhienLamViec _phien;

    public DangNhapWindow(PhienLamViec phien)
    {
        InitializeComponent();
        _phien = phien;
        TxtDonVi.Text = $"Đơn vị: {phien.DonViMinh?.TenDonVi} – Máy: {phien.Nut.MaMay}";
        Loaded += (_, _) => TxtTen.Focus();
    }

    private async void DangNhap_Click(object sender, RoutedEventArgs e)
    {
        TxtLoi.Text = "";
        await using var db = _phien.TaoDb();
        var nd = await DichVuXacThuc.DangNhapAsync(db, TxtTen.Text.Trim(), TxtMatKhau.Password);
        if (nd is null) { TxtLoi.Text = "Sai tên đăng nhập hoặc mật khẩu."; return; }

        _phien.NguoiDung = nd;
        if (nd.PhaiDoiMatKhau)
        {
            KhungDangNhap.Visibility = Visibility.Collapsed;
            KhungDoiMatKhau.Visibility = Visibility.Visible;
            TxtMatKhauMoi.Focus();
            return;
        }
        DialogResult = true;
    }

    private async void DoiMatKhau_Click(object sender, RoutedEventArgs e)
    {
        TxtLoi.Text = "";
        if (TxtMatKhauMoi.Password != TxtMatKhauMoi2.Password) { TxtLoi.Text = "Hai lần nhập không khớp."; return; }
        try
        {
            await using var db = _phien.TaoDb();
            await DichVuXacThuc.DoiMatKhauAsync(db, _phien.NguoiDung!.Id, TxtMatKhauMoi.Password);
            DialogResult = true;
        }
        catch (ArgumentException ex)
        {
            TxtLoi.Text = ex.Message;
        }
    }
}
