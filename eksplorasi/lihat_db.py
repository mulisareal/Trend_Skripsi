import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

LOKASI_DB = Path(__file__).resolve().parent.parent / "bot" / "data" / "bot.db"

if not LOKASI_DB.exists():
    raise SystemExit(f"Database belum ada: {LOKASI_DB}\nJalankan bot dulu (python bot\\bot.py).")

with closing(sqlite3.connect(LOKASI_DB)) as kon:
    # ambil nama semua tabel langsung dari database (tidak perlu ditulis manual)
    semua_tabel = pd.read_sql("SELECT name FROM sqlite_master WHERE type = 'table' "
                              "AND name NOT LIKE 'sqlite_%'", kon)["name"]
    for tabel in semua_tabel:
        isi = pd.read_sql(f"SELECT * FROM {tabel}", kon)
        print(f"\n=== Tabel {tabel} ({len(isi)} baris) ===")
        print(isi.to_string(index=False) if len(isi) else "(kosong)")