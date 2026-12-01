"""
praproses.py — Langkah 14: menjalankan preprocessing ke kolom objek.

Masukan : data/olahan/skripsi_aspek.csv
Keluaran: data/olahan/skripsi_token.csv  (+ .xlsx untuk dilihat)

Cara pakai (dari folder petaskripsi):
  python scripts\\praproses.py
"""

import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from inti.preprocessing import praproses  # noqa: E402

data = pd.read_csv("data/olahan/skripsi_aspek.csv").fillna("")

# list token -> teks "a b c" supaya bisa disimpan di CSV
data["token"] = data["objek"].map(praproses).map(" ".join)

data.to_csv("data/olahan/skripsi_token.csv", index=False, encoding="utf-8-sig")
data.to_excel("data/olahan/skripsi_token.xlsx", index=False)

jumlah = data["token"].str.split().str.len()
df = Counter(k for t in data["token"] for k in set(t.split()))

print(f"Total judul          : {len(data)}")
print(f"Token per judul      : rata-rata {jumlah.mean():.1f}, min {jumlah.min()}, maks {jumlah.max()}")
print(f"Token kosong         : {(jumlah == 0).sum()}")
print(f"Kosakata (kata unik) : {len(df)}")
print(f"Muncul di >= 2 judul : {sum(1 for n in df.values() if n >= 2)}")
print("10 token teratas     :", ", ".join(f"{k}({n})" for k, n in df.most_common(10)))
print("\nTersimpan: data/olahan/skripsi_token.csv dan .xlsx")