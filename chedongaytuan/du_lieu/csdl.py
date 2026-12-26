"""Cơ sở dữ liệu SQLite cục bộ (thư viện chuẩn ``sqlite3``). Một file duy nhất, không máy chủ."""

from __future__ import annotations

import sqlite3
from pathlib import Path

PHIEN_BAN_LUOC_DO = 5

LUOC_DO = """
CREATE TABLE IF NOT EXISTS thong_tin (
    khoa TEXT PRIMARY KEY,
    gia_tri TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS don_vi (
    id INTEGER PRIMARY KEY,
    ten TEXT NOT NULL,
    ky_hieu TEXT NOT NULL,
    cap TEXT NOT NULL,                -- dai_doi | ban_chi_huy | trung_doi | tieu_doi
    cha_id INTEGER REFERENCES don_vi(id),
    thu_tu INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS quan_nhan (
    id INTEGER PRIMARY KEY,
    ho_ten TEXT NOT NULL,
    cap_bac TEXT NOT NULL,
    chuc_vu TEXT NOT NULL DEFAULT '',
    doi_tuong TEXT NOT NULL,
    don_vi_id INTEGER NOT NULL REFERENCES don_vi(id),
    tieu_doi TEXT,                    -- tiểu đội trong trung đội: a1, a2, a3 (có thể trống)
    ngay_sinh TEXT,
    ngay_nhap_ngu TEXT,
    que_quan TEXT,
    dang_vien INTEGER NOT NULL DEFAULT 0,
    trang_thai TEXT NOT NULL DEFAULT 'dang_cong_tac',
    ghi_chu TEXT,
    tao_luc TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
CREATE INDEX IF NOT EXISTS ix_quan_nhan_don_vi ON quan_nhan(don_vi_id);

CREATE TABLE IF NOT EXISTS vang_mat (
    id INTEGER PRIMARY KEY,
    quan_nhan_id INTEGER NOT NULL REFERENCES quan_nhan(id),
    ly_do TEXT NOT NULL,
    tu_ngay TEXT NOT NULL,
    den_ngay TEXT,                    -- NULL = chưa xác định ngày về
    ghi_chu TEXT
);
CREATE INDEX IF NOT EXISTS ix_vang_mat_ngay ON vang_mat(tu_ngay, den_ngay);

CREATE TABLE IF NOT EXISTS che_do (
    id INTEGER PRIMARY KEY,
    ma TEXT NOT NULL UNIQUE,
    ten TEXT NOT NULL,
    loai TEXT NOT NULL,               -- ngay | tuan
    thu INTEGER,                      -- chế độ tuần: 0 = Thứ Hai
    thu_tu INTEGER NOT NULL,
    mo_ta TEXT NOT NULL DEFAULT '',
    ap_dung INTEGER NOT NULL DEFAULT 1,          -- 0 = đã bỏ khỏi danh mục (giữ kết quả cũ)
    dai_doi_thuc_hien INTEGER NOT NULL DEFAULT 1, -- 0 = vẫn liệt kê nhưng đại đội không thực hiện
    chu_thich TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS khung_gio (
    id INTEGER PRIMARY KEY,
    che_do_id INTEGER NOT NULL REFERENCES che_do(id) ON DELETE CASCADE,
    bat_dau TEXT NOT NULL,
    ket_thuc TEXT NOT NULL,
    ghi_chu TEXT NOT NULL DEFAULT '',
    mua TEXT NOT NULL DEFAULT 'chung' -- nong | lanh | chung
);

-- Kết quả từng chế độ × đơn vị của bản trước lược đồ 5: chỉ giữ dữ liệu cũ, phần mềm không ghi thêm.
CREATE TABLE IF NOT EXISTS ket_qua_che_do (
    id INTEGER PRIMARY KEY,
    ngay TEXT NOT NULL,
    che_do_id INTEGER NOT NULL REFERENCES che_do(id),
    don_vi_id INTEGER NOT NULL REFERENCES don_vi(id),
    trang_thai TEXT NOT NULL DEFAULT 'chua_cap_nhat',
    quan_so_tham_gia INTEGER,
    noi_dung_khac_phuc TEXT,
    ghi_chu TEXT,
    nguoi_cap_nhat TEXT,
    cap_nhat_luc TEXT,
    UNIQUE (ngay, che_do_id, don_vi_id)
);

-- Chốt quân số theo ngày: mỗi ngày một bản, lưu nguyên số liệu lúc chốt (JSON) để tra cứu về sau.
CREATE TABLE IF NOT EXISTS chot_quan_so (
    ngay TEXT PRIMARY KEY,
    tong INTEGER NOT NULL,
    co_mat INTEGER NOT NULL,
    vang INTEGER NOT NULL,
    chi_tiet TEXT NOT NULL,           -- JSON: từng đơn vị + danh sách vắng
    nguoi_chot TEXT NOT NULL DEFAULT '',
    chot_luc TEXT NOT NULL
);

-- Nhận xét chung về duy trì chế độ, mỗi ngày một bản cho cả đại đội.
CREATE TABLE IF NOT EXISTS nhan_xet_che_do (
    ngay TEXT PRIMARY KEY,
    danh_gia TEXT NOT NULL,           -- tot | co_ton_tai | rỗng (chưa chọn)
    noi_dung TEXT NOT NULL DEFAULT '',
    nguoi_cap_nhat TEXT NOT NULL DEFAULT '',
    cap_nhat_luc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS nguoi_dung (
    ten_dang_nhap TEXT PRIMARY KEY,
    ho_ten TEXT NOT NULL,
    cap_bac TEXT NOT NULL DEFAULT '',
    chuc_vu TEXT NOT NULL DEFAULT '',
    mat_khau_bam TEXT NOT NULL,
    muoi TEXT NOT NULL
);
"""


