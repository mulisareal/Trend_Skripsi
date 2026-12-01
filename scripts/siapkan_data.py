"""
siapkan_data.py — Tahap 1 PetaSkripsi: menggabungkan dan membersihkan data skripsi.

Masukan:
  - Excel dari prodi (kolom: NIM, Nama, Judul, Tanggal Bebas Pustaka)
  - Folder berisi PDF abstrak, nama file mengandung NIM
    (contoh: abstrak_nama mahasiswa_19537144012.pdf)
  - (opsional) Folder teks_manual/: berisi .txt dengan nama yang sama seperti PDF,
    dipakai untuk PDF hasil scan yang teksnya diambil dengan OCR atau diketik manual.

Keluaran:
  - data/olahan/skripsi_bersih.csv  (+ .xlsx)  -> TANPA nama & NIM, dipakai aplikasi
  - data/rahasia/peta_id_nim.csv               -> id <-> NIM & nama, JANGAN di-upload
  - data/olahan/laporan_pembersihan.txt        -> ringkasan & daftar yang perlu dicek

Cara pakai (dari folder utama proyek):
  python scripts/siapkan_data.py --excel data/mentah/dataAbstrak.xlsx --pdf data/mentah/abstrak
"""

import argparse
import re
from collections import Counter
from pathlib import Path

import pandas as pd
import pdfplumber

# ---------------------------------------------------------------------------
# Pola-pola regex
# ---------------------------------------------------------------------------
RE_NIM_FILE = re.compile(r"_(\d{8,})(?:\s*\((\d+)\))?\.pdf$", re.I)
RE_HEADER_ABSTRAK = re.compile(r"^(?:abstrak|intisari)\s*:?$", re.I)
RE_HEADER_ABSTRACT = re.compile(r"^abstract\s*:?$", re.I)
# Label kata kunci harus diikuti ':' / '.' atau ditulis berhuruf kapital ("Kata Kunci ..."),
# supaya kalimat biasa seperti "... dengan kata kunci “boikot” ..." tidak dianggap label.
RE_KATA_KUNCI = re.compile(r"^(?:(?i:kata[\s-]*kunci)\s*[:.]|Kata\s*Kunci\b)\s*(.*)$")
RE_KEYWORDS = re.compile(r"^(?:(?i:key\s*words?)\s*[:.]|Key\s*[Ww]ords?\b)\s*(.*)$")
RE_NOMOR_HALAMAN = re.compile(r"^(?:[ivxlcdm]{1,6}|\d{1,3})$", re.I)
RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")   # email asli, bukan @akun_instagram
RE_ANGKA_PANJANG = re.compile(r"\b\d{10,}\b")     # NIM / NIP / nomor identitas lain
# Baris yang PASTI identitas (untuk membuang kop di awal isi abstrak)
RE_IDENTITAS_KUAT = re.compile(r"^(?:oleh|by)\s*:?(?:\s+\S+){0,5}\s*$|^nim\b|\bnim[\s.:]*\d|e-?mail", re.I)
# Kop gaya sitasi: "Nama: Judul. Skripsi. Yogyakarta: Fakultas Teknik, UNY, 2023."
RE_SITASI = re.compile(r"\bskripsi\s*\.|\btugas akhir skripsi\b|^[\w\s,]{0,30}\b(?:19|20)\d{2}\.?$|^\w+\s*:\s*(?:fakultas|universitas|program studi|jurusan)\b", re.I)
# Baris kop sampul yang kadang ikut di awal (dicek hanya untuk baris pendek)
RE_KOP = re.compile(r"^(?:tugas akhir|skripsi|fakultas|universitas|program studi|jurusan|yogyakarta|"
                    r"faculty|university)\b|^(?:19|20)\d{2}$", re.I)
RE_IDENTITAS = re.compile(
    r"^(?:oleh|by)\b|\bnim\b|\bnip\b|e-?mail|@|universitas|university|fakultas|faculty|"
    r"program studi|study program|jurusan|pembimbing|supervisor",
    re.I,
)

