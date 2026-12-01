# import sys
# from pathlib import Path
# sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# from inti.topik import teks_topik

# print(teks_topik("dan sistem informasi posyandu berbasi web",
#                  "Sistem informasi, R&D, Waterfall, ISO 25010 dan website"))
# print(repr(teks_topik("media pembelajaran interaktif pencak silat")))
# print(repr(teks_topik(None, None)))

# from inti.topik import buat_tfidf

# vec, X = buat_tfidf(["web sekolah", "web toko online", "chatbot sekolah", "game edukasi"])
# print(X.shape)
# print(vec.get_feature_names_out())
# print(X.toarray().round(2))


import joblib
from inti.aspek import ekstrak_aspek
from inti.topik import teks_topik

model = joblib.load("model/topik.joblib")
vec, km = model["vec"], model["km"]

for judul in [
    "Pengembangan Media Pembelajaran Interaktif Pengenalan Huruf Hijaiyah untuk Anak TK",
    "Analisis Sentimen Pengguna Aplikasi Gojek di Google Play Store Menggunakan Naive Bayes",
    "Perancangan Ulang UI/UX Aplikasi Mobile Perpustakaan dengan Metode Design Thinking",
    "Rancang Bangun Robot Pemadam Api",
]:
    teks = teks_topik(ekstrak_aspek(judul)["objek"])
    X = vec.transform([teks])
    topik = km.predict(X)[0] if X.nnz > 0 else -1
    print(topik, "|", teks)