def mo(duong_dan: Path | str) -> sqlite3.Connection:
    """Mở (và khởi tạo nếu cần) CSDL."""
    ket_noi = sqlite3.connect(str(duong_dan))
    ket_noi.row_factory = sqlite3.Row
    ket_noi.execute("PRAGMA foreign_keys = ON")
    ket_noi.execute("PRAGMA journal_mode = WAL")
    ket_noi.executescript(LUOC_DO)
    _nang_cap(ket_noi)
    ket_noi.execute(
        "INSERT INTO thong_tin(khoa, gia_tri) VALUES ('phien_ban_luoc_do', ?) "
        "ON CONFLICT(khoa) DO UPDATE SET gia_tri = excluded.gia_tri",
        (str(PHIEN_BAN_LUOC_DO),),
    )
    ket_noi.commit()
    return ket_noi


def _nang_cap(ket_noi: sqlite3.Connection) -> None:
    """Nâng cấp CSDL tạo bởi phiên bản cũ, giữ nguyên dữ liệu."""
    cot = {h[1] for h in ket_noi.execute("PRAGMA table_info(quan_nhan)")}
    if "tieu_doi" not in cot:  # lược đồ 1 → 2
        ket_noi.execute("ALTER TABLE quan_nhan ADD COLUMN tieu_doi TEXT")
    # lược đồ 2 → 3: bảng chot_quan_so được tạo bởi LUOC_DO (CREATE TABLE IF NOT EXISTS)
    # lược đồ 4 → 5: bảng nhan_xet_che_do cũng do LUOC_DO tạo; kết quả từng chế độ đã ghi vẫn giữ nguyên
    cot_cd = {h[1] for h in ket_noi.execute("PRAGMA table_info(che_do)")}
    if "dai_doi_thuc_hien" not in cot_cd:  # lược đồ 3 → 4: thời gian biểu 2 mùa, chế độ đại đội không thực hiện
        ket_noi.execute("ALTER TABLE che_do ADD COLUMN dai_doi_thuc_hien INTEGER NOT NULL DEFAULT 1")
        ket_noi.execute("ALTER TABLE che_do ADD COLUMN chu_thich TEXT NOT NULL DEFAULT ''")
        ket_noi.execute("ALTER TABLE khung_gio ADD COLUMN mua TEXT NOT NULL DEFAULT 'chung'")
        if ket_noi.execute("SELECT 1 FROM che_do").fetchone():
            # Kho sẽ thay danh mục chế độ cũ bằng danh mục mới theo công văn (giữ kết quả đã ghi).
            ket_noi.execute("INSERT OR REPLACE INTO thong_tin(khoa, gia_tri) VALUES ('can_cap_nhat_che_do', '1')")
