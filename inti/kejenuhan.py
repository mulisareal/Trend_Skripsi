"""
kejenuhan.py — Langkah 17: komponen Indeks Kejenuhan Topik.

Indeks = (Volume x Tren + Kohesi) / 2, semua relatif terhadap topik "tipikal" (median),
sehingga topik tipikal bernilai sekitar 1.
"""

import numpy as np


def hitung_kohesi(X, label, km):
    """Rata-rata kemiripan cosine setiap judul terhadap pusat topiknya."""
    hasil = []
    for t, pusat in enumerate(km.cluster_centers_):
        anggota = X[label == t]
        kemiripan = (anggota @ pusat) / np.linalg.norm(pusat)
        hasil.append(float(kemiripan.mean()))
    return hasil


def label_kejenuhan(indeks, batas_atas=1.25, batas_bawah=0.75):
    if indeks >= batas_atas:
        return "Jenuh"
    if indeks <= batas_bawah:
        return "Peluang"
    return "Wajar"