KATA_ID = {"dan", "yang", "untuk", "dengan", "pada", "di", "ke", "dari", "sistem", "berbasis",
           "pengembangan", "analisis", "menggunakan", "aplikasi", "media", "pembelajaran",
           "rancang", "bangun", "terhadap", "sebagai", "implementasi", "penerapan",
           "perancangan", "metode", "melalui", "klasifikasi", "deteksi", "prediksi"}
KATA_EN = {"of", "the", "and", "for", "using", "based", "on", "in", "system", "development",
           "analysis", "application", "design", "with", "towards", "through", "its", "an",
           "a", "improving", "enhancing", "performance", "detection", "prediction", "via"}

# Untuk merapikan judul yang ditulis KAPITAL SEMUA
KATA_SAMBUNG = {"dan", "di", "ke", "dari", "untuk", "pada", "dengan", "yang", "atau",
                "terhadap", "sebagai", "dalam", "oleh", "serta", "bagi", "melalui", "antara",
                "of", "the", "and", "for", "in", "on", "at", "to", "a", "an", "with", "by",
                "as", "into", "via", "towards"}
AKRONIM = {a.upper(): a for a in [
    "UNY", "YOLO", "ISO", "IEC", "UI", "UX", "AI", "IoT", "API", "SFIA", "SUS", "UEQ",
    "ADDIE", "R&D", "UMKM", "TOPSIS", "SAW", "AHP", "BERT", "IndoBERT", "LSTM", "DIY",
    "ABA", "QR", "AR", "VR", "MAUT", "ARIMA", "SARIMA", "EDA", "OKR", "KPI", "UAT",
    "MOORA", "ELECTRE", "WASPAS", "OLAP", "ERD", "UML", "IndoBERTweet", "GIS", "YOLOv5",
    "YOLOv8", "ReactJS", "React.js", "Next.js", "Node.js", "Vue.js", "Laravel", "Flutter",
    "Figma", "TensorFlow", "PyTorch", "OpenCV", "ESP32", "ESP8266", "LoRa", "LoRaWAN",
    "WhatsApp", "YouTube", "TikTok", "Instagram", "Shopee", "Tokopedia",
    "SMA", "SMAN", "SMKN", "SMPN", "SD", "SDN", "MI", "MTs", "PAUD", "VAPT", "RAG", "BISINDO",
    "SEO", "AIDA", "RAD", "IPA", "EUCS", "TAM", "UTAUT", "PIECES", "SIAKAD", "BUMDes", "KPU",
    "BSI", "BYOND", "SIJA", "MIDI", "ERP", "OWASP", "UIN", "UKM", "IS", "McLean", "DeLone",
    "WebQual", "ISO/IEC", "IndoBERT", "GPT", "LLaMA", "e-Learning", "e-Commerce", "UI/UX",
]}
ROMAWI = {"II", "III", "IV", "VI", "VII", "VIII", "IX", "XI", "XII"}


# ---------------------------------------------------------------------------
# Fungsi bantu teks
# ---------------------------------------------------------------------------
MOJIBAKE = {"â€œ": "“", "â€\x9d": "”", "â€™": "’", "â€˜": "‘", "â€“": "–", "â€”": "—", "â€¦": "…",
            "Ã\x8f": "Ï", "Ã¯": "ï", "Ã©": "é", "Ã‰": "É"}


def perbaiki_encoding(teks):
    """Perbaiki karakter rusak seperti 'TEAMâ€™S' -> 'TEAM’S' (salah baca UTF-8 sebagai cp1252)."""
    if not isinstance(teks, str):
        return teks
    for rusak, benar in MOJIBAKE.items():
        teks = teks.replace(rusak, benar)
    if "â€" in teks or "Ã" in teks:
        try:
            return teks.encode("cp1252").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    return teks


