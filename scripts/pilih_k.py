"""
pilih_k.py — Langkah 15: mencoba k = 2..15 lalu menilai hasil clustering.

Masukan : data/olahan/skripsi_token.csv, data/olahan/skripsi_bersih.csv
Keluaran: data/olahan/evaluasi_k.csv

Cara pakai (dari folder petaskripsi):
  python scripts\\pilih_k.py
"""

import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import davies_bouldin_score, silhouette_score

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from inti.topik import buat_tfidf, latih_kmeans, teks_topik  # noqa: E402

data = pd.read_csv("data/olahan/skripsi_token.csv").fillna("")
kk = pd.read_csv("data/olahan/skripsi_bersih.csv").fillna("")[["id", "kata_kunci"]]
data = data.merge(kk, on="id")

data["teks_topik"] = [teks_topik(o, k) for o, k in zip(data["objek"], data["kata_kunci"])]
vec, X = buat_tfidf(data["teks_topik"])
ada = X.getnnz(axis=1) > 0          # judul yang punya minimal 1 kata di kosakata
Xa = X[ada]

print(f"Matriks TF-IDF  : {X.shape[0]} judul x {X.shape[1]} kata")
print(f"Vektor kosong   : {(~ada).sum()} judul, id {data.loc[~ada, 'id'].tolist()}\n")

hasil = []
for k in range(2, 16):
    km = latih_kmeans(Xa, k)
    ukuran = pd.Series(km.labels_).value_counts()
    hasil.append({
        "k": k,
        "inertia": round(km.inertia_, 2),
        "silhouette": round(silhouette_score(Xa, km.labels_, metric="cosine"), 4),
        "dbi": round(davies_bouldin_score(Xa.toarray(), km.labels_), 3),
        "terkecil": ukuran.min(),
        "terbesar": ukuran.max(),
    })

tabel = pd.DataFrame(hasil)
tabel.to_csv("data/olahan/evaluasi_k.csv", index=False)
print(tabel.to_string(index=False))

terbaik = tabel.loc[tabel["silhouette"].idxmax()]
print(f"\nSilhouette tertinggi: k = {int(terbaik['k'])} ({terbaik['silhouette']})")
print("Tersimpan: data/olahan/evaluasi_k.csv")