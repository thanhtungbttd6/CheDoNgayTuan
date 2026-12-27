"""Key bản quyền gắn với UUID của máy, kiểm tra được khi không có mạng.

Key là chữ ký Ed25519 (RFC 8032) trên UUID. Phần mềm chỉ mang khoá công khai nên kiểm tra được key nhưng không
tạo được key. Khoá bí mật nằm ở máy người cấp, xem ``chedongaytuan/cong_cu/cap_license.py``.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import re

_THONG_DIEP = "QuanLyCheDoNgayTuan license 1\n{}"  # không đổi: đổi là mọi key đã cấp hết hiệu lực
_UUID = re.compile(r"[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}")
DO_DAI_KEY = 103  # số ký tự của key, không kể dấu gạch


def chuan_uuid(chu: str) -> str:
    """UUID viết hoa đúng mẫu, hoặc chuỗi rỗng nếu không phải UUID."""
    chu = chu.strip().strip("{}").upper()
    return chu if _UUID.fullmatch(chu) else ""


def thong_diep(uuid: str) -> bytes:
    return _THONG_DIEP.format(chuan_uuid(uuid)).encode()


def viet_key(chu_ky: bytes) -> str:
    """Chữ ký viết bằng chữ cái và số, chia nhóm 6 ký tự cho dễ đối chiếu."""
    chu = base64.b32encode(chu_ky).decode().rstrip("=")
    return "-".join(chu[i:i + 6] for i in range(0, len(chu), 6))


def doc_key(chu: str) -> bytes | None:
    """Đọc key người dùng dán vào, bỏ qua dấu gạch, dấu cách và xuống dòng."""
    chu = re.sub(r"[^A-Z2-7]", "", chu.upper())
    if len(chu) != DO_DAI_KEY:
        return None
    try:
        return base64.b32decode(chu + "=")
    except binascii.Error:
        return None


def hop_le(key: str, uuid: str, khoa_cong_khai: bytes) -> bool:
    chu_ky = doc_key(key)
    if chu_ky is None or not chuan_uuid(uuid) or len(khoa_cong_khai) != 32:
        return False
    return kiem_tra_chu_ky(khoa_cong_khai, thong_diep(uuid), chu_ky)


# --- Ed25519, viết theo mã tham khảo trong RFC 8032 ---

P = 2**255 - 19
BAC = 2**252 + 27742317777372353535851937790883648493
_D = -121665 * pow(121666, P - 2, P) % P
_ROOT = pow(2, (P - 1) // 4, P)

Diem = tuple[int, int, int, int]  # tọa độ mở rộng (X, Y, Z, T)


def so_bam(du_lieu: bytes) -> int:
    return int.from_bytes(hashlib.sha512(du_lieu).digest(), "little") % BAC


def _cong(p: Diem, q: Diem) -> Diem:
    a = (p[1] - p[0]) * (q[1] - q[0]) % P
    b = (p[1] + p[0]) * (q[1] + q[0]) % P
    c = 2 * p[3] * q[3] * _D % P
    d = 2 * p[2] * q[2] % P
    e, f, g, h = b - a, d - c, d + c, b + a
    return e * f % P, g * h % P, f * g % P, e * h % P


def nhan_diem(number: int, point: Diem) -> Diem:
    kq = (0, 1, 1, 0)
    while number:
        if number & 1:
            kq = _cong(kq, point)
        point = _cong(point, point)
        number >>= 1
    return kq


def _tim_x(y: int, sign: int) -> int | None:
    if y >= P:
        return None
    square = (y * y - 1) * pow(_D * y * y + 1, P - 2, P) % P
    if square == 0:
        return None if sign else 0
    x = pow(square, (P + 3) // 8, P)
    if (x * x - square) % P:
        x = x * _ROOT % P
    if (x * x - square) % P:
        return None
    return P - x if x & 1 != sign else x


_GOC_Y = 4 * pow(5, P - 2, P) % P
_GOC_X = _tim_x(_GOC_Y, 0)
GOC: Diem = (_GOC_X, _GOC_Y, 1, _GOC_X * _GOC_Y % P)


def nen(point: Diem) -> bytes:
    inverse = pow(point[2], P - 2, P)
    x, y = point[0] * inverse % P, point[1] * inverse % P
    return (y | (x & 1) << 255).to_bytes(32, "little")


def _giai_nen(du_lieu: bytes) -> Diem | None:
    number = int.from_bytes(du_lieu, "little")
    y = number & ((1 << 255) - 1)
    x = _tim_x(y, number >> 255)
    return None if x is None else (x, y, 1, x * y % P)


def kiem_tra_chu_ky(khoa_cong_khai: bytes, noi_dung: bytes, chu_ky: bytes) -> bool:
    public, nonce = _giai_nen(khoa_cong_khai), _giai_nen(chu_ky[:32])
    number = int.from_bytes(chu_ky[32:], "little")
    if public is None or nonce is None or number >= BAC:
        return False
    challenge = so_bam(chu_ky[:32] + khoa_cong_khai + noi_dung)
    left = nhan_diem(number, GOC)
    right = _cong(nonce, nhan_diem(challenge, public))
    return nen(left) == nen(right)
