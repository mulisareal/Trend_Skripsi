"""
preprocessing.py — Langkah 14: mengubah teks OBJEK menjadi token bersih untuk TF-IDF.

Tahapan:
1. Normalisasi : huruf kecil, ejaan & sinonim diseragamkan (website -> web)
2. Tokenisasi  : teks dipecah menjadi daftar kata
3. Stopword    : kata umum dibuang (Indonesia, Inggris, dan stopword domain)
4. Stemming    : kata dikembalikan ke kata dasar (Sastrawi + kamus pengecualian)
"""

import re
from pathlib import Path

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

# ---------------------------------------------------------------------------
# 1. Normalisasi
# ---------------------------------------------------------------------------
_NORMALISASI = {
    "user interface": "ui",
    "user experience": "ux",
    "antarmuka": "ui",
    "situs web": "web",
    "website": "web",
    "internet of things": "iot",
    "prototype": "prototipe",
    "medai": "media",        # salah ketik di data
    "berbasi": "berbasis",   # salah ketik di data
}
_POLA_NORMALISASI = re.compile(
    r"\b(?:" + "|".join(re.escape(k) for k in sorted(_NORMALISASI, key=len, reverse=True)) + r")\b"
)


def normalisasi(teks):
    teks = str(teks or "").lower()
    teks = re.sub(r"\be-(?=[a-z])", "e", teks)           # e-learning -> elearning
    teks = re.sub(r"(?<=[a-z])\.(?=[a-z])", "", teks)   # next.js -> nextjs
    return _POLA_NORMALISASI.sub(lambda m: _NORMALISASI[m.group()], teks)

# ---------------------------------------------------------------------------
# 2. Tokenisasi
# ---------------------------------------------------------------------------
def tokenisasi(teks):
    return [k for k in re.findall(r"[a-z0-9]+", teks) if len(k) > 1 and not k.isdigit()]

# ---------------------------------------------------------------------------
# 3. Stopword
# ---------------------------------------------------------------------------
_STOPWORD_ID = set(StopWordRemoverFactory().get_stop_words())
_STOPWORD_EN = {
    "a", "an", "the", "of", "and", "or", "for", "in", "on", "at", "to", "with", "by", "from",
    "as", "into", "through", "via", "is", "are", "this", "that", "its",
}
def _baca_daftar(nama_file):
    baris = (Path(__file__).parent / nama_file).read_text(encoding="utf-8").splitlines()
    return {b.split("#")[0].strip() for b in baris} - {""}


_STOPWORD_DOMAIN = _baca_daftar("stopword_domain.txt")
STOPWORD = _STOPWORD_ID | _STOPWORD_EN | _STOPWORD_DOMAIN


def hapus_stopword(token):
    return [k for k in token if k not in STOPWORD]

# ---------------------------------------------------------------------------
# 4. Stemming
# ---------------------------------------------------------------------------
_STEMMER = StemmerFactory().create_stemmer()

# Hasil Sastrawi yang salah/menggeser makna, diperiksa manual (eksplorasi\cek_stemming.py)
_PENGECUALIAN_STEM = {
    "pemetaan": "peta",           # Sastrawi: meta
    "pemesanan": "pesan",         # Sastrawi: mesan
    "peternakan": "ternak",       # Sastrawi: terna
    "pengunjung": "kunjung",      # Sastrawi: unjung
    "pengalaman": "pengalaman",   # Sastrawi: alam (maknanya bergeser)
    "kerajinan": "kerajinan",     # Sastrawi: rajin (maknanya bergeser)
    "pengguna": "pengguna",       # Sastrawi: guna (tertukar dengan "penggunaan")
}


def stem(token):
    hasil = []
    for k in token:
        if k in _PENGECUALIAN_STEM:
            hasil.append(_PENGECUALIAN_STEM[k])
        else:
            hasil.append(_STEMMER.stem(k))
    return hasil

# ---------------------------------------------------------------------------
# Fungsi utama
# ---------------------------------------------------------------------------
def praproses(teks):
    """Teks -> list token bersih yang sudah di-stem."""
    token = tokenisasi(normalisasi(teks))
    token = hapus_stopword(token)
    return stem(token)