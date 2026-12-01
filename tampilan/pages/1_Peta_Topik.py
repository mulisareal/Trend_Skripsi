import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Peta Topik · PetaSkripsi", page_icon="🗺️", layout="wide")

WARNA_SOROT = "#257de0"   # biru: topik yang dipilih
WARNA_LAIN = "#cfcfcf"    # abu-abu: topik lain
WARNA_TEKS = "#666666"    # abu tua: label & garis bantu


# ---------------------------------------------------------------------------
# Data (sementara baca CSV langsung; di Tahap 3 diganti Flask API)
# ---------------------------------------------------------------------------
@st.cache_data
def muat_data():
    data = pd.read_csv("data/olahan/skripsi_topik.csv").fillna("")
    topik = pd.read_csv("data/olahan/topik.csv")
    evaluasi = pd.read_csv("data/olahan/evaluasi_k.csv")
    nama = dict(zip(topik["topik"], topik["nama"]))
    nama[-1] = "Tidak terkelompok"
    data["nama_topik"] = data["topik"].map(nama)
    return data, topik, evaluasi


data, topik, evaluasi = muat_data()
k_dipakai = len(topik)

st.title("Peta Topik Skripsi")
st.caption("Sementara membaca file CSV langsung. Di Tahap 3 akan diganti dengan Flask API.")

# ---------------------------------------------------------------------------
# Ringkasan angka
# ---------------------------------------------------------------------------
sil = evaluasi.loc[evaluasi["k"] == k_dipakai, "silhouette"].iloc[0]
kol1, kol2, kol3, kol4 = st.columns(4)
kol1.metric("Jumlah judul", len(data))
kol2.metric("Jumlah topik (k)", k_dipakai)
kol3.metric("Silhouette", f"{sil:.3f}")
kol4.metric("Tidak terkelompok", int((data["topik"] == -1).sum()))

# ---------------------------------------------------------------------------
# Peta sebaran judul
# ---------------------------------------------------------------------------
st.subheader("Peta sebaran judul")
pilihan = st.selectbox(
    "Sorot topik",
    options=topik["topik"],
    format_func=lambda t: f"{t}. {topik.loc[t, 'nama']} ({topik.loc[t, 'jumlah']} judul)",
)
nama_pilihan = topik.loc[pilihan, "nama"]
warnai_semua = st.toggle("Warnai semua topik")

if warnai_semua:
    # Mode 1: setiap topik punya warna sendiri (topik 0 -> warna ke-0, dst.)
    peta_warna = dict(zip(topik["nama"], px.colors.qualitative.D3))
    peta_warna["Tidak terkelompok"] = "black"
    fig = px.scatter(
        data, x="x", y="y", color="nama_topik",
        hover_name="judul",
        hover_data={"tahun": True, "x": False, "y": False},
        category_orders={"nama_topik": list(topik["nama"]) + ["Tidak terkelompok"]},
        color_discrete_map=peta_warna,
        labels={"nama_topik": "Topik", "tahun": "Tahun"},
        height=600,
    )
else:
    # Mode 2: hanya topik pilihan yang berwarna, sisanya abu-abu
    data["warna"] = "Topik lain"
    data.loc[data["topik"] == pilihan, "warna"] = nama_pilihan
    fig = px.scatter(
        data, x="x", y="y", color="warna",
        hover_name="judul",
        hover_data={"nama_topik": True, "tahun": True, "warna": False, "x": False, "y": False},
        category_orders={"warna": ["Topik lain", nama_pilihan]},
        color_discrete_map={"Topik lain": WARNA_LAIN, nama_pilihan: WARNA_SOROT},
        labels={"nama_topik": "Topik", "tahun": "Tahun"},
        height=600,
    )

fig.update_traces(marker=dict(size=10, line=dict(width=1.5, color="white")))

# Nomor topik di tengah (median) setiap gerombolan
for _, baris in topik.iterrows():
    anggota = data[data["topik"] == baris["topik"]]
    fig.add_annotation(
        x=anggota["x"].median(), y=anggota["y"].median(), text=str(baris["topik"]),
        showarrow=False, font=dict(size=14, color=WARNA_TEKS), bgcolor="rgba(255,255,255,0.8)",
    )

fig.update_xaxes(visible=False)
fig.update_yaxes(visible=False)
fig.update_layout(legend_title_text="", legend_itemclick=False, legend_itemdoubleclick=False)
st.plotly_chart(fig)
st.caption("Satu titik = satu judul. Angka = nomor topik di tengah gerombolannya. Posisi dari "
           "t-SNE: judul yang mirip berdekatan. Jarak antargerombolan dan sumbu tidak bermakna. "
           "Arahkan kursor ke titik untuk melihat judulnya. Klik dua kali pada peta untuk "
           "mengembalikan tampilan setelah di-zoom.")

# ---------------------------------------------------------------------------
# Judul pada topik yang disorot
# ---------------------------------------------------------------------------
st.markdown(f"**Kata khas topik {pilihan}:** {topik.loc[pilihan, 'kata_teratas']}")
st.dataframe(
    data.loc[data["topik"] == pilihan, ["judul", "tahun", "metode", "studi_kasus"]],
    hide_index=True,
)

# ---------------------------------------------------------------------------
# Grafik pemilihan k
# ---------------------------------------------------------------------------
st.subheader(f"Mengapa {k_dipakai} topik?")
grafik = [
    ("inertia", "Elbow (inertia)"),
    ("silhouette", "Silhouette: makin tinggi makin baik"),
    ("dbi", "DBI: makin rendah makin baik"),
]
for kolom_layar, (kolom, judul) in zip(st.columns(3), grafik):
    fig_k = px.line(evaluasi, x="k", y=kolom, markers=True, title=judul, height=320)
    fig_k.update_traces(line=dict(width=2, color=WARNA_SOROT), marker=dict(size=8))
    fig_k.add_vline(x=k_dipakai, line_dash="dash", line_color=WARNA_TEKS,
                    annotation_text=f"k = {k_dipakai}")
    kolom_layar.plotly_chart(fig_k)
st.caption("Garis putus-putus = k yang dipakai: silhouette tertinggi dengan syarat setiap topik "
           "minimal 5 judul. Elbow tidak menunjukkan siku yang jelas.")

