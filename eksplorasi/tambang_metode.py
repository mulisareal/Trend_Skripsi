"""
tambang_metode.py — Mencari kandidat nama metode dari kata kunci dan abstrak.
Hasilnya dipakai sebagai bahan menyusun inti/kamus_metode.json.

Cara pakai (dari folder petaskripsi):
  python eksplorasi\\tambang_metode.py
"""

import re
from collections import Counter
import pandas as pd

b = pd.read_csv("data/olahan/skripsi_bersih.csv")

# 1) Kata kunci: dipisah koma/titik koma
kk = Counter()
for teks in b["kata_kunci"].dropna():
    for k in re.split(r"[;,]", teks):
        k = k.strip(" .").lower()
        if k:
            kk[k] += 1
print("== 40 kata kunci tersering ==")
for k, n in kk.most_common(40):
    print(f"  {n:3}  {k}")

# 2) Frasa setelah kata 'metode/algoritma/model/...' di abstrak
pola = re.compile(r"\b(?:metode|algoritma|model|framework|pendekatan|teknik)\s+"
                  r"((?:[A-Z][\w.+-]*|\([A-Z]+\))(?:\s+(?:[A-Z][\w.+-]*|\([A-Z]+\))){0,4})")
frasa = Counter()
for teks in b["abstrak"]:
    for m in pola.finditer(teks):
        frasa[m.group(1).strip()] += 1
print("\n== 40 frasa setelah 'metode/algoritma/model/...' ==")
for f, n in frasa.most_common(40):
    print(f"  {n:3}  {f}")
