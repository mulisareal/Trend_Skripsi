"""
topik.py — Langkah 15–16: teks topik, TF-IDF, dan K-Means.

Teks topik = token OBJEK + token KATA KUNCI (nama metode dibuang),
supaya judul yang pendek punya lebih banyak kata untuk dibandingkan.
"""

from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer

from inti.aspek import _POLA_METODE, bersihkan_objek
from inti.preprocessing import praproses


def teks_topik(objek, kata_kunci=""):
    kk = str(kata_kunci or "")
    for _, pola, _ in _POLA_METODE:          # nama metode dibuang dari kata kunci
        kk = pola.sub(" ", kk)
    token = praproses(objek) + praproses(bersihkan_objek(kk))
    return " ".join(token)

def buat_tfidf(daftar_teks):
    vec = TfidfVectorizer(tokenizer=str.split, token_pattern=None, lowercase=False, min_df=2)
    X = vec.fit_transform(daftar_teks)
    return vec, X

def latih_kmeans(X, k):
    return KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)

def kata_teratas(km, vec, n=5):
    kata = vec.get_feature_names_out()
    return [[kata[i] for i in pusat.argsort()[::-1][:n]] for pusat in km.cluster_centers_]