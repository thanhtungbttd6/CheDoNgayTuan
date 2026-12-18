"""Điểm khởi động của bản demo đóng gói (.exe): lần đầu chạy tự nạp dữ liệu mẫu (tên giả).

Chạy thử không cần đóng gói:  python -m chedongaytuan.ban_demo
"""

import sys

from chedongaytuan.ung_dung import chay

if __name__ == "__main__":
    raise SystemExit(chay(["--du-lieu-mau", *sys.argv[1:]]))
