"""
aspek.py — Ekstraksi aspek judul skripsi: METODE, STUDI KASUS, dan OBJEK.

Urutan kerja:
1. Studi kasus dicari dulu dari judul (pola regex), lalu dipotong dari judul.
2. Metode dicari secara bertingkat: judul -> kata kunci -> abstrak -> tebakan keluarga -> tidak diketahui.
3. Objek = sisa judul setelah studi kasus, nama metode, platform, dan kata proses dibuang.
"""

import json
import re
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. Kamus metode
# ---------------------------------------------------------------------------
_KAMUS = json.loads((Path(__file__).parent / "kamus_metode.json").read_text(encoding="utf-8"))["metode"]

# Satu pola per alias: kata utuh, huruf besar/kecil bebas. Alias terpanjang dicek dulu,
# supaya "k-means clustering" tidak terpotong menjadi "k-means" + sisa.
_POLA_METODE = sorted(
    (
        (nama, re.compile(r"(?<![\w-])" + re.escape(alias) + r"(?![\w-])", re.I), len(alias))
        for nama, info in _KAMUS.items()
        for alias in info["alias"]
    ),
    key=lambda x: -x[2],
)


def cari_metode(teks):
    """Himpunan nama metode (nama baku) yang muncul di teks."""
    teks = str(teks or "")
    return {nama for nama, pola, _ in _POLA_METODE if pola.search(teks)}


def keluarga_dari(metode):
    return sorted({_KAMUS[m]["keluarga"] for m in metode})

# Tingkat ke-4: menebak KELUARGA metode dari kata tugas di judul (kalau metode tidak tertulis)
_TEBAK_KELUARGA = [
    (r"sistem pendukung keputusan|\bspk\b|perankingan|pemeringkatan", "Sistem Pendukung Keputusan (MCDM)"),
    (r"sistem pakar|diagnosa|diagnosis", "Sistem Pakar"),
    (r"pengelompokan|klasterisasi|clustering|segmentasi", "Clustering"),
    (r"klasifikasi|deteksi|pendeteksian|pengenalan", "Machine Learning (Klasifikasi)"),
    (r"prediksi|peramalan|forecasting", "Regresi & Peramalan"),
    (r"analisis sentimen|sentiment", "NLP & Pemodelan Topik"),
    (r"media pembelajaran|multimedia pembelajaran|game edukasi", "Penelitian Pengembangan (R&D)"),
    (r"user interface|user experience|\bui\b|\bux\b|redesain|perancangan ulang", "Desain UI/UX"),
    (r"usability|kepuasan pengguna|kualitas (?:website|aplikasi|sistem)", "Evaluasi Kualitas & Usability"),
    (r"sistem informasi|aplikasi|website|\bweb\b", "Pengembangan Perangkat Lunak"),
]


def tebak_keluarga(judul):
    judul = judul.lower()
    return [kel for pola, kel in _TEBAK_KELUARGA if re.search(pola, judul)][:1]

# ---------------------------------------------------------------------------
# 2. Studi kasus
# ---------------------------------------------------------------------------
_JENIS_INSTANSI = (
    r"(?:pt|cv|tk|ra|sd|sdn|smp|smpn|sma|sman|smk|smkn|mi|mts|ma|man|sekolah|universitas|fakultas|"
    r"kampus|politeknik|puskesmas|posyandu|rumah sakit|rs|rsud|klinik|apotek|dinas|inspektorat|"
    r"kantor|badan|bank|desa|kelurahan|kecamatan|padukuhan|dusun|kabupaten|kota|provinsi|wilayah|"
    r"daerah istimewa|umkm|ukm|usaha|toko|bengkel|studio|museum|yayasan|organisasi|komunitas|"
    r"koperasi|pasar|hotel|restoran|kafe|cafe|peternakan|perpustakaan|laboratorium|lab|masjid|"
    r"gereja|panti|unit|divisi)"
)
# Studi kasus berhenti sebelum kata penghubung berikut, tanda ':' / '(' , atau akhir judul
_BATAS = r"(?=\s+(?:menggunakan|dengan|berbasis|melalui|untuk|sebagai|dalam|berdasarkan|bagi)\b|\s*[:(]|\s*$)"

_POLA_STUDI_KASUS = [
    # (Studi Kasus: Puskesmas Wates)
    re.compile(r"\(\s*studi\s+kasus\s*:?\s*(?:pada|di)?\s*(?P<sk>[^)]+?)\s*\)", re.I),
    # ... Studi Kasus: Usaha Makanan "Masakan Selera Anda"  /  ... Studi Kasus Posyandu Handayani
    re.compile(r"(?:\bpada\s+)?\bstudi\s+kasus\s*:?\s*(?:pada|di)?\s*(?P<sk>.+?)" + _BATAS, re.I),
    # ... di SMK Negeri 2 Depok  /  ... pada UMKM Batik Semolhodra
    re.compile(r"\b(?:pada|di)\s+(?P<sk>" + _JENIS_INSTANSI + r"\b.*?)" + _BATAS, re.I),
]


