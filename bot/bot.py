"""
bot.py — Bot Telegram PetaSkripsi (Praktik Scripting Language).

Perintah:
  /start, /help  : sapaan dan daftar perintah
  /format        : memeriksa format penulisan judul skripsi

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
from penyimpanan import (FORMAT_WAKTU, daftar_pelanggan, hapus_jadwal,  # noqa: E402
                         hapus_pelanggan, jadwal_mendatang, siapkan_db, tambah_jadwal,
                         tambah_pelanggan, tandai_terkirim)

# ---------------------------------------------------------------------------
# Token, admin & objek bot
# ---------------------------------------------------------------------------
load_dotenv(FOLDER_PROYEK / ".env")
TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TOKEN:
    sys.exit("TELEGRAM_TOKEN belum diisi di file .env")
ADMIN = {int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()}

bot = telebot.TeleBot(TOKEN)
siapkan_db()

CEK_SETIAP = 60            # detik: seberapa sering pengingat diperiksa
IKON = {"ok": "✅", "perlu": "⚠️", "info": "ℹ️"}
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

TEKS_BANTUAN = (
    "Halo! Aku bot PetaSkripsi 👋\n\n"
    "Perintah yang tersedia:\n"
    "/format <judul> — periksa format penulisan judul skripsi\n"
    "/langganan — dapatkan pengingat jadwal\n"
    "/jadwal — lihat jadwal mendatang\n"
    "/berhenti — berhenti berlangganan\n"
    "/id — lihat chat ID-mu\n"
    "/help — tampilkan pesan ini\n\n"
    "Contoh:\n"
    "/format Sistem Informasi Posyandu Berbasis Web (Studi Kasus: Posyandu Melati)"
)
TEKS_ADMIN = (
    "\n\n🔧 Perintah admin:\n"
    "/tambahjadwal 2026-12-10 09:00 | Nama Acara | Keterangan\n"
    "/hapusjadwal <nomor>\n"
    "/umumkan <pesan>"
)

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
    """'/umumkan Halo semua' -> 'Halo semua'"""
    return message.text.partition(" ")[2].strip()


def adalah_admin(message):
    return message.from_user.id in ADMIN


def kirim_ke_semua(teks):
    berhasil = gagal = 0
    for chat_id in daftar_pelanggan():
        try:
            bot.send_message(chat_id, teks)
            berhasil += 1
        except telebot.apihelper.ApiTelegramException:
            gagal += 1                  # misalnya pengguna memblokir bot
    return berhasil, gagal

# ---------------------------------------------------------------------------
# Penangan perintah
# ---------------------------------------------------------------------------
@bot.message_handler(commands=["start", "help"])
def sapa(message):
    teks = TEKS_BANTUAN + (TEKS_ADMIN if adalah_admin(message) else "")
    bot.reply_to(message, teks)


@bot.message_handler(commands=["id"])
def perintah_id(message):
    bot.reply_to(message, f"Chat ID-mu: {message.from_user.id}")
    judul = message.text.partition(" ")[2].strip()      # teks sesudah "/format"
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
# Langganan & jadwal
# ---------------------------------------------------------------------------
@bot.message_handler(commands=["langganan"])
def perintah_langganan(message):
    baru = tambah_pelanggan(message.chat.id, message.from_user.first_name,
                            datetime.now().strftime(FORMAT_WAKTU))
    if baru:
        bot.reply_to(message, "🔔 Kamu berlangganan pengingat jadwal. Ketik /berhenti untuk berhenti.")
    else:
        bot.reply_to(message, "Kamu sudah berlangganan sebelumnya 👍")


@bot.message_handler(commands=["berhenti"])
def perintah_berhenti(message):
    if hapus_pelanggan(message.chat.id):
        bot.reply_to(message, "🔕 Langganan dihentikan. Ketik /langganan untuk berlangganan lagi.")
    else:
        bot.reply_to(message, "Kamu memang belum berlangganan.")


@bot.message_handler(commands=["jadwal"])
def perintah_jadwal(message):
    sekarang = datetime.now()
    daftar = jadwal_mendatang(sekarang.strftime(FORMAT_WAKTU))
    if not daftar:
        bot.reply_to(message, "Belum ada jadwal mendatang 📭")
        return
    baris = ["📅 Jadwal mendatang", ""]
    for j in daftar:
        waktu = datetime.strptime(j["waktu"], FORMAT_WAKTU)
        baris.append(f"{j['id']}. {j['acara']}")
        baris.append(f"    🕒 {format_waktu(waktu)} ({teks_sisa(waktu - sekarang)})")
        if j["keterangan"]:
            baris.append(f"    📍 {j['keterangan']}")
    bot.reply_to(message, "\n".join(baris))

# ---------------------------------------------------------------------------
# Perintah admin
# ---------------------------------------------------------------------------
POLA_TAMBAH = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{1,2}:\d{2})\s*\|\s*([^|]+?)\s*(?:\|\s*(.+))?$")


@bot.message_handler(commands=["tambahjadwal"])
def perintah_tambahjadwal(message):
    if not adalah_admin(message):
        bot.reply_to(message, "⛔ Perintah ini khusus admin.")
        return
    m = POLA_TAMBAH.match(isi_perintah(message))
    if not m:
        bot.reply_to(message, "Format salah. Contoh:\n"
                              "/tambahjadwal 2026-12-10 09:00 | Seminar Proposal | Ruang Seminar KPLT")
        return
    teks_waktu, acara, keterangan = m.groups()
    try:
        waktu = datetime.strptime(teks_waktu, FORMAT_WAKTU)
    except ValueError:
        bot.reply_to(message, f"Tanggal/jam tidak valid: {teks_waktu}")
        return
    if waktu <= datetime.now():
        bot.reply_to(message, "Waktunya sudah lewat. Masukkan waktu yang akan datang.")
        return
    id_baru = tambah_jadwal(waktu.strftime(FORMAT_WAKTU), acara, keterangan or "")
    bot.reply_to(message, f"✅ Jadwal nomor {id_baru} disimpan:\n{acara}\n🕒 {format_waktu(waktu)}")


@bot.message_handler(commands=["hapusjadwal"])
def perintah_hapusjadwal(message):
    if not adalah_admin(message):
        bot.reply_to(message, "⛔ Perintah ini khusus admin.")
        return
    nomor = isi_perintah(message)
    if not nomor.isdigit():
        bot.reply_to(message, "Tulis nomor jadwalnya. Contoh: /hapusjadwal 3 (lihat nomornya di /jadwal)")
        return
    if hapus_jadwal(int(nomor)):
        bot.reply_to(message, f"🗑️ Jadwal nomor {nomor} dihapus.")
    else:
        bot.reply_to(message, f"Jadwal nomor {nomor} tidak ditemukan.")


@bot.message_handler(commands=["umumkan"])
def perintah_umumkan(message):
    if not adalah_admin(message):
        bot.reply_to(message, "⛔ Perintah ini khusus admin.")
        return
    pesan = isi_perintah(message)
    if not pesan:
        bot.reply_to(message, "Tulis pesannya. Contoh: /umumkan Pendaftaran seminar dibuka hari ini.")
        return
    berhasil, gagal = kirim_ke_semua(f"📢 Pengumuman\n\n{pesan}")
    bot.reply_to(message, f"Terkirim ke {berhasil} pelanggan" + (f", gagal {gagal}." if gagal else "."))

# ---------------------------------------------------------------------------
# Pengingat otomatis
# ---------------------------------------------------------------------------
def cek_pengingat(sekarang=None):
    sekarang = sekarang or datetime.now()
    for j in jadwal_mendatang(sekarang.strftime(FORMAT_WAKTU)):
        waktu = datetime.strptime(j["waktu"], FORMAT_WAKTU)
        sisa = waktu - sekarang
        info = f"{j['acara']}\n🕒 {format_waktu(waktu)}"
        if j["keterangan"]:
            info += f"\n📍 {j['keterangan']}"
        if not j["sudah_1jam"] and sisa <= timedelta(hours=1):
            kirim_ke_semua(f"⏰ Sebentar lagi ({teks_sisa(sisa)})!\n\n{info}")
            tandai_terkirim(j["id"], "sudah_1jam")
            tandai_terkirim(j["id"], "sudah_1hari")
        elif not j["sudah_1hari"] and sisa <= timedelta(days=1):
            kirim_ke_semua(f"🔔 Pengingat: {teks_sisa(sisa)}\n\n{info}")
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
    print(f"Bot berjalan (admin: {sorted(ADMIN) or 'belum diatur'})... tekan Ctrl+C untuk berhenti.")
    bot.infinity_polling()