def rapikan_spasi(teks):
    teks = teks.replace(" ", " ").replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", teks).strip()


def bahasa_judul(judul):
    judul = re.sub(r"\([^)]*\)", " ", judul)          # abaikan isi kurung, mis. "(Skills Framework for the ...)"
    kata = re.findall(r"[a-z]+", judul.lower())
    skor_id = sum(k in KATA_ID for k in kata)
    skor_en = sum(k in KATA_EN for k in kata)
    return "en" if skor_en > skor_id else "id"


def _kapital_satu(kata, pertama):
    """Ubah satu kata KAPITAL menjadi bentuk judul yang wajar."""
    m = re.match(r"^([^\w&]*)([\w&.+'/-]*?)([^\w&]*)$", kata)
    if not m:
        return kata
    awal, inti, akhir = m.groups()
    if not inti:
        return kata
    bagian = []
    for i, p in enumerate(re.split(r"([-/])", inti)):
        if p in "-/":
            bagian.append(p)
            continue
        besar = p.upper()
        if besar in AKRONIM:
            bagian.append(AKRONIM[besar])
        elif "(" in awal and p.isalpha() and len(p) <= 6:
            bagian.append(besar)                       # singkatan dalam kurung, mis. (RAG)
        elif besar in ROMAWI or any(c.isdigit() for c in p) or (len(p) >= 2 and not re.search(r"[AIUEO]", besar)):
            bagian.append(besar)                       # SMK, CNN, MQTT, ISO25010, CS6
        elif p.lower() in KATA_SAMBUNG and not (pertama and i == 0):
            bagian.append(p.lower())
        else:
            bagian.append(p[:1].upper() + p[1:].lower())
    return awal + "".join(bagian) + akhir


def rapikan_judul(judul):
    """Judul KAPITAL SEMUA diubah ke format judul; judul huruf campuran dibiarkan."""
    judul = rapikan_spasi(perbaiki_encoding(str(judul)))
    if judul != judul.upper():
        return judul
    return " ".join(_kapital_satu(k, i == 0) for i, k in enumerate(judul.split(" ")))


def gabung_baris(baris):
    """Gabungkan baris-baris menjadi paragraf; sambung kata yang terpotong tanda '-'."""
    teks = ""
    for b in baris:
        if not b:
            continue
        if teks.endswith("-") and b[:1].islower():
            teks = teks[:-1] + b
        else:
            teks = (teks + " " + b) if teks else b
    return rapikan_spasi(teks)


def hapus_identitas(teks, nama, nim):
    """Buang nama mahasiswa, NIM, email, dan deretan angka panjang dari teks."""
    if nama:
        teks = re.sub(re.escape(nama), " ", teks, flags=re.I)
    if nim:
        teks = teks.replace(str(nim), " ")
    teks = RE_EMAIL.sub(" ", teks)
    teks = RE_ANGKA_PANJANG.sub(" ", teks)
    teks = re.sub(r"\bNIM\b\.?\s*:?", " ", teks)
    return rapikan_spasi(teks)


def adalah_identitas(baris, nama):
    if RE_IDENTITAS.search(baris) or RE_ANGKA_PANJANG.fullmatch(baris.strip(" .")):
        return True
    if nama and nama.lower() in baris.lower():
        return True
    depan = nama.split()[0].lower() if nama else ""
    return bool(depan and len(depan) > 3 and re.search(rf"\b{re.escape(depan)}\d", baris.lower()))  # "Haitsam1, Nurkhamid2"


# ---------------------------------------------------------------------------
# Membaca PDF dan mengurai abstrak
# ---------------------------------------------------------------------------
def ambil_teks_pdf(path, folder_manual):
    """Teks dari teks_manual/ (kalau ada), kalau tidak dari PDF."""
    if folder_manual:
        manual = Path(folder_manual) / (path.stem + ".txt")
        if manual.exists():
            return manual.read_text(encoding="utf-8", errors="replace"), "ocr/manual"
    with pdfplumber.open(path) as pdf:
        # x_tolerance=1.5: mencegah kata-kata menempel ("anggotaTVKampus...") pada PDF berspasi rapat
        teks = "\n".join((hal.extract_text(x_tolerance=1.5) or "") for hal in pdf.pages)
    if len(teks.split()) < 30:
        return "", "perlu_ocr"
    return teks, "pdf"


