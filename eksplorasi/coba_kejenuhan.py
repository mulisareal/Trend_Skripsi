import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import joblib
import pandas as pd
from inti.kejenuhan import hitung_kohesi, label_kejenuhan

print(label_kejenuhan(1.6), label_kejenuhan(1.0), label_kejenuhan(0.7))

data = pd.read_csv("data/olahan/skripsi_topik.csv").fillna("")
model = joblib.load("model/topik.joblib")
X = model["vec"].transform(data["teks_topik"])
print([round(k, 3) for k in hitung_kohesi(X, data["topik"].values, model["km"])])