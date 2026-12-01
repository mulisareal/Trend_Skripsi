"""
cek_cakupan_metode.py — Menguji kamus_metode.json pada data bersih.

Pertanyaan yang dijawab:
1. Berapa skripsi yang metodenya berhasil dikenali (dari judul / kata kunci / abstrak)?
2. Metode apa yang paling sering muncul?
3. Skripsi mana yang BELUM dikenali metodenya? -> bahan untuk menambah alias baru.

Cara pakai (dari folder petaskripsi):
  python eksplorasi\\cek_cakupan_metode.py
"""

import json
import re
from collections import Counter
from pathlib import Path

import pandas as pd

kamus = json.loads(Path("inti/kamus_metode.json").read_text(encoding="utf-8"))["metode"]

# Siapkan pola regex untuk setiap alias: dicocokkan sebagai kata utuh, huruf besar/kecil bebas
pola = []
for nama, info in kamus.items():
    for alias in info["alias"]:
        pola.append((nama, re.compile(r"(?<![\w-])" + re.escape(alias) + r"(?![\w-])", re.I)))


def cari_metode(teks):
    """Kembalikan himpunan nama metode yang ditemukan di dalam teks."""
    teks = str(teks or "")
    return {nama for nama, p in pola if p.search(teks)}


b = pd.read_csv("data/olahan/skripsi_bersih.csv").fillna("")
b["dari_judul"] = b["judul"].map(cari_metode)
b["dari_kata_kunci"] = b["kata_kunci"].map(cari_metode)
b["dari_abstrak"] = b["abstrak"].map(cari_metode)
# Gabungkan tiga himpunan per baris (operator | pada set = gabungan)
b["metode"] = [j | k | a for j, k, a in zip(b["dari_judul"], b["dari_kata_kunci"], b["dari_abstrak"])]

n = len(b)
print(f"Metode dikenali dari JUDUL       : {(b['dari_judul'].map(len) > 0).sum():3} / {n}")
print(f"Metode dikenali dari KATA KUNCI  : {(b['dari_kata_kunci'].map(len) > 0).sum():3} / {n}")
print(f"Metode dikenali dari ABSTRAK     : {(b['dari_abstrak'].map(len) > 0).sum():3} / {n}")
print(f"Metode dikenali (gabungan)       : {(b['metode'].map(len) > 0).sum():3} / {n}")

hitung = Counter(m for s in b["metode"] for m in s)
print("\n15 metode tersering:")
for m, k in hitung.most_common(15):
    print(f"  {k:3}  {m}  [{kamus[m]['keluarga']}]")

belum = b[b["metode"].map(len) == 0]
print(f"\nBelum dikenali metodenya ({len(belum)}):")
for _, r in belum.iterrows():
    print(f"  [id {r['id']}] {r['judul'][:80]}")
