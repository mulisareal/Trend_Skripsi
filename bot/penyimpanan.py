"""
penyimpanan.py — database SQLite untuk bot: pelanggan dan jadwal.

File database: bot/data/bot.db (dibuat otomatis, TIDAK di-upload ke GitHub).
"""

import sqlite3
from contextlib import closing
from pathlib import Path

LOKASI_DB = Path(__file__).resolve().parent / "data" / "bot.db"
FORMAT_WAKTU = "%Y-%m-%d %H:%M"          # contoh: 2026-12-10 09:00


# ---------------------------------------------------------------------------
# Fungsi dasar
# ---------------------------------------------------------------------------
def _ubah(sql, parameter=()):
    """Untuk INSERT / UPDATE / DELETE. Mengembalikan (jumlah baris berubah, id baris baru)."""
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
    _ubah("""CREATE TABLE IF NOT EXISTS pelanggan (
                 chat_id      INTEGER PRIMARY KEY,
                 nama         TEXT,
                 waktu_daftar TEXT)""")
    _ubah("""CREATE TABLE IF NOT EXISTS jadwal (
                 id          INTEGER PRIMARY KEY AUTOINCREMENT,
                 waktu       TEXT NOT NULL,
                 acara       TEXT NOT NULL,
                 keterangan  TEXT,
                 sudah_1hari INTEGER DEFAULT 0,
                 sudah_1jam  INTEGER DEFAULT 0)""")


# ---------------------------------------------------------------------------
# Pelanggan
# ---------------------------------------------------------------------------
def tambah_pelanggan(chat_id, nama, waktu_daftar):
    jumlah, _ = _ubah("INSERT OR IGNORE INTO pelanggan VALUES (?, ?, ?)",
                      (chat_id, nama, waktu_daftar))
    return jumlah == 1                     # False = sudah berlangganan sebelumnya


def hapus_pelanggan(chat_id):
    jumlah, _ = _ubah("DELETE FROM pelanggan WHERE chat_id = ?", (chat_id,))
    return jumlah == 1                     # False = memang belum berlangganan


def daftar_pelanggan():
    return [b["chat_id"] for b in _ambil("SELECT chat_id FROM pelanggan")]


# ---------------------------------------------------------------------------
# Jadwal
# ---------------------------------------------------------------------------
def tambah_jadwal(waktu, acara, keterangan=""):
    _, id_baru = _ubah("INSERT INTO jadwal (waktu, acara, keterangan) VALUES (?, ?, ?)",
                       (waktu, acara, keterangan))
    return id_baru


def hapus_jadwal(id_jadwal):
    jumlah, _ = _ubah("DELETE FROM jadwal WHERE id = ?", (id_jadwal,))
    return jumlah == 1


def jadwal_mendatang(sekarang):
    return _ambil("SELECT * FROM jadwal WHERE waktu >= ? ORDER BY waktu", (sekarang,))


def tandai_terkirim(id_jadwal, kolom):
    if kolom not in ("sudah_1hari", "sudah_1jam"):
        raise ValueError(f"kolom tidak dikenal: {kolom}")
    _ubah(f"UPDATE jadwal SET {kolom} = 1 WHERE id = ?", (id_jadwal,))