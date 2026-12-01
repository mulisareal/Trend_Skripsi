import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
from inti.kemiripan import siapkan_pembanding

data = pd.read_csv("data/olahan/skripsi_token.csv").fillna("")
bahan = siapkan_pembanding(data)
print(bahan["X"].shape)
for m in ["Research and Development", "Waterfall", "Design Thinking", "Naive Bayes", "Lean UX"]:
    print(f"{m:<26}{bahan['bobot'][m]:.3f}")
print(f"{'(metode baru)':<26}{bahan['bobot_baru']:.3f}")

from inti.kemiripan import jaccard, jaccard_berbobot, kemiripan_metode

a = {"Research and Development", "Waterfall"}; b = {"Research and Development", "Lean UX"}
print(round(jaccard(a, b), 3), round(jaccard_berbobot(a, b, bahan), 3))
a = {"Lean UX", "Waterfall"}; b = {"Lean UX", "Research and Development"}
print(round(jaccard(a, b), 3), round(jaccard_berbobot(a, b, bahan), 3))
PL = {"Pengembangan Perangkat Lunak"}
print(kemiripan_metode({"Waterfall"}, PL, {"Waterfall"}, PL, bahan))
print(kemiripan_metode({"Waterfall"}, PL, {"Agile"}, PL, bahan))
print(kemiripan_metode(set(), {"Desain UI/UX"}, {"Design Thinking"}, {"Desain UI/UX"}, bahan))

from inti.kemiripan import kemiripan_studi_kasus

for a, b in [("Posyandu Melati", "Posyandu Handayani"), ("Puskesmas Wates", "puskesmas wates"),
             ("Inspektorat DIY", "Inspektorat Daerah Istimewa Yogyakarta"), ("", "Museum")]:
    s = kemiripan_studi_kasus(a, b)
    print(repr(a), repr(b), None if s is None else round(s, 3))
    
from inti.kemiripan import cek_judul, kesimpulan

for judul in [
    "Redesain UI/UX Aplikasi Mobile SIAKAD UNY Menggunakan Metode Design Thinking",
    "Pengembangan Sistem Informasi Posyandu Berbasis Web di Posyandu Melati Menggunakan Waterfall",
    "Analisis Sentimen Pengguna Aplikasi Gojek di Google Play Store Menggunakan Naive Bayes",
    "Rancang Bangun Robot Pemadam Api Berbasis Arduino",
]:
    aspek, tabel = cek_judul(judul, bahan, n=3)
    status, alasan = kesimpulan(tabel)
    print(f"\n{judul}")
    print(f"  metode={aspek['metode']} studi_kasus={aspek['studi_kasus']!r} objek={aspek['objek']!r}")
    print(f"  -> {status}: {alasan}")
    print(tabel[["id", "objek", "metode", "studi_kasus"]].to_string(index=False))
    