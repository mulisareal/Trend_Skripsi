"""
bot.py — Bot Telegram PetaSkripsi (Praktik Scripting Language).

Perintah:
  /start, /help  : sapaan dan daftar perintah
  /format        : memeriksa format penulisan judul skripsi
  /tambah        : menambah jadwal timeline skripsi
  /jadwal        : melihat jadwal timeline milik sendiri
  /hapus         : menghapus jadwal
  /web           : kode akses untuk melihat jadwal di web (/web baru = ganti kode)
Bot otomatis mengingatkan 1 hari dan 1 jam sebelum jadwal.

Cara menjalankan (dari folder petaskripsi):
  python bot\\bot.py
"""

import os
import re
import sys
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

import telebot
from dotenv import load_dotenv

FOLDER_PROYEK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FOLDER_PROYEK))
from inti.format_judul import periksa_judul  # noqa: E402
from penyimpanan import (FORMAT_WAKTU, daftar_jadwal, hapus_jadwal,  # noqa: E402
                         jadwal_mendatang, kode_web, siapkan_db, tambah_jadwal,
                         tandai_terkirim)

# ---------------------------------------------------------------------------
# Token & objek bot
# ---------------------------------------------------------------------------
load_dotenv(FOLDER_PROYEK / ".env")
TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TOKEN:
    sys.exit("TELEGRAM_TOKEN belum diisi di file .env")

bot = telebot.TeleBot(TOKEN)
siapkan_db()

CEK_SETIAP = 60            # detik: seberapa sering pengingat diperiksa
IKON = {"ok": "✅", "perlu": "⚠️", "info": "ℹ️"}
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

TEKS_BANTUAN = (
    "Halo! Aku bot PetaSkripsi 👋\n\n"
    "📝 /format <judul>\n"
    "Periksa format penulisan judul skripsimu.\n\n"
    "🗓️ /tambah <tanggal jam> | <kegiatan>\n"
    "Tambah jadwal timeline skripsi.\n"
    "Contoh: /tambah 2026-12-10 09:00 | Bimbingan Bab 2\n\n"
    "📋 /jadwal\n"
    "Lihat semua jadwalmu.\n\n"
    "🗑️ /hapus <nomor>\n"
    "Hapus jadwal. Contoh: /hapus 3\n\n"
    "🌐 /web\n"
    "Dapatkan kode untuk melihat jadwalmu di web PetaSkripsi.\n\n"
    "⏰ Aku akan mengingatkanmu 1 hari dan 1 jam sebelum jadwal."
)
CONTOH_TAMBAH = "Contoh: /tambah 2026-12-10 09:00 | Bimbingan Bab 2"

# ---------------------------------------------------------------------------
# Fungsi bantu
# ---------------------------------------------------------------------------
def susun_pesan(judul):
    hasil, saran = periksa_judul(judul)
    baris = ["📝 Hasil pemeriksaan format judul", ""]
    for h in hasil:
        baris.append(f"{IKON[h['status']]} {h['aturan']}: {h['pesan']}")
    jumlah_perlu = sum(h["status"] == "perlu" for h in hasil)
    baris.append("")
    if jumlah_perlu == 0:
        baris.append("🎉 Format judulmu sudah rapi.")
    else:
        baris.append(f"💡 Saran penulisan ({jumlah_perlu} hal diperbaiki):")
        baris.append(saran)
    return "\n".join(baris)


def format_waktu(waktu):
    """datetime -> 'Kamis, 10 Des 2026 pukul 09.00'"""
    return (f"{HARI[waktu.weekday()]}, {waktu.day} {BULAN[waktu.month - 1]} {waktu.year} "
            f"pukul {waktu:%H.%M}")


def teks_sisa(selisih):
    """timedelta -> '3 hari lagi' / '5 jam lagi' / '20 menit lagi'"""
    if selisih.days >= 1:
        return f"{selisih.days} hari lagi"
    jam, sisa_detik = divmod(selisih.seconds, 3600)
    if jam >= 1:
        return f"{jam} jam lagi"
    return f"{max(sisa_detik // 60, 1)} menit lagi"


def isi_perintah(message):
    """'/format Judul saya' -> 'Judul saya'"""
    bagian = message.text.split(maxsplit=1)
    return bagian[1].strip() if len(bagian) > 1 else ""

# ---------------------------------------------------------------------------
# /start, /help, /format
# ---------------------------------------------------------------------------
@bot.message_handler(commands=["start", "help"])
def sapa(message):
    bot.reply_to(message, TEKS_BANTUAN)


@bot.message_handler(commands=["format"])
def perintah_format(message):
    judul = isi_perintah(message)
    if judul:
        bot.reply_to(message, susun_pesan(judul))
    else:
        balasan = bot.reply_to(message, "Kirim judul skripsimu di pesan berikutnya ✍️")
        bot.register_next_step_handler(balasan, terima_judul)


def terima_judul(message):
    if not message.text or message.text.startswith("/"):
        bot.reply_to(message, "Pemeriksaan dibatalkan. Ketik /format untuk mencoba lagi.")
        return
    bot.reply_to(message, susun_pesan(message.text))

# ---------------------------------------------------------------------------
# Jadwal timeline (milik masing-masing mahasiswa)
# ---------------------------------------------------------------------------
POLA_TAMBAH = re.compile(r"^(\d{4}-\d{1,2}-\d{1,2} \d{1,2}:\d{2})\s*\|\s*(.+)$")


