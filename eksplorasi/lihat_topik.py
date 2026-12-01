import pandas as pd

data = pd.read_csv("data/olahan/skripsi_topik.csv").fillna("")
topik = pd.read_csv("data/olahan/topik.csv")

for _, t in topik.iterrows():
    print(f"\n=== Topik {t['topik']} ({t['jumlah']} judul): {t['kata_teratas']}")
    for judul in data.loc[data["topik"] == t["topik"], "judul"]:
        print("   -", judul[:90])

print("\n=== Tidak terkelompok (-1)")
for judul in data.loc[data["topik"] == -1, "judul"]:
    print("   -", judul[:90])