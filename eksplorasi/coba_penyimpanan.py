import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bot"))

import penyimpanan as P

P.LOKASI_DB = Path("bot/data/uji.db")      # pakai database uji, bukan bot.db
if P.LOKASI_DB.exists():
    P.LOKASI_DB.unlink()                   # mulai dari kosong
P.siapkan_db()

print(P.tambah_pelanggan(111, "Lisa", "2026-12-02 08:30"))
print(P.tambah_pelanggan(111, "Lisa", "2026-12-02 08:31"))    # dobel
print(P.tambah_pelanggan(222, "Budi", "2026-12-02 08:32"))
print(P.daftar_pelanggan())
print(P.hapus_pelanggan(222), P.hapus_pelanggan(222))

print(P.tambah_jadwal("2026-12-10 09:00", "Seminar Proposal Gelombang 3", "Ruang Seminar KPLT"))
print(P.tambah_jadwal("2026-12-05 23:59", "Batas Unggah Draf Proposal"))
print(P.tambah_jadwal("2026-11-30 10:00", "Jadwal yang sudah lewat"))
for j in P.jadwal_mendatang("2026-12-02 08:30"):
    print(j)
P.tandai_terkirim(2, "sudah_1hari")
print(P.jadwal_mendatang("2026-12-02 08:30")[0])
print(P.hapus_jadwal(3), P.hapus_jadwal(3))

P.LOKASI_DB.unlink()                       # hapus database uji