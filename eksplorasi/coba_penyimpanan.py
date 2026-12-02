import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bot"))

import penyimpanan as P

P.LOKASI_DB = Path("bot/data/uji.db")      # pakai database uji, bukan bot.db
if P.LOKASI_DB.exists():
    P.LOKASI_DB.unlink()                   # mulai dari kosong
P.siapkan_db()

LISA, BUDI = 111, 222
print(P.tambah_jadwal(LISA, "2026-12-10 09:00", "Bimbingan Bab 2"))
print(P.tambah_jadwal(LISA, "2026-12-05 23:59", "Kirim draf proposal"))
print(P.tambah_jadwal(BUDI, "2026-12-07 10:00", "Revisi Bab 1"))

print("Jadwal Lisa:", [j["kegiatan"] for j in P.daftar_jadwal(LISA)])
print("Jadwal Budi:", [j["kegiatan"] for j in P.daftar_jadwal(BUDI)])

print("Lisa hapus nomor 3 (milik Budi):", P.hapus_jadwal(LISA, 3))   # False
print("Budi hapus nomor 3:", P.hapus_jadwal(BUDI, 3))                # True

for j in P.jadwal_mendatang("2026-12-02 08:30"):
    print(j)

P.LOKASI_DB.unlink()                       # hapus database uji
