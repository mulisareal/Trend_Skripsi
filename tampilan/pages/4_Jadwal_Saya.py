import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bot"))   # folder petaskripsi/bot
from penyimpanan import FORMAT_WAKTU, daftar_jadwal, pemilik_kode, siapkan_db  # noqa: E402

st.set_page_config(page_title="Jadwal Saya · PetaSkripsi", page_icon="🗺️", layout="wide")
siapkan_db()   # jaga-jaga kalau bot belum pernah dijalankan

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


# ---------------------------------------------------------------------------
# Fungsi bantu (format sama dengan pesan bot)
# ---------------------------------------------------------------------------
def format_waktu(waktu):
    return (f"{HARI[waktu.weekday()]}, {waktu.day} {BULAN[waktu.month - 1]} {waktu.year} "
            f"pukul {waktu:%H.%M}")


def teks_sisa(selisih):
    if selisih.total_seconds() < 0:
        return "sudah lewat"
    if selisih.days >= 1:
        return f"{selisih.days} hari lagi"
    jam, sisa_detik = divmod(selisih.seconds, 3600)
    if jam >= 1:
        return f"{jam} jam lagi"
    return f"{max(sisa_detik // 60, 1)} menit lagi"


def tabel_jadwal(daftar, sekarang):
    return pd.DataFrame([{
        "No": j["id"],
        "Kegiatan": j["kegiatan"],
        "Waktu": format_waktu(j["waktu_dt"]),
        "Sisa waktu": teks_sisa(j["waktu_dt"] - sekarang),
    } for j in daftar])


st.title("Jadwal Saya")
st.write("Jadwal timeline skripsi yang kamu tambahkan lewat bot Telegram PetaSkripsi.")

# ---------------------------------------------------------------------------
# Masuk dengan kode akses dari bot (/web)
# ---------------------------------------------------------------------------
if "kode_jadwal" not in st.session_state:
    st.session_state.kode_jadwal = st.query_params.get("kode", "")

if not st.session_state.kode_jadwal:
    st.info("Kirim **/web** ke bot Telegram PetaSkripsi untuk mendapatkan kode aksesmu.")
    with st.form("form_kode"):
        kode = st.text_input("Kode akses", max_chars=6, placeholder="contoh: K7MQ2P")
        if st.form_submit_button("Lihat jadwal") and kode.strip():
            st.session_state.kode_jadwal = kode.strip().upper()
            st.rerun()
    st.stop()

chat_id = pemilik_kode(st.session_state.kode_jadwal)
if chat_id is None:
    st.error("Kode akses tidak dikenal. Periksa lagi, atau minta kode baru dengan /web di bot.")
    if st.button("Masukkan kode lain"):
        st.session_state.kode_jadwal = ""
        st.query_params.clear()
        st.rerun()
    st.stop()

kol_kiri, kol_kanan = st.columns([1, 1])
if kol_kiri.button("🔄 Muat ulang"):
    st.rerun()
if kol_kanan.button("Keluar"):
    st.session_state.kode_jadwal = ""
    st.query_params.clear()
    st.rerun()

# ---------------------------------------------------------------------------
# Data jadwal (dibaca langsung dari database bot setiap halaman dibuka)
# ---------------------------------------------------------------------------
sekarang = datetime.now()
daftar = daftar_jadwal(chat_id)
for j in daftar:
    j["waktu_dt"] = datetime.strptime(j["waktu"], FORMAT_WAKTU)
mendatang = [j for j in daftar if j["waktu_dt"] >= sekarang]
lewat = [j for j in daftar if j["waktu_dt"] < sekarang][::-1]   # yang terbaru dulu

if not daftar:
    st.warning("Kamu belum punya jadwal 📭  \n"
               "Tambahkan lewat bot, contoh: `/tambah 2026-12-10 09:00 | Bimbingan Bab 2`")
    st.stop()

kol1, kol2, kol3 = st.columns(3)
kol1.metric("Total jadwal", len(daftar))
kol2.metric("Akan datang", len(mendatang))
kol3.metric("Sudah lewat", len(lewat))

if mendatang:
    terdekat = mendatang[0]
    st.success(f"**Berikutnya: {terdekat['kegiatan']}**  \n"
               f"🕒 {format_waktu(terdekat['waktu_dt'])} "
               f"({teks_sisa(terdekat['waktu_dt'] - sekarang)})")

st.subheader("Akan datang")
if mendatang:
    st.dataframe(tabel_jadwal(mendatang, sekarang), hide_index=True, width="stretch")
else:
    st.write("Tidak ada jadwal yang akan datang.")

if lewat:
    with st.expander(f"Sudah lewat ({len(lewat)})"):
        st.dataframe(tabel_jadwal(lewat, sekarang), hide_index=True, width="stretch")

st.caption("Tambah jadwal dengan /tambah dan hapus dengan /hapus <nomor> di bot Telegram.")
