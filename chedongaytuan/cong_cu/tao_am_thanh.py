"""Tạo các tệp âm thanh giao diện (tự tổng hợp, không dùng bản ghi của người khác).

    python -m chedongaytuan.cong_cu.tao_am_thanh
"""

from __future__ import annotations

import math
import wave
from array import array

from chedongaytuan.cau_hinh import thu_muc_tai_nguyen

TAN_SO = 44100
CHUONG = ((1, 1.0, 1.0), (2, 0.35, 0.6), (3, 0.16, 0.4), (4.2, 0.08, 0.22))  # (bội âm, độ to, độ ngân)
GO = ((1, 1.0, 1.0), (3.9, 0.28, 0.3), (9.2, 0.07, 0.12))                     # tiếng gỗ, tắt nhanh

G3, C4, E4, G4, A4, C5, D5, E5, G5, A5, C6, E6, G6 = (
    196.0, 261.63, 329.63, 392.0, 440.0, 523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1318.5, 1568.0)


def not_nhac(tan_so: float, dai: float, ngan: float, to: float = 1.0, mau=CHUONG) -> list[float]:
    ra = []
    for i in range(int(TAN_SO * dai)):
        t = i / TAN_SO
        bien = min(t / 0.004, 1.0) * min((dai - t) / 0.03, 1.0) * to
        ra.append(bien * sum(a * math.exp(-t / (ngan * n)) * math.sin(2 * math.pi * tan_so * b * t) for b, a, n in mau))
    return ra


def tron(*phan: tuple[float, list[float]], vang: float = 0.0) -> list[float]:
    """Trộn các nốt theo thời điểm bắt đầu; ``vang``: độ vang nhẹ của căn phòng."""
    duoi = 0.35 if vang else 0.0
    ra = [0.0] * int(TAN_SO * (max(d + len(x) / TAN_SO for d, x in phan) + duoi) + 1)
    for d, x in phan:
        goc = int(TAN_SO * d)
        for i, v in enumerate(x):
            ra[goc + i] += v
    if vang:
        kho = list(ra)
        for tre, he_so in ((0.053, 0.6), (0.097, 0.4), (0.151, 0.28), (0.233, 0.16)):
            n = int(TAN_SO * tre)
            for i in range(n, len(ra)):
                ra[i] += kho[i - n] * he_so * vang
    return ra


AM_THANH = {  # tên: (hàm tạo, độ to 0–1)
    "chao_mung": (lambda: tron(
        *((i * 0.12, not_nhac(f, 1.3, 0.42)) for i, f in enumerate((C5, E5, G5, C6))),
        (0.50, not_nhac(E6, 1.5, 0.5, 0.75)), (0.50, not_nhac(C4, 1.6, 0.8, 0.45)),
        (0.50, not_nhac(G4, 1.6, 0.8, 0.35)), vang=0.5), 0.42),
    "bam": (lambda: not_nhac(1050, 0.06, 0.014, mau=GO), 0.16),
    "chuyen_muc": (lambda: tron((0, not_nhac(G5, 0.12, 0.03, mau=GO)), (0.045, not_nhac(C6, 0.14, 0.035, mau=GO))), 0.18),
    "mo": (lambda: tron((0, not_nhac(G5, 0.22, 0.06, 0.8)), (0.06, not_nhac(C6, 0.32, 0.09)), vang=0.25), 0.22),
    "thanh_cong": (lambda: tron((0, not_nhac(G5, 0.4, 0.13)), (0.09, not_nhac(C6, 0.4, 0.15)),
                                (0.18, not_nhac(E6, 0.8, 0.26)), vang=0.4), 0.34),
    "chot": (lambda: tron((0, not_nhac(C5, 0.5, 0.18)), (0.11, not_nhac(E5, 0.5, 0.18)), (0.22, not_nhac(G5, 0.5, 0.2)),
                          (0.36, not_nhac(C6, 1.2, 0.4)), (0.36, not_nhac(G6, 1.0, 0.3, 0.4)),
                          (0.36, not_nhac(C4, 1.2, 0.5, 0.5)), vang=0.5), 0.42),
    "thong_tin": (lambda: tron((0, not_nhac(A5, 0.5, 0.16)), (0.1, not_nhac(E6, 0.6, 0.18, 0.5)), vang=0.3), 0.28),
    "hoi": (lambda: tron((0, not_nhac(E5, 0.3, 0.11)), (0.13, not_nhac(A5, 0.6, 0.2)), vang=0.3), 0.3),
    "canh_bao": (lambda: tron((0, not_nhac(A5, 0.25, 0.09)), (0.15, not_nhac(A5, 0.25, 0.09)),
                              (0.30, not_nhac(D5, 0.6, 0.2)), vang=0.25), 0.36),
    "loi": (lambda: tron((0, not_nhac(E4, 0.35, 0.13)), (0.15, not_nhac(G3 * 1.189, 0.6, 0.2)), vang=0.2), 0.42),
    "xoa": (lambda: tron((0, not_nhac(E5, 0.18, 0.06, mau=GO)), (0.07, not_nhac(A4, 0.3, 0.09, mau=GO))), 0.3),
}


def main() -> int:
    ra = thu_muc_tai_nguyen() / "am_thanh"
    ra.mkdir(exist_ok=True)
    for ten, (tao, to) in AM_THANH.items():
        mau = tao()
        dinh = max(map(abs, mau))
        so = array("h", (round(v / dinh * to * 32767) for v in mau))
        with wave.open(str(ra / f"{ten}.wav"), "wb") as tep:
            tep.setparams((1, 2, TAN_SO, len(so), "NONE", ""))
            tep.writeframes(so.tobytes())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
