# Build + chạy test toàn bộ giải pháp.
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
dotnet build CheDoNgayTuan.sln -c Debug
dotnet test CheDoNgayTuan.sln -c Debug --no-build
