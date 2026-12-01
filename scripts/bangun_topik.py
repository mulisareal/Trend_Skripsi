"""
bangun_topik.py — Langkah 16: membangun model topik final dengan K-Means.

Masukan : data/olahan/skripsi_token.csv, data/olahan/skripsi_bersih.csv,
          inti/nama_topik.json (opsional, nama topik buatanmu)
Keluaran: data/olahan/skripsi_topik.csv  (tiap judul + nomor topik + koordinat peta)
          data/olahan/topik.csv          (ringkasan tiap topik)
          model/topik.joblib             (model untuk Flask API)

Cara pakai (dari folder petaskripsi):
  python scripts\\bangun_topik.py
"""

import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.manifold import TSNE

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from inti.topik import buat_tfidf, kata_teratas, latih_kmeans, teks_topik  # noqa: E402

K = 10  # hasil Langkah 15

# 1. Data + teks topik (sama persis seperti di pilih_k.py)
data = pd.read_csv("data/olahan/skripsi_token.csv").fillna("")
kk = pd.read_csv("data/olahan/skripsi_bersih.csv").fillna("")[["id", "kata_kunci"]]
data = data.merge(kk, on="id")
data["teks_topik"] = [teks_topik(o, k) for o, k in zip(data["objek"], data["kata_kunci"])]

# 2. TF-IDF + K-Means (judul dengan vektor kosong diberi topik -1)
vec, X = buat_tfidf(data["teks_topik"])
ada = X.getnnz(axis=1) > 0
km = latih_kmeans(X[ada], K)
data["topik"] = -1
data.loc[ada, "topik"] = km.labels_

# 3. Koordinat 2D untuk peta (t-SNE: 231 dimensi -> 2 dimensi, hanya untuk gambar)
tsne = TSNE(n_components=2, metric="cosine", perplexity=15, init="pca", random_state=42)
xy = tsne.fit_transform(X.toarray())
data["x"] = xy[:, 0].round(2)
data["y"] = xy[:, 1].round(2)

# 4. Ringkasan topik + nama
kata = kata_teratas(km, vec, n=5)
file_nama = Path("inti/nama_topik.json")
nama = json.loads(file_nama.read_text(encoding="utf-8")) if file_nama.exists() else {}
topik = pd.DataFrame({
    "topik": range(K),
    "jumlah": [(data["topik"] == t).sum() for t in range(K)],
    "kata_teratas": [", ".join(k) for k in kata],
    "nama": [nama.get(str(t), ", ".join(kata[t][:3])) for t in range(K)],
})

# 5. Simpan
kolom = ["id", "judul", "tahun", "metode", "keluarga_metode", "studi_kasus", "objek",
         "teks_topik", "topik", "x", "y"]
data[kolom].to_csv("data/olahan/skripsi_topik.csv", index=False, encoding="utf-8-sig")
topik.to_csv("data/olahan/topik.csv", index=False, encoding="utf-8-sig")
Path("model").mkdir(exist_ok=True)
joblib.dump({"vec": vec, "km": km}, "model/topik.joblib")

print(topik.to_string(index=False))
print(f"\nTidak terkelompok (topik -1): {(data['topik'] == -1).sum()} judul")
print("Tersimpan: data/olahan/skripsi_topik.csv, data/olahan/topik.csv, model/topik.joblib")