def _potong_bagian(baris, i_mulai, nama):
    """Ambil isi abstrak + kata kunci mulai dari baris setelah header."""
    isi, kata_kunci = [], ""
    j = i_mulai
    while j < len(baris):
        b = baris[j]
        m_kk = RE_KATA_KUNCI.match(b) or RE_KEYWORDS.match(b)
        if m_kk:
            kk = [m_kk.group(1)]
            k = j + 1
            while k < len(baris) and len(kk) < 4:
                nb = baris[k]
                if (not nb or RE_NOMOR_HALAMAN.match(nb) or RE_HEADER_ABSTRACT.match(nb)
                        or adalah_identitas(nb, nama) or (nb.isupper() and len(nb) > 15)):
                    break
                kk.append(nb)
                k += 1
            kata_kunci = gabung_baris(kk)
            break
        if RE_HEADER_ABSTRACT.match(b):
            break                                    # sampai di abstrak bahasa Inggris
        if RE_HEADER_ABSTRAK.match(b):
            j += 1
            continue                                 # kop "ABSTRAK" yang berulang, lewati
        if not RE_NOMOR_HALAMAN.match(b):
            isi.append(b)
        j += 1

    # Kalau beberapa baris pertama masih berisi judul/identitas (format: header dulu), buang
    def kop(b):
        pendek = len(b.split()) <= 6 and not b.endswith(".")
        return (RE_IDENTITAS_KUAT.search(b) or RE_EMAIL.search(b) or RE_ANGKA_PANJANG.fullmatch(b.strip(" ."))
                or (nama and b.lower().startswith(nama.lower())) or RE_SITASI.search(b)
                or (pendek and (RE_KOP.search(b) or RE_IDENTITAS.search(b))))
    awal = [i for i, b in enumerate(isi[:8]) if kop(b)]
    if awal:
        isi = isi[awal[-1] + 1:]
    return isi, kata_kunci


def _judul_sebelum(baris, i_header, nama):
    """Ambil judul dengan membaca mundur dari header ABSTRAK:
    lewati baris identitas (NIM, nama, 'Oleh'), lalu kumpulkan baris judul di atasnya."""
    judul = []
    for b in reversed(baris[:i_header]):
        if not b:
            if judul:
                break
            continue
        if adalah_identitas(b, nama):
            if judul:
                break
            continue
        if (RE_NOMOR_HALAMAN.match(b) or RE_HEADER_ABSTRAK.match(b) or RE_HEADER_ABSTRACT.match(b)
                or RE_KATA_KUNCI.match(b) or RE_KEYWORDS.match(b)
                or (b.endswith(".") and not b.isupper()) or len(judul) >= 6):
            break
        judul.insert(0, b)
    return rapikan_spasi(" ".join(judul))


def urai_abstrak(teks, nama, nim):
    """Pisahkan judul (versi PDF), isi abstrak bahasa Indonesia, dan kata kunci.

    Header 'ABSTRAK' bisa muncul lebih dari sekali (misalnya sebagai kop halaman),
    jadi dipilih header pertama yang benar-benar diikuti isi abstrak (>= 30 kata).
    Kalau tidak ada abstrak bahasa Indonesia, dipakai abstrak bahasa Inggris.
    """
    baris = [rapikan_spasi(b) for b in teks.replace("\f", "\n").split("\n")]
    hasil = {"judul_pdf": "", "abstrak": "", "kata_kunci": "", "bahasa_abstrak": ""}

    for pola, bahasa in [(RE_HEADER_ABSTRAK, "id"), (RE_HEADER_ABSTRACT, "en")]:
        for i_header in [i for i, b in enumerate(baris) if pola.match(b)]:
            isi, kata_kunci = _potong_bagian(baris, i_header + 1, nama)
            abstrak = hapus_identitas(gabung_baris(isi), nama, nim)
            if len(abstrak.split()) >= 30:
                hasil.update(
                    judul_pdf=_judul_sebelum(baris, i_header, nama),
                    abstrak=abstrak,
                    kata_kunci=hapus_identitas(kata_kunci, nama, nim).strip(" .;,"),
                    bahasa_abstrak=bahasa,
                )
                return hasil
    return hasil


