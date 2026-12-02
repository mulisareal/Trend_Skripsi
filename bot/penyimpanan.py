"""
penyimpanan.py — database SQLite untuk bot: jadwal timeline skripsi tiap mahasiswa.

File database: bot/data/bot.db (dibuat otomatis, TIDAK di-upload ke GitHub).
Setiap jadwal punya chat_id pemiliknya, jadi tiap mahasiswa hanya melihat
dan menghapus jadwalnya sendiri.
"""

import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

LOKASI_DB = Path(__file__).resolve().parent / "data" / "bot.db"
FORMAT_WAKTU = "%Y-%m-%d %H:%M"          # contoh: 2026-12-10 09:00


def _ubah(sql, parameter=()):
    """Untuk INSERT / DELETE / UPDATE. Mengembalikan (jumlah baris berubah, id baris baru)."""
    with closing(sqlite3.connect(LOKASI_DB)) as kon:
        kursor = kon.execute(sql, parameter)
        kon.commit()
        return kursor.rowcount, kursor.lastrowid


def _ambil(sql, parameter=()):
    """Untuk SELECT. Mengembalikan list berisi dict."""
    with closing(sqlite3.connect(LOKASI_DB)) as kon:
        kon.row_factory = sqlite3.Row
        return [dict(baris) for baris in kon.execute(sql, parameter).fetchall()]


def siapkan_db():
    LOKASI_DB.parent.mkdir(exist_ok=True)
    _ubah("""CREATE TABLE IF NOT EXISTS jadwal (
                 id          INTEGER PRIMARY KEY AUTOINCREMENT,
                 chat_id     INTEGER NOT NULL,
                 waktu       TEXT NOT NULL,
                 kegiatan    TEXT NOT NULL,
                 sudah_1hari INTEGER DEFAULT 0,
                 sudah_1jam  INTEGER DEFAULT 0)""")
    # kode akses supaya mahasiswa bisa melihat jadwalnya sendiri di web
    _ubah("""CREATE TABLE IF NOT EXISTS kode_web (
                 chat_id INTEGER PRIMARY KEY,
                 kode    TEXT NOT NULL UNIQUE)""")


def tambah_jadwal(chat_id, waktu, kegiatan):
    _, id_baru = _ubah("INSERT INTO jadwal (chat_id, waktu, kegiatan) VALUES (?, ?, ?)",
                       (chat_id, waktu, kegiatan))
    return id_baru


def daftar_jadwal(chat_id):
    """Semua jadwal milik satu mahasiswa, urut dari yang paling dekat."""
    return _ambil("SELECT * FROM jadwal WHERE chat_id = ? ORDER BY waktu", (chat_id,))


def hapus_jadwal(chat_id, id_jadwal):
    # "AND chat_id = ?" supaya mahasiswa tidak bisa menghapus jadwal milik orang lain
    jumlah, _ = _ubah("DELETE FROM jadwal WHERE id = ? AND chat_id = ?", (id_jadwal, chat_id))
    return jumlah == 1


def jadwal_mendatang(sekarang):
    """Jadwal semua mahasiswa yang waktunya belum lewat (dipakai pengingat)."""
    return _ambil("SELECT * FROM jadwal WHERE waktu >= ? ORDER BY waktu", (sekarang,))


def tandai_terkirim(id_jadwal, kolom):
    if kolom not in ("sudah_1hari", "sudah_1jam"):
        raise ValueError(f"kolom tidak dikenal: {kolom}")
    _ubah(f"UPDATE jadwal SET {kolom} = 1 WHERE id = ?", (id_jadwal,))


# ---------------------------------------------------------------------------
# Kode akses web
# ---------------------------------------------------------------------------
HURUF_KODE = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"   # tanpa O/0/I/1 agar tidak tertukar
PANJANG_KODE = 6


def kode_web(chat_id, buat_baru=False):
    """Kode akses web milik mahasiswa. Dibuat otomatis jika belum ada (atau jika buat_baru)."""
    if not buat_baru:
        ada = _ambil("SELECT kode FROM kode_web WHERE chat_id = ?", (chat_id,))
        if ada:
            return ada[0]["kode"]
    while True:
        kode = "".join(secrets.choice(HURUF_KODE) for _ in range(PANJANG_KODE))
        if not _ambil("SELECT 1 FROM kode_web WHERE kode = ?", (kode,)):
            break
    _ubah("INSERT OR REPLACE INTO kode_web (chat_id, kode) VALUES (?, ?)", (chat_id, kode))
    return kode


def pemilik_kode(kode):
    """chat_id pemilik kode akses, atau None jika kode tidak dikenal."""
    hasil = _ambil("SELECT chat_id FROM kode_web WHERE kode = ?", (kode.strip().upper(),))
    return hasil[0]["chat_id"] if hasil else None
