"""
ekstrak_aspek.py — Langkah 13: menjalankan ekstraksi aspek ke seluruh data skripsi.

Masukan : data/olahan/skripsi_bersih.csv
Keluaran: data/olahan/skripsi_aspek.csv  (+ .xlsx untuk dilihat)

Cara pakai (dari folder petaskripsi):
  python scripts\\ekstrak_aspek.py
"""

import sys
from collections import Counter
from pathlib import Path

import pandas as pd

# Supaya "from inti.aspek import ..." bisa dipakai walaupun script ini ada di folder scripts\
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from inti.aspek import ekstrak_aspek  # noqa: E402

b = pd.read_csv("data/olahan/skripsi_bersih.csv").fillna("")

hasil = [ekstrak_aspek(r["judul"], r["kata_kunci"], r["abstrak"]) for _, r in b.iterrows()]
aspek = pd.DataFrame(hasil)

# List diubah jadi teks "A; B" supaya rapi di CSV/Excel
for kolom in ["metode", "keluarga_metode"]:
    aspek[kolom] = aspek[kolom].map("; ".join)

keluaran = pd.concat([b[["id", "judul", "tahun"]], aspek], axis=1)
keluaran.to_csv("data/olahan/skripsi_aspek.csv", index=False, encoding="utf-8-sig")
keluaran.to_excel("data/olahan/skripsi_aspek.xlsx", index=False)

n = len(keluaran)
print(f"Total judul                 : {n}")
print("Sumber metode               :", dict(Counter(keluaran["sumber_metode"])))
print(f"Studi kasus ditemukan       : {(keluaran['studi_kasus'] != '').sum()} / {n}")
print(f"Platform ditemukan          : {(keluaran['platform'] != '').sum()} / {n}")
print(f"Objek kosong                : {(keluaran['objek'] == '').sum()}")
print("\nTersimpan: data/olahan/skripsi_aspek.csv dan .xlsx")