"""
judul.py — aturan penulisan judul skripsi: perbaikan karakter, spasi, deteksi bahasa,
dan huruf kapital (akronim, kata sambung, angka Romawi).

Dipakai oleh scripts/siapkan_data.py (membersihkan data) dan bot Telegram (/format).
"""

import re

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
    "WebQual", "ISO/IEC", "IndoBERT", "GPT", "LLaMA", "e-Learning", "e-Commerce", "UI/UX",  "SIMOBY", "iOS",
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
        elif "(" in awal and ")" in akhir and p.isalpha() and len(p) <= 6:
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

def saran_kapital(judul):
    """Saran penulisan huruf kapital untuk judul apa pun (kapital semua maupun campuran)."""
    judul = rapikan_spasi(perbaiki_encoding(str(judul)))
    kapital_semua = judul == judul.upper()
    hasil = []
    for i, kata in enumerate(judul.split(" ")):
        inti = kata.strip("()[]\"'“”,.:;")
        if inti.upper() in AKRONIM:
            hasil.append(kata.replace(inti, AKRONIM[inti.upper()]))      # akronim yang dikenal
        elif not kapital_semua and len(inti) > 1 and inti.isupper():
            hasil.append(kata)                                           # singkatan buatan penulis
        else:
            hasil.append(_kapital_satu(kata.upper(), i == 0))
    return " ".join(hasil)