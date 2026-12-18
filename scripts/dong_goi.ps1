# Đóng gói thành thư mục chạy được (không cần cài Python) để chép USB sang máy offline.
# Chạy trên máy Windows có mạng để tải gói một lần; kết quả nằm trong dist\CheDoNgayTuan.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
if (-not (Test-Path ".venv")) { py -3 -m venv .venv }
.\.venv\Scripts\pip install -r requirements-dev.txt
.\.venv\Scripts\pyinstaller --noconfirm --clean --windowed `
    --name CheDoNgayTuan `
    --add-data "chedongaytuan\tai_nguyen;chedongaytuan\tai_nguyen" `
    --exclude-module PySide6.QtNetwork --exclude-module PySide6.QtWebEngineCore `
    --exclude-module PySide6.QtWebEngineWidgets --exclude-module PySide6.QtQml --exclude-module PySide6.QtQuick `
    chedongaytuan\__main__.py
Write-Host "Xong: dist\CheDoNgayTuan\CheDoNgayTuan.exe (dữ liệu sẽ nằm ở dist\CheDoNgayTuan\du-lieu)"
