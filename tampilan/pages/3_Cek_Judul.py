import sys
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))   # folder petaskripsi
from inti.kemiripan import cek_judul, kesimpulan, siapkan_pembanding  # noqa: E402
from inti.topik import teks_topik  # noqa: E402

st.set_page_config(page_title="Cek Judul · PetaSkripsi", page_icon="🗺️", layout="wide")


# ---------------------------------------------------------------------------
# Bahan (sementara baca file langsung; di Tahap 3 diganti Flask API)
# ---------------------------------------------------------------------------
@st.cache_resource
def muat_bahan():
    data = pd.read_csv("data/olahan/skripsi_token.csv").fillna("")
    bahan = siapkan_pembanding(data)
    model = joblib.load("model/topik.joblib")
    kejenuhan = pd.read_csv("data/olahan/kejenuhan.csv").set_index("topik")
    return bahan, model, kejenuhan


bahan, model, kejenuhan = muat_bahan()

st.title("Cek Judul")
st.write("Ketik rencana judul skripsimu. Sistem akan memecahnya per aspek, lalu "
         "membandingkannya dengan judul-judul yang sudah ada.")

# ---------------------------------------------------------------------------
# Formulir
# ---------------------------------------------------------------------------
with st.form("form_cek"):
    judul = st.text_area("Judul skripsi", height=80)
    kata_kunci = st.text_input("Kata kunci (opsional, pisahkan dengan koma)")
    tombol = st.form_submit_button("Cek judul")

if tombol and judul.strip():
    aspek, tabel = cek_judul(judul, bahan, kata_kunci, n=5)
    status, alasan = kesimpulan(tabel)

    # 1. Kesimpulan
    kotak = {"Sangat mirip": st.error, "Objek pernah diteliti": st.warning,
             "Mirip sebagian": st.info, "Belum ada yang mirip": st.success}
    kotak[status](f"**{status}.** {alasan}")

    # 2. Aspek judul
    st.subheader("Aspek judulmu")
    kol1, kol2, kol3 = st.columns(3)
    kol1.markdown(f"**Metode**  \n{', '.join(aspek['metode']) or '–'}  \n"
                  f"*Keluarga: {', '.join(aspek['keluarga_metode']) or '–'}*")
    kol2.markdown(f"**Studi kasus**  \n{aspek['studi_kasus'] or '–'}")
    kol3.markdown(f"**Objek**  \n{aspek['objek'] or '–'}")

    # 3. Topik & kejenuhan
    X = model["vec"].transform([teks_topik(aspek["objek"], kata_kunci)])
    if X.nnz > 0:
        t = int(model["km"].predict(X)[0])
        info = kejenuhan.loc[t]
        st.markdown(f"**Topik:** {info['nama']} — status **{info['status']}** "
                    f"(indeks {info['indeks']:.3f})")
    else:
        st.markdown("**Topik:** belum ada topik serupa di data.")

    # 4. Judul paling mirip
    st.subheader("5 judul paling mirip")
    skor = st.column_config.ProgressColumn
    st.dataframe(
        tabel[["judul", "tahun", "objek", "metode", "studi_kasus"]],
        hide_index=True,
        column_config={
            "judul": st.column_config.TextColumn("Judul", width="large"),
            "tahun": st.column_config.NumberColumn("Tahun", format="%d", width="small"),
            "objek": skor("Objek", min_value=0, max_value=1, format="%.2f", width="small"),
            "metode": skor("Metode", min_value=0, max_value=1, format="%.2f", width="small"),
            "studi_kasus": skor("Studi kasus", min_value=0, max_value=1, format="%.2f",
                                width="small"),
        },
    )
    st.caption("Diurutkan menurut kemiripan objek. Skor 0–1: makin dekat ke 1 makin mirip. "
               "Studi kasus kosong = salah satu judul tidak menyebut tempat penelitian.")
elif tombol:
    st.warning("Judulnya masih kosong.")