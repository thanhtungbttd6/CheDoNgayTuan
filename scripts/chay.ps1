# Chạy phần mềm từ mã nguồn trên Windows (lần đầu tự tạo môi trường ảo).
#   ./scripts/chay.ps1             -> chạy bình thường
#   ./scripts/chay.ps1 -DuLieuMau  -> nạp dữ liệu mẫu (tên giả) nếu CSDL trống
param([switch]$DuLieuMau)
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
if (-not (Test-Path ".venv")) {
    py -3 -m venv .venv
    .\.venv\Scripts\pip install -r requirements-dev.txt
}
$thamSo = @()
if ($DuLieuMau) { $thamSo += "--du-lieu-mau" }
.\.venv\Scripts\python -m chedongaytuan @thamSo