# ---------------------------------------------------------------------------
# Program utama
# ---------------------------------------------------------------------------
def baca_excel(path):
    df = pd.read_excel(path, header=0)
    df = df[pd.to_numeric(df["NIM"], errors="coerce").notna()].copy()   # buang baris sub-header
    df["NIM"] = df["NIM"].astype("int64").astype(str)
    df["Nama"] = df["Nama"].astype(str).map(rapikan_spasi)
    df["Judul"] = df["Judul"].astype(str).map(lambda j: rapikan_spasi(perbaiki_encoding(j)))
    df["tahun"] = pd.to_datetime(df["Tanggal Bebas Pustaka"], errors="coerce").dt.year
    return df.reset_index(drop=True)


def cari_pdf(folder):
    """Peta NIM -> file PDF. File cadangan seperti 'xxx(1).pdf' hanya dipakai kalau tidak ada yang asli."""
    peta = {}
    for f in sorted(Path(folder).rglob("*.pdf")):
        if f.name.startswith("._"):
            continue                                   # file sampah dari macOS
        m = RE_NIM_FILE.search(f.name)
        if not m:
            continue
        nim, salinan = m.group(1), m.group(2)
        if nim not in peta or (peta[nim][1] and not salinan):
            peta[nim] = (f, salinan)
    return {nim: f for nim, (f, _) in peta.items()}


