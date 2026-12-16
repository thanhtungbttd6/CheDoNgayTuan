using CommunityToolkit.Mvvm.ComponentModel;

namespace CheDoNgayTuan.App.ViewModels;

public abstract partial class ViewModelCoBan(PhienLamViec phien) : ObservableObject
{
    protected PhienLamViec Phien { get; } = phien;

    [ObservableProperty] private string _thongBao = "";

    /// <summary>Chạy một thao tác, bắt lỗi nghiệp vụ và hiển thị lên dòng thông báo thay vì làm sập ứng dụng.</summary>
    protected async Task ChayAsync(Func<Task> thaoTac)
    {
        try
        {
            ThongBao = "";
            await thaoTac();
        }
        catch (Exception ex) when (ex is InvalidOperationException or ArgumentException or UnauthorizedAccessException)
        {
            ThongBao = ex.Message;
        }
    }

    protected void YeuCauQuyen(bool coQuyen, string viec)
    {
        if (!coQuyen) throw new UnauthorizedAccessException($"Tài khoản không có quyền {viec}.");
    }
}
