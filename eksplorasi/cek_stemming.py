import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from inti.preprocessing import _STEMMER, hapus_stopword, normalisasi, stem, tokenisasi  # noqa: E402

data = pd.read_csv("data/olahan/skripsi_aspek.csv").fillna("")

kosakata = set()
for objek in data["objek"]:
    kosakata.update(hapus_stopword(tokenisasi(normalisasi(objek))))

berubah = sorted(k for k in kosakata if _STEMMER.stem(k) != k)
print(f"{len(berubah)} dari {len(kosakata)} kata diubah oleh Sastrawi\n")
print(f"  {'kata':<18}{'sastrawi':<14}dipakai")
for kata in berubah:
    asli = _STEMMER.stem(kata)
    dipakai = stem([kata])[0]
    tanda = "  *" if dipakai != asli else ""
    print(f"  {kata:<18}{asli:<14}{dipakai}{tanda}")