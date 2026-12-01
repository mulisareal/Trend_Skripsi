import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Kejenuhan Topik · PetaSkripsi", page_icon="🗺️", layout="wide")

WARNA_STATUS = {"Jenuh": "#dc3c3d", "Wajar": "#9c9c9c", "Peluang": "#0aac23"}
WARNA_BATANG = "#257de0"
WARNA_TEKS = "#666666"


# ---------------------------------------------------------------------------
# Data (sementara baca CSV langsung; di Tahap 3 diganti Flask API)
# ---------------------------------------------------------------------------
@st.cache_data
def muat_data():
    kejenuhan = pd.read_csv("data/olahan/kejenuhan.csv")
    tren = pd.read_csv("data/olahan/tren_tahunan.csv")
    return kejenuhan, tren


kejenuhan, tren = muat_data()

st.title("Kejenuhan Topik")
st.markdown(
    "**Indeks Kejenuhan = (Volume × Tren + Kohesi) / 2**. Setiap komponen dibandingkan "
    "dengan topik *tipikal* (median), jadi topik tipikal bernilai **1**. "
    "Indeks ≥ 1,25 = **Jenuh**, ≤ 0,75 = **Peluang**, di antaranya = **Wajar**."
)

# ---------------------------------------------------------------------------
# Ringkasan status
# ---------------------------------------------------------------------------
kol1, kol2, kol3 = st.columns(3)
for kolom_layar, status in zip([kol1, kol2, kol3], ["Jenuh", "Wajar", "Peluang"]):
    kolom_layar.metric(f"Topik {status}", int((kejenuhan["status"] == status).sum()))
    
# ---------------------------------------------------------------------------
# Grafik indeks per topik
# ---------------------------------------------------------------------------
st.subheader("Indeks kejenuhan per topik")
fig = px.bar(
    kejenuhan, x="indeks", y="nama", color="status", orientation="h",
    text="indeks",
    category_orders={"nama": list(kejenuhan["nama"]), "status": ["Jenuh", "Wajar", "Peluang"]},
    color_discrete_map=WARNA_STATUS,
    hover_data={"jumlah": True, "jumlah_baru": True, "tren": True, "kohesi": True, "nama": False},
    labels={"indeks": "Indeks kejenuhan", "nama": "", "status": "Status",
            "jumlah_baru": "Judul 2 tahun terakhir"},
    height=450,
)
fig.update_traces(texttemplate="%{x:.3f}", textposition="outside")
for batas in (0.75, 1.25):
    fig.add_vline(x=batas, line_dash="dash", line_color=WARNA_TEKS, annotation_text=str(batas))
st.plotly_chart(fig)

st.dataframe(
    kejenuhan[["nama", "jumlah", "jumlah_baru", "tren", "kohesi", "indeks", "status"]],
    hide_index=True,
)
st.caption("Volume = jumlah judul. Tren = porsi judul 2 tahun terakhir dibanding porsi seluruh "
           "data (>1 naik, <1 turun). Kohesi = rata-rata kemiripan judul dengan pusat topiknya.")

# ---------------------------------------------------------------------------
# Tren per tahun
# ---------------------------------------------------------------------------
st.subheader("Tren per tahun")
pilihan = st.selectbox("Pilih topik", options=kejenuhan["topik"],
                       format_func=lambda t: kejenuhan.set_index("topik").loc[t, "nama"])
satu = tren[tren["topik"] == pilihan]
fig_t = px.bar(satu, x="tahun", y="porsi", text="jumlah",
               labels={"porsi": "Porsi dari semua judul tahun itu", "tahun": "Tahun"},
               height=350)
fig_t.update_traces(marker_color=WARNA_BATANG, texttemplate="%{text} judul", textposition="outside")
fig_t.update_yaxes(tickformat=".0%")
fig_t.update_xaxes(dtick=1)
st.plotly_chart(fig_t)
st.caption("Tinggi batang = persentase dari seluruh judul pada tahun itu (karena jumlah skripsi "
           "per tahun berbeda-beda). Angka di atas batang = jumlah judul.")