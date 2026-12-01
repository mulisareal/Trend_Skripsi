"""
ocr_otomatis.py — Mencari PDF hasil scan secara otomatis, lalu membaca tulisannya dengan OCR.

Alur:
1. Cek setiap PDF di data/mentah/abstrak (cara yang sama dengan Langkah 5d).
2. PDF yang teksnya kurang dari 30 kata dianggap hasil scan.
3. PDF scan diubah menjadi gambar (300 dpi), lalu dibaca oleh Tesseract (bahasa Indonesia + Inggris).
4. Hasilnya disimpan ke data/teks_manual/<nama file>.txt.
   File yang sudah punya .txt dilewati, jadi script aman dijalankan berulang kali.

Kebutuhan:
  - Tesseract terpasang (Windows: installer UB Mannheim, centang bahasa Indonesian)
  - pip install pdfplumber pypdfium2 pytesseract

Cara pakai (dari folder petaskripsi):
  python scripts\\ocr_otomatis.py
"""

import platform
import re
import sys
from pathlib import Path

import pdfplumber
import pypdfium2 as pdfium
import pytesseract

FOLDER_PDF = Path("data/mentah/abstrak")
FOLDER_HASIL = Path("data/teks_manual")
TESSERACT_WINDOWS = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if platform.system() == "Windows" and Path(TESSERACT_WINDOWS).exists():
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_WINDOWS


def cek_tesseract():
    """Pastikan Tesseract terpasang dan punya bahasa Indonesia."""
    try:
        bahasa = pytesseract.get_languages()
    except pytesseract.TesseractNotFoundError:
        sys.exit("Tesseract belum terpasang atau tidak ditemukan.\n"
                 f"Pasang dulu, lalu pastikan ada di: {TESSERACT_WINDOWS}")
    if "ind" not in bahasa:
        sys.exit("Bahasa Indonesia ('ind') belum terpasang di Tesseract.\n"
                 "Ulangi instalasi dan centang 'Indonesian' di bagian Additional language data.")


def adalah_scan(path_pdf):
    """PDF dianggap hasil scan kalau teksnya kurang dari 30 kata."""
    with pdfplumber.open(path_pdf) as pdf:
        jumlah_kata = sum(len((h.extract_text() or "").split()) for h in pdf.pages)
    return jumlah_kata < 30


def ocr_pdf(path_pdf):
    """Ubah setiap halaman jadi gambar, lalu baca tulisannya."""
    pdf = pdfium.PdfDocument(path_pdf)
    teks = []
    for halaman in pdf:
        gambar = halaman.render(scale=300 / 72).to_pil().convert("L")   # 300 dpi, abu-abu
        teks.append(pytesseract.image_to_string(gambar, lang="ind+eng", config="--psm 6"))
    pdf.close()
    return "\f".join(teks)


def main():
    cek_tesseract()
    FOLDER_HASIL.mkdir(parents=True, exist_ok=True)

    semua_pdf = [f for f in sorted(FOLDER_PDF.rglob("*.pdf")) if not f.name.startswith("._")]
    nama_asli = {f.name for f in semua_pdf}
    print(f"Memeriksa {len(semua_pdf)} PDF ...")

    diproses, dilewati = 0, 0
    for f in semua_pdf:
        # Lewati salinan "xxx(1).pdf" kalau file aslinya ada
        asli = re.sub(r"\s*\(\d+\)(?=\.pdf$)", "", f.name)
        if asli != f.name and asli in nama_asli:
            continue

        hasil = FOLDER_HASIL / (f.stem + ".txt")
        if not adalah_scan(f):
            continue
        if hasil.exists():
            print(f"  [lewati] {f.name} (sudah ada .txt)")
            dilewati += 1
            continue

        print(f"  [OCR]    {f.name} ...", end=" ", flush=True)
        teks = ocr_pdf(f)
        hasil.write_text(teks, encoding="utf-8")
        print(f"selesai ({len(teks.split())} kata)")
        diproses += 1

    print(f"\nSelesai: {diproses} PDF di-OCR, {dilewati} dilewati. Hasil ada di {FOLDER_HASIL}")


if __name__ == "__main__":
    main()
