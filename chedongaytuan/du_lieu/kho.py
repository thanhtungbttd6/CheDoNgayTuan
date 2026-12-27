"""Kho dữ liệu: mọi truy vấn đọc / ghi CSDL đi qua lớp này. Giao diện không viết SQL trực tiếp."""

from __future__ import annotations

import json
import sqlite3
from datetime import date, datetime
from pathlib import Path

from chedongaytuan.du_lieu import csdl
from chedongaytuan.nghiep_vu import bao_mat, che_do_mac_dinh, danh_muc, thong_ke


def _dict(hang: sqlite3.Row | None) -> dict | None:
    return dict(hang) if hang is not None else None


class Kho:
    def __init__(self, duong_dan: Path | str):
        self.duong_dan = Path(duong_dan)
        self.db = csdl.mo(duong_dan)
        self.nguoi_dung: dict | None = None
        if self.doc("can_cap_nhat_che_do") == "1":
            self.khoi_tao_che_do_mac_dinh(cap_nhat=True)
            self.db.execute("DELETE FROM thong_tin WHERE khoa = 'can_cap_nhat_che_do'")
            self.db.commit()

    def dong(self) -> None:
        self.db.close()

    # ---------------------------------------------------------------- thông tin chung
    def doc(self, khoa: str, mac_dinh: str = "") -> str:
        hang = self.db.execute("SELECT gia_tri FROM thong_tin WHERE khoa = ?", (khoa,)).fetchone()
        return hang[0] if hang else mac_dinh

    def ghi(self, khoa: str, gia_tri: str) -> None:
        self.db.execute(
            "INSERT INTO thong_tin(khoa, gia_tri) VALUES (?, ?) "
            "ON CONFLICT(khoa) DO UPDATE SET gia_tri = excluded.gia_tri", (khoa, gia_tri))
        self.db.commit()

    @property
    def da_khoi_tao(self) -> bool:
        return self.db.execute("SELECT 1 FROM don_vi WHERE cap = 'dai_doi'").fetchone() is not None

    def khoi_tao(self, ten_dai_doi: str, ky_hieu: str, ten_cap_tren: str,
                 co_cau: list[tuple[str, str, str]] | None = None) -> None:
        """Tạo đại đội, các đơn vị trực thuộc (mặc định theo ``danh_muc.CO_CAU_MAC_DINH``) và danh mục chế độ."""
        co_cau = co_cau if co_cau is not None else danh_muc.CO_CAU_MAC_DINH
        with self.db:
            cur = self.db.execute(
                "INSERT INTO don_vi(ten, ky_hieu, cap, thu_tu) VALUES (?, ?, 'dai_doi', 0)", (ten_dai_doi, ky_hieu))
            dd = cur.lastrowid
            for thu_tu, (ten, kh, cap) in enumerate(co_cau):
                self.db.execute(
                    "INSERT INTO don_vi(ten, ky_hieu, cap, cha_id, thu_tu) VALUES (?, ?, ?, ?, ?)",
                    (ten, kh, cap, dd, thu_tu))
            self.db.execute(
                "INSERT INTO thong_tin(khoa, gia_tri) VALUES ('ten_cap_tren', ?) "
                "ON CONFLICT(khoa) DO UPDATE SET gia_tri = excluded.gia_tri", (ten_cap_tren,))
        self.khoi_tao_che_do_mac_dinh()
        if not self.doc("mua"):
            self.ghi("mua", che_do_mac_dinh.mua_theo_thang(date.today().month))

    # ---------------------------------------------------------------- đơn vị
    def dai_doi(self) -> dict:
        return _dict(self.db.execute("SELECT * FROM don_vi WHERE cap = 'dai_doi'").fetchone()) or {}

    def don_vi_con(self) -> list[dict]:
        """Ban chỉ huy + các trung đội, theo thứ tự hiển thị."""
        return [dict(h) for h in self.db.execute(
            "SELECT * FROM don_vi WHERE cap != 'dai_doi' ORDER BY thu_tu, id")]

    def sua_don_vi(self, don_vi_id: int, ten: str, ky_hieu: str) -> None:
        with self.db:
            self.db.execute("UPDATE don_vi SET ten = ?, ky_hieu = ? WHERE id = ?", (ten, ky_hieu, don_vi_id))

    def them_don_vi(self, cap: str = "trung_doi") -> int:
        """Thêm một trung đội / tiểu đội trực thuộc đại đội, đặt tên tạm để người dùng sửa."""
        dd = self.dai_doi()
        so = self.db.execute("SELECT COUNT(*) FROM don_vi WHERE cap = ?", (cap,)).fetchone()[0] + 1
        thu_tu = self.db.execute("SELECT COALESCE(MAX(thu_tu), 0) + 1 FROM don_vi").fetchone()[0]
        ten, kh = (f"Trung đội {so}", f"b{so}") if cap == "trung_doi" else (f"Tiểu đội {so}", f"a.{so}")
        with self.db:
            return self.db.execute(
                "INSERT INTO don_vi(ten, ky_hieu, cap, cha_id, thu_tu) VALUES (?, ?, ?, ?, ?)",
                (ten, kh, cap, dd["id"], thu_tu)).lastrowid

    # ---------------------------------------------------------------- chế độ
    def khoi_tao_che_do_mac_dinh(self, cap_nhat: bool = False) -> None:
        """Thêm các chế độ mặc định còn thiếu. ``cap_nhat=True``: ghi đè tên, mô tả, khung giờ 2 mùa của các chế độ
        có sẵn theo danh mục mặc định và ẩn các chế độ cũ đã bỏ (dùng khi nâng cấp; kết quả đã ghi được giữ)."""
        with self.db:
            for thu_tu, mau in enumerate(che_do_mac_dinh.TAT_CA, start=1):
                co = self.db.execute("SELECT id FROM che_do WHERE ma = ?", (mau.ma,)).fetchone()
                if co and not cap_nhat:
                    continue
                gia_tri = (mau.ten, mau.loai, mau.thu, thu_tu, mau.mo_ta, int(mau.dai_doi_thuc_hien), mau.chu_thich)
                if co:
                    cd = co[0]
                    self.db.execute(
                        "UPDATE che_do SET ten = ?, loai = ?, thu = ?, thu_tu = ?, mo_ta = ?, dai_doi_thuc_hien = ?, "
                        "chu_thich = ?, ap_dung = 1 WHERE id = ?", (*gia_tri, cd))
                    self.db.execute("DELETE FROM khung_gio WHERE che_do_id = ?", (cd,))
                else:
                    cd = self.db.execute(
                        "INSERT INTO che_do(ma, ten, loai, thu, thu_tu, mo_ta, dai_doi_thuc_hien, chu_thich) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (mau.ma, *gia_tri)).lastrowid
                self.db.executemany(
                    "INSERT INTO khung_gio(che_do_id, bat_dau, ket_thuc, ghi_chu, mua) VALUES (?, ?, ?, ?, ?)",
                    [(cd, k.bat_dau, k.ket_thuc, k.ghi_chu, k.mua) for k in mau.khung_gio])
            if cap_nhat:
                self.db.executemany("UPDATE che_do SET ap_dung = 0 WHERE ma = ?",
                                    [(ma,) for ma in che_do_mac_dinh.MA_DA_BO])

    # ---------------------------------------------------------------- mùa
    def mua_hien_tai(self) -> str:
        """"nong" | "lanh". Chưa đặt thì theo tháng hiện tại."""
        mua = self.doc("mua")
        return mua if mua in che_do_mac_dinh.MUA else che_do_mac_dinh.mua_theo_thang(date.today().month)

    def dat_mua(self, mua: str) -> None:
        if mua not in che_do_mac_dinh.MUA:
            raise ValueError(mua)
        self.ghi("mua", mua)

    def danh_sach_che_do(self, loai: str | None = None, chi_ap_dung: bool = True, mua: str | None = None) -> list[dict]:
        """Chế độ kèm khung giờ của ``mua`` (mặc định: mùa đang áp dụng; "tat_ca": mọi khung, có trường ``mua``)."""
        mua = mua or self.mua_hien_tai()
        sql = "SELECT * FROM che_do WHERE 1 = 1"
        tham_so: list = []
        if loai:
            sql += " AND loai = ?"
            tham_so.append(loai)
        if chi_ap_dung:
            sql += " AND ap_dung = 1"
        ds = [dict(h) for h in self.db.execute(sql + " ORDER BY thu_tu", tham_so)]
        for cd in ds:
            if mua == "tat_ca":
                hang = self.db.execute("SELECT * FROM khung_gio WHERE che_do_id = ? ORDER BY bat_dau", (cd["id"],))
            else:
                hang = self.db.execute("SELECT * FROM khung_gio WHERE che_do_id = ? AND mua IN (?, 'chung') "
                                       "ORDER BY bat_dau", (cd["id"], mua))
            cd["khung_gio"] = [dict(h) for h in hang]
        return ds

    def sua_che_do(self, che_do_id: int, ten: str, mo_ta: str, thu: int | None,
                   khung_gio: list[tuple[str, str, str]] | dict[str, list[tuple[str, str, str]]],
                   dai_doi_thuc_hien: bool | None = None, chu_thich: str | None = None) -> None:
        """``khung_gio``: danh sách (dùng chung cả hai mùa) hoặc {"nong": [...], "lanh": [...]}."""
        theo_mua = khung_gio if isinstance(khung_gio, dict) else {"chung": khung_gio}
        with self.db:
            self.db.execute("UPDATE che_do SET ten = ?, mo_ta = ?, thu = ? WHERE id = ?", (ten, mo_ta, thu, che_do_id))
            if dai_doi_thuc_hien is not None:
                self.db.execute("UPDATE che_do SET dai_doi_thuc_hien = ? WHERE id = ?",
                                (int(dai_doi_thuc_hien), che_do_id))
            if chu_thich is not None:
                self.db.execute("UPDATE che_do SET chu_thich = ? WHERE id = ?", (chu_thich, che_do_id))
            self.db.execute("DELETE FROM khung_gio WHERE che_do_id = ?", (che_do_id,))
            self.db.executemany(
                "INSERT INTO khung_gio(che_do_id, bat_dau, ket_thuc, ghi_chu, mua) VALUES (?, ?, ?, ?, ?)",
                [(che_do_id, *k, mua) for mua, ds in theo_mua.items() for k in ds])

    # ---------------------------------------------------------------- kết quả từng chế độ (dữ liệu của bản cũ)
    def ket_qua(self, tu_ngay: date, den_ngay: date | None = None) -> dict[tuple[str, int, int], dict]:
        """Khoá: (ngày ISO, che_do_id, don_vi_id)."""
        den_ngay = den_ngay or tu_ngay
        return {
            (h["ngay"], h["che_do_id"], h["don_vi_id"]): dict(h)
            for h in self.db.execute(
                "SELECT * FROM ket_qua_che_do WHERE ngay BETWEEN ? AND ?",
                (tu_ngay.isoformat(), den_ngay.isoformat()))
        }

    # ---------------------------------------------------------------- nhận xét chế độ trong ngày
    def luu_nhan_xet(self, ngay: date, danh_gia: str, noi_dung: str = "") -> None:
        """``danh_gia`` rỗng: mới ghi nội dung, chưa chọn Tốt / Có tồn tại. Cả hai rỗng thì xoá nhận xét của ngày."""
        if danh_gia and danh_gia not in danh_muc.DANH_GIA_CHE_DO:
            raise ValueError(danh_gia)
        with self.db:
            if not danh_gia and not noi_dung:
                self.db.execute("DELETE FROM nhan_xet_che_do WHERE ngay = ?", (ngay.isoformat(),))
                return
            self.db.execute(
                """INSERT INTO nhan_xet_che_do(ngay, danh_gia, noi_dung, nguoi_cap_nhat, cap_nhat_luc)
                   VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(ngay) DO UPDATE SET danh_gia = excluded.danh_gia, noi_dung = excluded.noi_dung,
                       nguoi_cap_nhat = excluded.nguoi_cap_nhat, cap_nhat_luc = excluded.cap_nhat_luc""",
                (ngay.isoformat(), danh_gia, noi_dung, (self.nguoi_dung or {}).get("ho_ten", ""),
                 datetime.now().isoformat(timespec="seconds")))

    def lay_nhan_xet(self, ngay: date) -> dict | None:
        return self.ds_nhan_xet(ngay, ngay).get(ngay.isoformat())

    def ds_nhan_xet(self, tu_ngay: date, den_ngay: date) -> dict[str, dict]:
        """Khoá: ngày ISO. Ngày chưa ghi thì không có trong kết quả."""
        return {h["ngay"]: dict(h) for h in self.db.execute(
            "SELECT * FROM nhan_xet_che_do WHERE ngay BETWEEN ? AND ? ORDER BY ngay",
            (tu_ngay.isoformat(), den_ngay.isoformat()))}

    # ---------------------------------------------------------------- quân nhân
    def danh_sach_quan_nhan(self, don_vi_id: int | None = None, tu_khoa: str = "",
                            ca_da_roi: bool = False) -> list[dict]:
        sql = ("SELECT q.*, d.ten AS ten_don_vi, d.ky_hieu AS ky_hieu_don_vi, d.thu_tu AS thu_tu_don_vi FROM quan_nhan q "
               "JOIN don_vi d ON d.id = q.don_vi_id WHERE 1 = 1")
        tham_so: list = []
        if don_vi_id:
            sql += " AND q.don_vi_id = ?"
            tham_so.append(don_vi_id)
        if not ca_da_roi:
            sql += " AND q.trang_thai = 'dang_cong_tac'"
        if tu_khoa:
            sql += " AND (q.ho_ten LIKE ? OR q.chuc_vu LIKE ?)"
            tham_so += [f"%{tu_khoa}%"] * 2
        return [dict(h) for h in self.db.execute(sql + " ORDER BY d.thu_tu, q.id", tham_so)]

    def lay_quan_nhan(self, qn_id: int) -> dict | None:
        return _dict(self.db.execute("SELECT * FROM quan_nhan WHERE id = ?", (qn_id,)).fetchone())

    _COT_QN = ("ho_ten", "cap_bac", "chuc_vu", "doi_tuong", "don_vi_id", "tieu_doi", "ngay_sinh",
               "ngay_nhap_ngu", "que_quan", "dang_vien", "trang_thai", "ghi_chu")

    def luu_quan_nhan(self, du_lieu: dict) -> int:
        gia_tri = [du_lieu.get(c) for c in self._COT_QN]
        with self.db:
            if du_lieu.get("id"):
                self.db.execute(
                    f"UPDATE quan_nhan SET {', '.join(c + ' = ?' for c in self._COT_QN)} WHERE id = ?",
                    (*gia_tri, du_lieu["id"]))
                return du_lieu["id"]
            return self.db.execute(
                f"INSERT INTO quan_nhan({', '.join(self._COT_QN)}) VALUES ({', '.join('?' * len(self._COT_QN))})",
                gia_tri).lastrowid

    # ---------------------------------------------------------------- vắng mặt
    def danh_sach_vang(self, ngay: date | None = None) -> list[dict]:
        sql = ("SELECT v.*, q.ho_ten, q.cap_bac, q.don_vi_id, q.tieu_doi, d.ky_hieu AS ky_hieu_don_vi FROM vang_mat v "
               "JOIN quan_nhan q ON q.id = v.quan_nhan_id JOIN don_vi d ON d.id = q.don_vi_id")
        tham_so: list = []
        if ngay:
            sql += " WHERE v.tu_ngay <= ? AND (v.den_ngay IS NULL OR v.den_ngay >= ?)"
            tham_so = [ngay.isoformat()] * 2
        return [dict(h) for h in self.db.execute(sql + " ORDER BY d.thu_tu, v.tu_ngay", tham_so)]

    def them_vang(self, quan_nhan_id: int, ly_do: str, tu_ngay: date, den_ngay: date | None, ghi_chu: str = "") -> int:
        with self.db:
            return self.db.execute(
                "INSERT INTO vang_mat(quan_nhan_id, ly_do, tu_ngay, den_ngay, ghi_chu) VALUES (?, ?, ?, ?, ?)",
                (quan_nhan_id, ly_do, tu_ngay.isoformat(), den_ngay.isoformat() if den_ngay else None, ghi_chu)).lastrowid

    def vang_trung(self, quan_nhan_id: int, tu_ngay: date, den_ngay: date | None) -> dict | None:
        """Lần vắng đã ghi của quân nhân này có ngày trùng với khoảng định ghi (``None``: không trùng)."""
        return _dict(self.db.execute(
            "SELECT * FROM vang_mat WHERE quan_nhan_id = ? AND tu_ngay <= ? AND (den_ngay IS NULL OR den_ngay >= ?) "
            "ORDER BY tu_ngay LIMIT 1",
            (quan_nhan_id, (den_ngay or date.max).isoformat(), tu_ngay.isoformat())).fetchone())

    def ket_thuc_vang(self, vang_id: int, ngay_ve: date) -> None:
        with self.db:
            self.db.execute("UPDATE vang_mat SET den_ngay = ? WHERE id = ?", (ngay_ve.isoformat(), vang_id))

    def xoa_vang(self, vang_id: int) -> None:
        with self.db:
            self.db.execute("DELETE FROM vang_mat WHERE id = ?", (vang_id,))

    # ---------------------------------------------------------------- chốt quân số
    def lap_ban_chot(self, ngay: date) -> dict:
        """Số liệu quân số của ngày tính từ dữ liệu hiện tại (chưa lưu)."""
        return thong_ke.lap_ban_chot(ngay, self.don_vi_con(), self.danh_sach_quan_nhan(), self.danh_sach_vang())

    def chot_quan_so(self, ngay: date, luc: datetime | None = None) -> dict:
        """Chốt (hoặc chốt lại) quân số của ngày: lưu nguyên số liệu hiện tại làm cơ sở lưu trữ."""
        ban = self.lap_ban_chot(ngay)
        ban["nguoi_chot"] = (self.nguoi_dung or {}).get("ho_ten", "")
        ban["chot_luc"] = (luc or datetime.now()).isoformat(timespec="seconds")
        with self.db:
            self.db.execute(
                """INSERT INTO chot_quan_so(ngay, tong, co_mat, vang, chi_tiet, nguoi_chot, chot_luc)
                   VALUES (?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(ngay) DO UPDATE SET tong = excluded.tong, co_mat = excluded.co_mat,
                       vang = excluded.vang, chi_tiet = excluded.chi_tiet, nguoi_chot = excluded.nguoi_chot,
                       chot_luc = excluded.chot_luc""",
                (ban["ngay"], ban["tong"], ban["co_mat"], ban["vang"],
                 json.dumps({k: ban[k] for k in ("theo_ly_do", "don_vi", "danh_sach_vang")}, ensure_ascii=False),
                 ban["nguoi_chot"], ban["chot_luc"]))
        return ban

    def lay_chot(self, ngay: date) -> dict | None:
        hang = self.db.execute("SELECT * FROM chot_quan_so WHERE ngay = ?", (ngay.isoformat(),)).fetchone()
        if hang is None:
            return None
        ban = dict(hang)
        ban.update(json.loads(ban.pop("chi_tiet")))
        return ban

    def danh_sach_chot(self, tu_ngay: date | None = None, den_ngay: date | None = None) -> list[dict]:
        """Các ngày đã chốt (mới nhất trước), chỉ phần tổng – không kèm chi tiết."""
        sql = "SELECT ngay, tong, co_mat, vang, nguoi_chot, chot_luc FROM chot_quan_so WHERE 1 = 1"
        tham_so: list = []
        if tu_ngay:
            sql += " AND ngay >= ?"
            tham_so.append(tu_ngay.isoformat())
        if den_ngay:
            sql += " AND ngay <= ?"
            tham_so.append(den_ngay.isoformat())
        return [dict(h) for h in self.db.execute(sql + " ORDER BY ngay DESC", tham_so)]

    def huy_chot(self, ngay: date) -> None:
        with self.db:
            self.db.execute("DELETE FROM chot_quan_so WHERE ngay = ?", (ngay.isoformat(),))

    # ---------------------------------------------------------------- tài khoản
    def co_tai_khoan(self) -> bool:
        return self.db.execute("SELECT 1 FROM nguoi_dung").fetchone() is not None

    def tao_tai_khoan(self, ten_dang_nhap: str, mat_khau: str, ho_ten: str, cap_bac: str = "", chuc_vu: str = "") -> None:
        bam, muoi = bao_mat.bam_mat_khau(mat_khau)
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO nguoi_dung(ten_dang_nhap, ho_ten, cap_bac, chuc_vu, mat_khau_bam, muoi) "
                "VALUES (?, ?, ?, ?, ?, ?)", (ten_dang_nhap, ho_ten, cap_bac, chuc_vu, bam, muoi))

    def dang_nhap(self, ten_dang_nhap: str, mat_khau: str) -> bool:
        hang = self.db.execute("SELECT * FROM nguoi_dung WHERE ten_dang_nhap = ?", (ten_dang_nhap,)).fetchone()
        if hang and bao_mat.kiem_tra_mat_khau(mat_khau, hang["mat_khau_bam"], hang["muoi"]):
            self.nguoi_dung = dict(hang)
            return True
        return False

    # ---------------------------------------------------------------- sao lưu
    def sao_luu(self, dich: Path) -> None:
        """Sao lưu nóng toàn bộ CSDL ra một file (dùng API backup của SQLite)."""
        dich_db = sqlite3.connect(str(dich))
        try:
            self.db.backup(dich_db)
        finally:
            dich_db.close()