def main():
    ap = argparse.ArgumentParser(description="Gabungkan & bersihkan data skripsi (Tahap 1 PetaSkripsi)")
    ap.add_argument("--excel", default="data/mentah/dataAbstrak.xlsx")
    ap.add_argument("--pdf", default="data/mentah/abstrak")
    ap.add_argument("--manual", default="data/teks_manual")
    ap.add_argument("--keluar", default="data/olahan")
    ap.add_argument("--rahasia", default="data/rahasia")
    args = ap.parse_args()

    df = baca_excel(args.excel)
    peta_pdf = cari_pdf(args.pdf)
    print(f"Excel: {len(df)} judul | PDF ditemukan untuk {len(peta_pdf)} NIM")

    baris_bersih, baris_rahasia, perlu_cek = [], [], []
    for idx, r in df.iterrows():
        id_ = idx + 1
        catatan = []
        f = peta_pdf.get(r["NIM"])
        hasil = {"judul_pdf": "", "abstrak": "", "kata_kunci": "", "bahasa_abstrak": ""}
        sumber = "tidak_ada_pdf"
        if f:
            teks, sumber = ambil_teks_pdf(f, args.manual)
            if teks:
                hasil = urai_abstrak(teks, r["Nama"], r["NIM"])

        # Pilih judul: judul Excel (resmi), kecuali berbahasa Inggris dan PDF punya versi Indonesia
        bhs_excel = bahasa_judul(r["Judul"])
        judul = r["Judul"]
        if bhs_excel == "en":
            if hasil["judul_pdf"] and bahasa_judul(hasil["judul_pdf"]) == "id":
                judul = hasil["judul_pdf"]
                catatan.append("judul Indonesia diambil dari PDF (judul Excel berbahasa Inggris)")
            else:
                catatan.append("judul berbahasa Inggris, versi Indonesia tidak ditemukan")

        n_kata = len(hasil["abstrak"].split())
        if sumber == "perlu_ocr":
            catatan.append("PDF hasil scan, perlu OCR (taruh .txt di folder teks_manual)")
        elif sumber == "ocr/manual":
            catatan.append("teks dari OCR/manual")
        if sumber == "tidak_ada_pdf":
            catatan.append("file PDF tidak ditemukan")
        if f and not hasil["abstrak"]:
            catatan.append("bagian ABSTRAK tidak ditemukan")
        elif hasil["bahasa_abstrak"] == "en":
            catatan.append("hanya ada abstrak bahasa Inggris")
        elif 0 < n_kata < 80:
            catatan.append("abstrak pendek (<80 kata), cek manual")
        if hasil["abstrak"] and not hasil["kata_kunci"]:
            catatan.append("kata kunci tidak ditemukan")

        baris_bersih.append({
            "id": id_,
            "judul": rapikan_judul(judul),
            "judul_excel": r["Judul"],
            "tahun": int(r["tahun"]) if pd.notna(r["tahun"]) else None,
            "abstrak": hasil["abstrak"],
            "kata_kunci": hasil["kata_kunci"],
            "bahasa_abstrak": hasil["bahasa_abstrak"],
            "jumlah_kata_abstrak": n_kata,
            "sumber_teks": sumber,
            "catatan": "; ".join(catatan),
        })
        baris_rahasia.append({"id": id_, "nim": r["NIM"], "nama": r["Nama"], "file_pdf": f.name if f else ""})
        if any(c for c in catatan if c != "teks dari OCR/manual"):
            perlu_cek.append((id_, rapikan_judul(judul)[:70], "; ".join(catatan)))   # judul yang DIPAKAI

    keluar = Path(args.keluar)
    rahasia = Path(args.rahasia)
    keluar.mkdir(parents=True, exist_ok=True)
    rahasia.mkdir(parents=True, exist_ok=True)

    bersih = pd.DataFrame(baris_bersih)
    bersih.to_csv(keluar / "skripsi_bersih.csv", index=False, encoding="utf-8-sig")
    bersih.to_excel(keluar / "skripsi_bersih.xlsx", index=False)
    pd.DataFrame(baris_rahasia).to_csv(rahasia / "peta_id_nim.csv", index=False, encoding="utf-8-sig")

    # Laporan
    ada = bersih[bersih["abstrak"] != ""]
    lap = [
        "LAPORAN PEMBERSIHAN DATA PETASKRIPSI",
        "=" * 40,
        f"Total judul               : {len(bersih)}",
        f"Abstrak berhasil diambil  : {len(ada)}",
        f"  - dari PDF teks         : {(ada['sumber_teks'] == 'pdf').sum()}",
        f"  - dari OCR/manual       : {(ada['sumber_teks'] == 'ocr/manual').sum()}",
        f"Kata kunci ditemukan      : {(bersih['kata_kunci'] != '').sum()}",
        f"Panjang abstrak (kata)    : min {ada['jumlah_kata_abstrak'].min()}, "
        f"rata-rata {ada['jumlah_kata_abstrak'].mean():.0f}, maks {ada['jumlah_kata_abstrak'].max()}",
        "",
        "Sebaran per tahun (tahun bebas pustaka):",
        *[f"  {t}: {n}" for t, n in sorted(Counter(bersih["tahun"]).items())],
        "",
        f"Perlu dicek ({len(perlu_cek)}):",
        *[f"  [id {i}] {j} -> {c}" for i, j, c in perlu_cek],
    ]
    (keluar / "laporan_pembersihan.txt").write_text("\n".join(lap), encoding="utf-8")
    print("\n".join(lap))
    print(f"\nTersimpan: {keluar / 'skripsi_bersih.csv'}  |  {rahasia / 'peta_id_nim.csv'} (RAHASIA)")


if __name__ == "__main__":
    main()
