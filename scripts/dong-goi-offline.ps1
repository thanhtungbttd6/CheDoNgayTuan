# Đóng gói bản cài đặt chạy offline cho máy Windows x64 KHÔNG cần cài .NET (self-contained).
# Kết quả: publish/CheDoNgayTuan-win-x64/  → chép bằng USB sang máy trong mạng nội bộ.
param([string]$Runtime = "win-x64")
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$dich = "publish/CheDoNgayTuan-$Runtime"
dotnet publish src/CheDoNgayTuan.App/CheDoNgayTuan.App.csproj -c Release -r $Runtime --self-contained true `
    -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -o $dich
Write-Host "Đã đóng gói vào $dich"
Write-Host "Nhớ: tạo appsettings.Local.json riêng cho từng máy (mã máy, đơn vị, khoá, địa chỉ cấp trên)."
