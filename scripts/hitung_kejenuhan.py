"""
hitung_kejenuhan.py — Langkah 17: menghitung Indeks Kejenuhan setiap topik.

Masukan : data/olahan/skripsi_topik.csv, data/olahan/topik.csv, model/topik.joblib
Keluaran: data/olahan/kejenuhan.csv       (indeks + status tiap topik)
          data/olahan/tren_tahunan.csv    (jumlah judul tiap topik per tahun)

Cara pakai (dari folder petaskripsi):
  python scripts\\hitung_kejenuhan.py
"""

import sys
from pathlib import Path

import joblib
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from inti.kejenuhan import hitung_kohesi, label_kejenuhan  # noqa: E402

data = pd.read_csv("data/olahan/skripsi_topik.csv").fillna("")
topik = pd.read_csv("data/olahan/topik.csv")
model = joblib.load("model/topik.joblib")
X = model["vec"].transform(data["teks_topik"])

# 1. Volume: jumlah judul dibanding topik tipikal (median)
topik["v"] = topik["jumlah"] / topik["jumlah"].median()

# 2. Tren: porsi judul 2 tahun terakhir dibanding porsi seluruh data
tahun_baru = data["tahun"].max() - 1
baru = data["tahun"] >= tahun_baru
porsi_semua = baru.mean()
topik["jumlah_baru"] = [(baru & (data["topik"] == t)).sum() for t in topik["topik"]]
topik["tren"] = (topik["jumlah_baru"] / topik["jumlah"]) / porsi_semua

# 3. Kohesi: seberapa mirip judul-judul di dalam topik
topik["kohesi"] = hitung_kohesi(X, data["topik"].values, model["km"])
topik["k"] = topik["kohesi"] / topik["kohesi"].median()

# 4. Indeks + status
topik["indeks"] = (topik["v"] * topik["tren"] + topik["k"]) / 2
topik["status"] = topik["indeks"].map(label_kejenuhan)

kolom = ["topik", "nama", "jumlah", "jumlah_baru", "v", "tren", "kohesi", "k", "indeks", "status"]
hasil = topik[kolom].round(3).sort_values("indeks", ascending=False)
hasil.to_csv("data/olahan/kejenuhan.csv", index=False, encoding="utf-8-sig")

# 5. Jumlah & porsi judul tiap topik per tahun (untuk grafik tren di Streamlit)
tabel = pd.crosstab(data["topik"], data["tahun"])
porsi = tabel / tabel.sum()            # dibagi total judul pada tahun itu
tren = pd.DataFrame({"jumlah": tabel.stack(), "porsi": porsi.stack().round(3)}).reset_index()
tren = tren[tren["topik"] >= 0]
tren.to_csv("data/olahan/tren_tahunan.csv", index=False)

print(f"Tahun terbaru: {tahun_baru}–{data['tahun'].max()}, porsi seluruh data: {porsi_semua:.3f}")
print(f"Median jumlah: {topik['jumlah'].median()}, median kohesi: {topik['kohesi'].median():.3f}\n")
print(hasil.drop(columns=["topik"]).to_string(index=False))
print("\nTersimpan: data/olahan/kejenuhan.csv dan data/olahan/tren_tahunan.csv")