#!/usr/bin/env bash
# Giả lập mạng LAN 3 cấp trên Linux/macOS (chỉ phần lõi + đồng bộ, không có giao diện WPF).
set -euo pipefail
cd "$(dirname "$0")/.."
dotnet run --project tools/CheDoNgayTuan.LanSimulator -- --thu-muc sim-data "$@"
