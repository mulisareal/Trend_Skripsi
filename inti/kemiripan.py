"""
kemiripan.py — Langkah 18: kemiripan judul per aspek.

  Objek       : cosine similarity TF-IDF token objek
  Metode      : Jaccard berbobot (metode umum berbobot rendah) + Jaccard keluarga
  Studi kasus : fuzzy matching (rapidfuzz)
Judul diurutkan menurut kemiripan OBJEK (apa yang diteliti); metode dan studi kasus
dipakai untuk menilai apakah judul yang objeknya mirip masih punya pembeda.
"""

import math
from collections import Counter

import pandas as pd
from rapidfuzz import fuzz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from inti.aspek import ekstrak_aspek
from inti.preprocessing import praproses


# ---------------------------------------------------------------------------
# 1. Bahan pembanding
# ---------------------------------------------------------------------------
def ke_himpunan(teks):
    """'Waterfall; ISO/IEC 25010' -> {'Waterfall', 'ISO/IEC 25010'}"""
    return {x.strip() for x in str(teks).split(";") if x.strip()}


def siapkan_pembanding(data):
    vec = TfidfVectorizer(tokenizer=str.split, token_pattern=None, lowercase=False)
    X = vec.fit_transform(data["token"])
    metode = data["metode"].map(ke_himpunan)
    n = len(data)
    jumlah_pakai = Counter(m for himpunan in metode for m in himpunan)
    bobot = {m: math.log((1 + n) / (1 + c)) + 1 for m, c in jumlah_pakai.items()}
    return {
        "data": data, "vec": vec, "X": X,
        "metode": metode, "keluarga": data["keluarga_metode"].map(ke_himpunan),
        "bobot": bobot, "bobot_baru": math.log(1 + n) + 1,
    }
    
# ---------------------------------------------------------------------------
# 2. Kemiripan per aspek
# ---------------------------------------------------------------------------
def jaccard(a, b):
    if not (a | b):
        return 0.0
    return len(a & b) / len(a | b)


def jaccard_berbobot(a, b, bahan):
    def w(m):
        return bahan["bobot"].get(m, bahan["bobot_baru"])
    if not (a | b):
        return 0.0
    return sum(w(m) for m in a & b) / sum(w(m) for m in a | b)


def kemiripan_metode(metode1, keluarga1, metode2, keluarga2, bahan):
    if metode1 and metode2:
        return 0.5 * jaccard_berbobot(metode1, metode2, bahan) + 0.5 * jaccard(keluarga1, keluarga2)
    return 0.5 * jaccard(keluarga1, keluarga2)       # hanya keluarganya yang diketahui

def kemiripan_studi_kasus(a, b):
    if not a or not b:
        return None                                   # tidak bisa dibandingkan
    return fuzz.token_set_ratio(a.lower(), b.lower()) / 100

# ---------------------------------------------------------------------------
# 3. Fungsi utama
# ---------------------------------------------------------------------------
def cek_judul(judul, bahan, kata_kunci="", n=5):
    aspek = ekstrak_aspek(judul, kata_kunci)
    metode_baru, keluarga_baru = set(aspek["metode"]), set(aspek["keluarga_metode"])
    x_baru = bahan["vec"].transform([" ".join(praproses(aspek["objek"]))])
    skor_objek = cosine_similarity(x_baru, bahan["X"])[0]

    data = bahan["data"]
    hasil = []
    for i in range(len(data)):
        s_metode = kemiripan_metode(metode_baru, keluarga_baru,
                                    bahan["metode"].iloc[i], bahan["keluarga"].iloc[i], bahan)
        s_sk = kemiripan_studi_kasus(aspek["studi_kasus"], data["studi_kasus"].iloc[i])
        hasil.append({
            "id": data["id"].iloc[i],
            "judul": data["judul"].iloc[i],
            "tahun": data["tahun"].iloc[i],
            "objek": round(float(skor_objek[i]), 3),
            "metode": round(s_metode, 3),
            "studi_kasus": None if s_sk is None else round(s_sk, 3),
        })
    tabel = pd.DataFrame(hasil).sort_values(["objek", "metode"], ascending=False).head(n)
    return aspek, tabel.reset_index(drop=True)


def kesimpulan(tabel):
    """Keputusan dari judul-judul yang paling mirip."""
    objek_tinggi = tabel[tabel["objek"] >= 0.5]
    metode_sama = objek_tinggi[objek_tinggi["metode"] >= 0.5]
    if len(metode_sama) > 0:
        tempat_sama = (metode_sama["studi_kasus"].fillna(0) >= 0.85).any()
        if tempat_sama:
            return "Sangat mirip", "Ada judul dengan objek, metode, dan studi kasus yang hampir sama."
        return "Sangat mirip", "Ada judul dengan objek dan metode yang hampir sama."
    if len(objek_tinggi) > 0:
        return "Objek pernah diteliti", "Objeknya sudah ada; pastikan metode atau studi kasusmu berbeda."
    if (tabel["objek"] >= 0.3).any():
        return "Mirip sebagian", "Ada judul dengan objek yang beririsan; periksa daftar di bawah."
    return "Belum ada yang mirip", "Tidak ditemukan judul dengan objek serupa di data."