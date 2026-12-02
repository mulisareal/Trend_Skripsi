"""
format_judul.py — memeriksa format penulisan judul skripsi (dipakai bot Telegram /format).

Setiap pemeriksaan mengembalikan (status, pesan):
  "ok"    = sudah sesuai
  "perlu" = perlu diperbaiki
  "info"  = sekadar informasi
atau None kalau aturannya tidak berlaku untuk judul itu.
"""

import re

from inti.aspek import ekstrak_aspek
from inti.judul import rapikan_spasi, saran_kapital

BATAS_KATA = (5, 20)        # rentang jumlah kata yang dianjurkan; sesuaikan dengan pedoman prodi
POLA_STUDI_KASUS_BAKU = re.compile(r"\(Studi Kasus: [^()]+\)")


# ---------------------------------------------------------------------------
# Aturan-aturan
# ---------------------------------------------------------------------------
def cek_panjang(judul):
    jumlah = len(re.findall(r"\w[\w/&.+'-]*", judul))
    bawah, atas = BATAS_KATA
    if jumlah < bawah:
        return "perlu", f"terlalu pendek, {jumlah} kata (anjuran {bawah}–{atas} kata)."
    if jumlah > atas:
        return "perlu", f"terlalu panjang, {jumlah} kata (anjuran {bawah}–{atas} kata)."
    return "ok", f"{jumlah} kata (anjuran {bawah}–{atas} kata)."


def cek_kapital(judul):
    judul = rapikan_spasi(judul)
    if judul == judul.upper():
        return "perlu", "ditulis KAPITAL SEMUA; itu biasanya hanya untuk halaman sampul."
    saran = saran_kapital(judul)
    salah = [f"{a} → {b}" for a, b in zip(judul.split(" "), saran.split(" ")) if a != b]
    if not salah:
        return "ok", "sudah sesuai (awal kata kapital, kata sambung huruf kecil)."
    if len(salah) > 4:
        return "perlu", f"{len(salah)} kata perlu diperbaiki; lihat saran penulisan di bawah."
    return "perlu", "perbaiki " + ", ".join(salah)


def cek_tanda_baca(judul):
    masalah = []
    if re.search(r"[.,;!?]\s*$", judul):
        masalah.append("jangan diakhiri tanda baca")
    if re.search(r"\S\s{2,}\S", judul):
        masalah.append("ada spasi ganda")
    if re.search(r"\s[,.:;)]", judul):
        masalah.append("ada spasi sebelum tanda baca")
    if re.search(r"\(\s", judul):
        masalah.append("ada spasi sesudah tanda kurung buka")
    if judul.count("(") != judul.count(")"):
        masalah.append("tanda kurung tidak berpasangan")
    if not masalah:
        return "ok", "sudah rapi."
    return "perlu", "; ".join(masalah) + "."


def cek_kata_berulang(judul):
    m = re.search(r"\b(\w+)\s+\1\b", judul, re.I)
    if m:
        return "perlu", f"kata “{m.group(1)}” tertulis dua kali berturut-turut."
    return "ok", "tidak ada."


def cek_studi_kasus(judul):
    if not re.search(r"studi\s+kasus", judul, re.I):
        return None                                   # judul tidak memakai studi kasus
    if POLA_STUDI_KASUS_BAKU.search(judul):
        return "ok", "sudah memakai format (Studi Kasus: Nama Tempat)."
    return "perlu", "gunakan format (Studi Kasus: Nama Tempat), dalam kurung dan diikuti titik dua."


def info_aspek(judul):
    aspek = ekstrak_aspek(judul)
    objek = re.sub(r"(?:\s+(?:dan|dengan|untuk|pada|di|ke|dari|yang))+$", "", aspek["objek"])
    return "info", (f"objek: {objek or '–'}; "
                    f"metode: {', '.join(aspek['metode']) or 'tidak tertulis'}; "
                    f"studi kasus: {aspek['studi_kasus'] or 'tidak tertulis'}.")

# ---------------------------------------------------------------------------
# Fungsi utama
# ---------------------------------------------------------------------------
PEMERIKSAAN = [
    ("Panjang judul", cek_panjang),
    ("Huruf kapital", cek_kapital),
    ("Tanda baca & spasi", cek_tanda_baca),
    ("Kata berulang", cek_kata_berulang),
    ("Penulisan studi kasus", cek_studi_kasus),
    ("Aspek terdeteksi", info_aspek),
]


def saran_judul(judul):
    teks = rapikan_spasi(judul)
    teks = re.sub(r"\s+([,.:;)])", r"\1", teks)    # hapus spasi sebelum tanda baca
    teks = re.sub(r"\(\s+", "(", teks)              # hapus spasi sesudah "("
    teks = re.sub(r"[.,;!?]+$", "", teks)           # hapus tanda baca di akhir
    teks = saran_kapital(teks)                      # perbaiki huruf kapital
    teks = re.sub(r"\s*\(?\s*studi\s+kasus\s*:?\s*(?:pada|di)?\s*([^()]+?)\s*\)?$",
                  r" (Studi Kasus: \1)", teks, flags=re.I)  # studi kasus di akhir judul
    return teks.strip()


def periksa_judul(judul):
    hasil = []
    for nama, fungsi in PEMERIKSAAN:
        keluaran = fungsi(judul)
        if keluaran is None:                       # aturan tidak berlaku
            continue
        status, pesan = keluaran
        hasil.append({"aturan": nama, "status": status, "pesan": pesan})
    return hasil, saran_judul(judul)