def cari_studi_kasus(judul):
    """Kembalikan (teks_studi_kasus, judul_tanpa_studi_kasus)."""
    for pola in _POLA_STUDI_KASUS:
        m = pola.search(judul)
        if m:
            sk = re.sub(r"[\"“”]", "", m.group("sk")).strip(" .,:;'")
            sisa = (judul[:m.start()] + " " + judul[m.end():]).strip(" :")
            return sk, sisa
    return "", judul

# ---------------------------------------------------------------------------
# 3. Objek
# ---------------------------------------------------------------------------
_POLA_PLATFORM = re.compile(
    r"\bberbasis\s+(?P<p>website|web|android|mobile|ios|desktop|iot|internet of things|"
    r"progressive web app|cloud)\b",
    re.I,
)

# Kata proses / penghubung metode yang bukan bagian dari "apa yang diteliti"
_KATA_PROSES = [
    "rancang bangun", "perancangan ulang", "studi kasus", "pengembangan", "perancangan",
    "pembuatan", "pembangunan", "implementasi", "penerapan", "analisis", "analilsis", "evaluasi",
    "optimasi", "perbandingan", "redesain", "menggunakan", "metode", "algoritma", "model",
    "pendekatan", "framework", "berbasis", "melalui",
    # padanan bahasa Inggris (untuk judul berbahasa Inggris)
    "development", "analysis", "implementation", "evaluation", "enhancing", "improving",
    "using", "utilizing", "based",
]
_POLA_KATA_PROSES = re.compile(
    r"\b(?:" + "|".join(re.escape(k) for k in sorted(_KATA_PROSES, key=len, reverse=True)) + r")\b",
    re.I,
)


def bersihkan_objek(teks):
    teks = _POLA_KATA_PROSES.sub(" ", teks)
    teks = re.sub(r"[^\w\s/&+.-]", " ", teks)       # buang tanda baca (kecuali yang ada di istilah)
    teks = re.sub(r"(?<!\w)[.-]+|[.-]+(?!\w)", " ", teks)  # titik/strip yang berdiri sendiri
    return re.sub(r"\s+", " ", teks).strip().lower()

from inti.aspek import _POLA_PLATFORM, bersihkan_objek

j = "Pengembangan Sistem Arsip Dokumen Digital Berbasis Website"
mp = _POLA_PLATFORM.search(j)
print(mp.group("p") if mp else "")
print(repr(_POLA_PLATFORM.sub(" ", j)))
print(repr(bersihkan_objek("Pengembangan Sistem Arsip Dokumen Digital  ")))
print(repr(bersihkan_objek("Rancang Bangun Aplikasi \"Pantau-Gizi\" Menggunakan Metode")))

# ---------------------------------------------------------------------------
# Fungsi utama
# ---------------------------------------------------------------------------
def ekstrak_aspek(judul, kata_kunci="", abstrak=""):
    judul = str(judul or "")

    # a. Studi kasus
    studi_kasus, sisa = cari_studi_kasus(judul)

    # b. Metode, bertingkat
    metode, sumber = set(), "tidak_diketahui"
    for sumber_ke, teks in (("judul", judul), ("kata_kunci", kata_kunci), ("abstrak", abstrak)):
        ditemukan = cari_metode(teks)
        if ditemukan:
            metode, sumber = ditemukan, sumber_ke
            break
    keluarga = keluarga_dari(metode)
    if not metode:
        keluarga = tebak_keluarga(judul)
        if keluarga:
            sumber = "inferensi"

    # c. Platform ("berbasis website", dst.) dicatat, lalu dibuang dari objek
    m_plat = _POLA_PLATFORM.search(sisa)
    platform = m_plat.group("p").lower() if m_plat else ""
    sisa = _POLA_PLATFORM.sub(" ", sisa)

    # d. Objek: buang nama metode yang tertulis di judul, lalu kata proses
    for _, pola, _ in _POLA_METODE:
        sisa = pola.sub(" ", sisa)
    objek = bersihkan_objek(sisa)

    return {
        "metode": sorted(metode),
        "keluarga_metode": keluarga,
        "sumber_metode": sumber,
        "studi_kasus": studi_kasus,
        "platform": platform,
        "objek": objek,
    }
    
