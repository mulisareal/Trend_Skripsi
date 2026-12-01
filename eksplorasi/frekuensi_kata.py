import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from inti.preprocessing import hapus_stopword, normalisasi, tokenisasi  # noqa: E402

data = pd.read_csv("data/olahan/skripsi_aspek.csv").fillna("")

df = Counter()
for objek in data["objek"]:
    token = hapus_stopword(tokenisasi(normalisasi(objek)))
    df.update(set(token))          # set(): satu judul dihitung sekali per kata

print(f"Jumlah kata unik : {len(df)}")
print(f"Muncul di 1 judul: {sum(1 for n in df.values() if n == 1)}")
print("\nKata yang muncul di >= 3 judul:")
for kata, n in df.most_common():
    if n < 3:
        break
    print(f"  {kata:<14}{n:>3}  ({n / len(data):.0%})")