# Giả lập mạng LAN 3 cấp (Tiểu đoàn - Đại đội - Trung đội) trên một máy, không cần mạng thật.
# Thêm -GiuMayChu để giữ các máy chủ chạy và nối thử ứng dụng WPF vào.
param([switch]$GiuMayChu)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$thamSo = @("--thu-muc", "sim-data")
if ($GiuMayChu) { $thamSo += "--giu-may-chu" }
dotnet run --project tools/CheDoNgayTuan.LanSimulator -- @thamSo
