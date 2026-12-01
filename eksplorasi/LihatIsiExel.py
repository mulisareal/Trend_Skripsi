import re
from pathlib import Path

import pandas as pd
import pdfplumber

# ===== 5a. Lihat isi Excel =====
print("===== 5a. ISI EXCEL =====")
df = pd.read_excel("data/mentah/dataAbstrak.xlsx")
print(df.columns.tolist())
print(df.head(3))

# ===== 5b. Cocokkan file PDF dengan NIM =====
print("\n===== 5b. PDF -> NIM =====")
for f in sorted(Path("data/mentah/abstrak").glob("*.pdf"))[:5]:
    m = re.search(r"_(\d{8,})(?:\(\d+\))?\.pdf$", f.name)
    print(f.name, "->", m.group(1) if m else "NIM tidak ketemu")

# ===== 5c. Baca isi satu PDF =====
print("\n===== 5c. ISI SATU PDF =====")
with pdfplumber.open("data/mentah/abstrak/abstrak_bagus yoga pradisetya_19537144007.pdf") as pdf:
    teks = "\n".join(h.extract_text(x_tolerance=1.5) or "" for h in pdf.pages)
print(teks[:1500])

# ===== 5d. Cari PDF hasil scan =====
print("\n===== 5d. PDF HASIL SCAN =====")
for f in sorted(Path("data/mentah/abstrak").glob("*.pdf")):
    if f.name.startswith("._"):
        continue
    with pdfplumber.open(f) as pdf:
        n = sum(len((h.extract_text() or "").split()) for h in pdf.pages)
    if n < 30:
        print("SCAN:", f.name)
        

#pencocokan nim dari file dengan daftar yang ada di exel
# 1. Ambil NIM dari Excel
df = pd.read_excel("data/mentah/dataAbstrak.xlsx")
df = df[pd.to_numeric(df["NIM"], errors="coerce").notna()]     # buang baris sub-judul
nim_excel = set(df["NIM"].astype("int64").astype(str))          # ubah ke teks
print("NIM di Excel     :", len(nim_excel))

# 2. Ambil NIM dari nama file PDF
nim_file = {}
for f in Path("data/mentah/abstrak").glob("*.pdf"):
    if f.name.startswith("._"):
        continue
    m = re.search(r"_(\d{8,})(?:\(\d+\))?\.pdf$", f.name)
    if m:
        nim_file.setdefault(m.group(1), []).append(f.name)
print("NIM di nama file :", len(nim_file))

# 3. Bandingkan keduanya
cocok = nim_excel & set(nim_file)
print("Cocok            :", len(cocok))
print("Ada di Excel, tidak ada PDF-nya :", sorted(nim_excel - set(nim_file)))
print("Ada PDF-nya, tidak ada di Excel :", sorted(set(nim_file) - nim_excel))
print("NIM dengan lebih dari 1 file    :", {nim: daftar for nim, daftar in nim_file.items() if len(daftar) > 1})