@bot.message_handler(commands=["tambah"])
def perintah_tambah(message):
    m = POLA_TAMBAH.match(isi_perintah(message))
    if not m:
        bot.reply_to(message, "Formatnya: /tambah TAHUN-BULAN-TANGGAL JAM:MENIT | kegiatan\n"
                              + CONTOH_TAMBAH)
        return
    teks_waktu, kegiatan = m.groups()
    try:
        waktu = datetime.strptime(teks_waktu, FORMAT_WAKTU)
    except ValueError:
        bot.reply_to(message, f"Tanggal/jam tidak valid: {teks_waktu}\n" + CONTOH_TAMBAH)
        return
    if waktu <= datetime.now():
        bot.reply_to(message, "Waktunya sudah lewat. Masukkan waktu yang akan datang.")
        return
    kegiatan = kegiatan.strip()
    nomor = tambah_jadwal(message.chat.id, waktu.strftime(FORMAT_WAKTU), kegiatan)
    bot.reply_to(message, f"✅ Jadwal nomor {nomor} disimpan:\n{kegiatan}\n"
                          f"🕒 {format_waktu(waktu)} ({teks_sisa(waktu - datetime.now())})")


@bot.message_handler(commands=["jadwal"])
def perintah_jadwal(message):
    daftar = daftar_jadwal(message.chat.id)
    if not daftar:
        bot.reply_to(message, "Kamu belum punya jadwal 📭\n" + CONTOH_TAMBAH)
        return
    sekarang = datetime.now()
    baris = ["📋 Jadwal timeline skripsimu", ""]
    for j in daftar:
        waktu = datetime.strptime(j["waktu"], FORMAT_WAKTU)
        sisa = "sudah lewat" if waktu < sekarang else teks_sisa(waktu - sekarang)
        baris.append(f"{j['id']}. {j['kegiatan']}")
        baris.append(f"    🕒 {format_waktu(waktu)} ({sisa})")
    baris.append("")
    baris.append("Hapus jadwal dengan /hapus <nomor>")
    bot.reply_to(message, "\n".join(baris))


@bot.message_handler(commands=["hapus"])
def perintah_hapus(message):
    nomor = isi_perintah(message)
    if not nomor.isdigit():
        bot.reply_to(message, "Tulis nomor jadwalnya. Contoh: /hapus 3\n(lihat nomornya di /jadwal)")
        return
    if hapus_jadwal(message.chat.id, int(nomor)):
        bot.reply_to(message, f"🗑️ Jadwal nomor {nomor} dihapus.")
    else:
        bot.reply_to(message, f"Jadwal nomor {nomor} tidak ada di daftarmu.")


@bot.message_handler(commands=["web"])
def perintah_web(message):
    buat_baru = isi_perintah(message).lower() == "baru"
    kode = kode_web(message.chat.id, buat_baru=buat_baru)
    bot.reply_to(message, f"🌐 Kode akses web{' baru' if buat_baru else ''}mu: {kode}\n\n"
                          "Buka web PetaSkripsi → halaman \"Jadwal Saya\", lalu masukkan kode ini.\n"
                          "Jangan bagikan kode ini ke orang lain.\n"
                          "Ganti kode dengan /web baru (kode lama tidak berlaku lagi).")


@bot.message_handler(func=lambda message: True)
def pesan_lain(message):
    bot.reply_to(message, "Aku belum paham pesan itu 🙂 Ketik /help untuk melihat perintah.")

# ---------------------------------------------------------------------------
# Pengingat otomatis (dikirim ke pemilik jadwal saja)
# ---------------------------------------------------------------------------
def kirim_ke(chat_id, teks):
    try:
        bot.send_message(chat_id, teks)
    except telebot.apihelper.ApiTelegramException as e:   # misalnya pengguna memblokir bot
        print(f"Gagal mengirim ke {chat_id}: {e}")


def cek_pengingat(sekarang=None):
    sekarang = sekarang or datetime.now()
    for j in jadwal_mendatang(sekarang.strftime(FORMAT_WAKTU)):
        waktu = datetime.strptime(j["waktu"], FORMAT_WAKTU)
        sisa = waktu - sekarang
        info = f"{j['kegiatan']}\n🕒 {format_waktu(waktu)}"
        if not j["sudah_1jam"] and sisa <= timedelta(hour=1):
            kirim_ke(j["chat_id"], f"⏰ Sebentar lagi ({teks_sisa(sisa)})!\n\n{info}")
            tandai_terkirim(j["id"], "sudah_1jam")
            tandai_terkirim(j["id"], "sudah_1hari")
        elif not j["sudah_1hari"] and sisa <= timedelta(days=1):
            kirim_ke(j["chat_id"], f"🔔 Pengingat: {teks_sisa(sisa)}\n\n{info}")
            tandai_terkirim(j["id"], "sudah_1hari")


def jalankan_pengingat():
    while True:
        try:
            cek_pengingat()
        except Exception as e:          # jangan sampai pengingat berhenti karena satu error
            print("Pengingat error:", e)
        time.sleep(CEK_SETIAP)

# ---------------------------------------------------------------------------
if __name__ == "__main__":
    threading.Thread(target=jalankan_pengingat, daemon=True).start()
    print("Bot berjalan... tekan Ctrl+C untuk berhenti.")
    bot.infinity_polling()
