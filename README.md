# 🗺️ PetaSkripsi

> *"Judulku udah pernah ada yang ambil belum, ya?"*
> *"Topik apa yang masih jarang digarap?"*

Kalau kamu pernah menanyakan dua hal itu sebelum mengajukan judul, **PetaSkripsi** dibuat untukmu.

<p align="center">
  <a href="https://t.me/PetaSkripsi_Bot"><img src="https://img.shields.io/badge/Coba%20bot%20Telegram-@PetaSkripsi__Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white" alt="Coba bot Telegram @PetaSkripsi_Bot"></a>
</p>

PetaSkripsi adalah aplikasi web yang memetakan **165 judul skripsi Teknologi Informasi UNY (2023–2026)** ke dalam topik-topik penelitian, lalu menunjukkan topik mana yang sudah **jenuh**, mana yang **wajar**, dan mana yang masih jadi **peluang**. Kamu juga bisa mengecek seberapa mirip rencana judulmu dengan judul yang sudah ada. Ada juga **bot Telegram** yang memeriksa format penulisan judul dan mengingatkan jadwal bimbinganmu.

![Beranda PetaSkripsi](tampilan/screenshots/beranda.png)

---

## ✨ Fitur Utama

| | Fitur | Yang bisa kamu lakukan |
|---|---|---|
| 🗺️ | **Peta Topik** | Melihat sebaran 165 judul dalam 10 topik, tren tiap topik per tahun, dan daftar judul di setiap topik |
| 🌡️ | **Kejenuhan Topik** | Mengetahui topik mana yang *Jenuh*, *Wajar*, atau *Peluang* berdasarkan Indeks Kejenuhan |
| 🔍 | **Cek Judul** | Mengetik rencana judul, lalu melihat 5 judul paling mirip beserta kesimpulannya |
| 🗓️ | **Jadwal Saya** | Melihat jadwal timeline skripsi yang kamu catat lewat bot Telegram |
| 🤖 | **Bot Telegram** | Memeriksa format judul, mencatat jadwal, dan mendapat pengingat otomatis |

---

## 📊 Sekilas Isi Peta

Hasil terbaru dari data 2023–2026:

| Status | Topik |
|---|---|
| 🔴 **Jenuh** | Sistem Informasi · Desain UI/UX · Analisis Sentimen & Machine Learning |
| ⚪ **Wajar** | Pengembangan & Kualitas Website · Aplikasi Mobile & Manajemen Data · Chatbot Layanan Informasi · VR/AR & Kecerdasan Buatan · Reservasi Online & Kepuasan Pengguna |
| 🟢 **Peluang** | Digitalisasi & Gamifikasi · Media Pembelajaran & Game Edukasi |

Beberapa hal menarik dari datanya:
- 📈 Jumlah judul naik tajam: **19** (2023), **31** (2024), lalu **67** (2025).
- 🔥 **Analisis Sentimen & Machine Learning** punya 17 judul, dan *semuanya* lahir dalam 2 tahun terakhir. Topik ini sedang naik daun.
- 🎮 **Media Pembelajaran & Game Edukasi** dulu ramai (12 judul) tetapi hanya 4 yang baru, jadi topik ini mulai ditinggalkan dan bisa jadi peluang.

---

## 🧠 Cara Kerjanya

```mermaid
flowchart LR
    A[📄 Excel prodi<br/>+ PDF abstrak] --> B[🧹 Pembersihan<br/>& OCR]
    B --> C[✂️ Ekstraksi aspek<br/>Objek · Metode · Studi Kasus]
    C --> D[🔤 Preprocessing<br/>stopword + stemming]
    D --> E[📐 TF-IDF<br/>+ K-Means k=10]
    E --> F[🌡️ Indeks<br/>Kejenuhan]
    E --> G[🗺️ Peta Topik<br/>t-SNE]
    C --> H[🔍 Cek Kemiripan<br/>per aspek]
```

### 1. Memecah judul menjadi aspek
Setiap judul dipecah menjadi tiga bagian:

```
Sistem Rekomendasi Wisata Menggunakan Metode K-Means (Studi Kasus: Dinas Pariwisata Sleman)
└────────── OBJEK ──────────┘                └─ METODE ─┘ └──────── STUDI KASUS ────────┘
```

Metode dikenali dengan kamus berisi **59 metode** (beserta alias dan keluarganya). Kalau tidak tertulis di judul, metode dicari bertingkat: kata kunci, lalu abstrak, lalu tebakan keluarga metode.

### 2. Mengelompokkan topik
Teks objek dan kata kunci dinormalisasi (`website` menjadi `web`), dibuang stopword-nya, lalu di-*stem* dengan Sastrawi. Hasilnya diubah menjadi vektor **TF-IDF** dan dikelompokkan dengan **K-Means**. Nilai **k = 10** dipilih dari percobaan k = 2 sampai 15 karena nilai *silhouette*-nya termasuk tertinggi dan ukuran topiknya seimbang.

### 3. Mengukur kejenuhan

$$\text{Indeks Kejenuhan} = \frac{\text{Volume} \times \text{Tren} + \text{Kohesi}}{2}$$

| Komponen | Artinya |
|---|---|
| **Volume** | Seberapa banyak judul di topik itu |
| **Tren** | Seberapa besar porsi judul dari 2 tahun terakhir |
| **Kohesi** | Seberapa seragam judul-judul di dalamnya |

Semua komponen dibandingkan dengan topik *tipikal* (median), jadi topik tipikal bernilai **1**.
Indeks **≥ 1,25** berarti 🔴 Jenuh, **≤ 0,75** berarti 🟢 Peluang, dan di antaranya ⚪ Wajar.

### 4. Mengecek kemiripan judul
Kemiripan dihitung **per aspek**, bukan sekadar mencocokkan kata:

| Aspek | Cara menghitung |
|---|---|
| Objek | *Cosine similarity* TF-IDF |
| Metode | Jaccard berbobot (metode yang terlalu umum diberi bobot rendah) |
| Studi kasus | *Fuzzy matching* (rapidfuzz) |

Hasilnya disimpulkan menjadi salah satu dari: **Sangat mirip**, **Objek pernah diteliti**, **Mirip sebagian**, atau **Belum ada yang mirip**.

---

## 📸 Tampilan

<details>
<summary><b>🗺️ Peta Topik</b> (klik untuk membuka)</summary>

![Peta topik](tampilan/screenshots/peta_topik_skripsi.png)
![Sebaran topik](tampilan/screenshots/peta_sebaran_topik.png)
![Tren per tahun](tampilan/screenshots/tren_per_tahun.png)
![Judul setiap topik](tampilan/screenshots/judul_setiap_topik.png)
![Penentuan nilai k](tampilan/screenshots/grafik_penentuan_nilai_k.png)
</details>

<details>
<summary><b>🌡️ Kejenuhan Topik</b></summary>

![Kejenuhan topik](tampilan/screenshots/kejenuhan_topik.png)
![Diagram kejenuhan](tampilan/screenshots/diagram_kejenuhan_topik.png)
![Rincian kejenuhan](tampilan/screenshots/rincian_kejenuhan_topik.png)
</details>

<details>
<summary><b>🔍 Cek Judul</b></summary>

![Cek judul](tampilan/screenshots/cek_judul.png)
![Pengisian judul](tampilan/screenshots/pengisian_judul_kemiripan.png)
![Hasil cek kemiripan](tampilan/screenshots/hasil_cek_kemiripan_judul.png)
![5 judul paling mirip](tampilan/screenshots/5_judul_paling_mirip.png)
</details>

<details>
<summary><b>🤖 Bot Telegram</b></summary>

![Bantuan](bot/screenshots/help.png)
![Format judul](bot/screenshots/format_judul.png)
![Tambah jadwal](bot/screenshots/tambah_jadwal.png)
![Hapus jadwal](bot/screenshots/hapus_jadwal.png)
</details>

---

## 🤖 Bot Telegram

Bot-nya bisa langsung dicoba siapa saja. Buka **[@PetaSkripsi_Bot](https://t.me/PetaSkripsi_Bot)** di Telegram, tekan **Start**, lalu ketik `/help`.

> ℹ️ Bot hanya bisa membalas saat sedang dijalankan oleh pengembang. Kalau tidak ada balasan, bot kemungkinan sedang offline.

| Perintah | Fungsi |
|---|---|
| `/start`, `/help` | Sapaan dan daftar perintah |
| `/format <judul>` | Memeriksa format judul: panjang, huruf kapital, tanda baca, kata berulang, dan format *(Studi Kasus: ...)*, lengkap dengan saran penulisannya |
| `/tambah 2026-12-10 09:00 \| Bimbingan Bab 2` | Mencatat jadwal timeline skripsi |
| `/jadwal` | Melihat semua jadwalmu |
| `/hapus <nomor>` | Menghapus jadwal |
| `/web` | Mendapatkan kode akses untuk melihat jadwal di halaman **Jadwal Saya** (`/web baru` untuk mengganti kode) |

⏰ Bot otomatis mengingatkan **1 hari** dan **1 jam** sebelum jadwal.
🔒 Setiap mahasiswa hanya bisa melihat dan menghapus jadwalnya sendiri.

---

## 🚀 Menjalankan di Komputer Sendiri

**Butuh:** Python 3.10 atau yang lebih baru.

```bash
# 1. Ambil kodenya
git clone https://github.com/mulisareal/Trend_Skripsi.git
cd Trend_Skripsi

# 2. Buat virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 3. Pasang library
pip install -r requirements.txt
```

### 🌐 Menjalankan web

```bash
streamlit run tampilan/Beranda.py
```

Buka **http://localhost:8501**, lalu pilih halaman di menu sebelah kiri.

### 🤖 Menjalankan bot

1. Buat bot baru lewat [@BotFather](https://t.me/BotFather) dan salin token-nya.
2. Buat file `.env` di folder utama proyek:
   ```env
   TELEGRAM_TOKEN=isi_token_dari_botfather
   ```
3. Jalankan:
   ```bash
   python bot/bot.py
   ```

> 💡 Jalankan semua perintah dari **folder utama proyek**, karena alamat file data ditulis relatif terhadap folder itu.

---

## 🔁 Membangun Ulang Data & Model

Data olahan dan model sudah tersedia di repo, jadi langkah ini **hanya perlu** kalau kamu menambah data skripsi baru. Jalankan berurutan:

```bash
python scripts/siapkan_data.py --excel data/mentah/dataAbstrak.xlsx --pdf data/mentah/abstrak
python scripts/ocr_otomatis.py      # opsional: untuk PDF hasil scan
python scripts/ekstrak_aspek.py
python scripts/praproses.py
python scripts/pilih_k.py           # cek ulang nilai k terbaik
python scripts/bangun_topik.py
python scripts/hitung_kejenuhan.py
```

| Script | Masukan | Keluaran |
|---|---|---|
| `siapkan_data.py` | Excel prodi + PDF abstrak | `skripsi_bersih.csv`, `laporan_pembersihan.txt` |
| `ocr_otomatis.py` | PDF hasil scan | `data/teks_manual/*.txt` |
| `ekstrak_aspek.py` | `skripsi_bersih.csv` | `skripsi_aspek.csv` |
| `praproses.py` | `skripsi_aspek.csv` | `skripsi_token.csv` |
| `pilih_k.py` | `skripsi_token.csv` | `evaluasi_k.csv` |
| `bangun_topik.py` | `skripsi_token.csv` | `skripsi_topik.csv`, `topik.csv`, `model/topik.joblib` |
| `hitung_kejenuhan.py` | `skripsi_topik.csv` | `kejenuhan.csv`, `tren_tahunan.csv` |

<details>
<summary>Kebutuhan tambahan untuk OCR</summary>

- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) dengan bahasa *Indonesian*
- `pip install pypdfium2 pytesseract`
</details>

---

## 📁 Struktur Folder

```
petaskripsi/
├── inti/             🧠 Logika utama: aspek, preprocessing, topik, kejenuhan, kemiripan, format judul
├── scripts/          🔁 Pipeline pengolahan data (dijalankan berurutan)
├── tampilan/         🌐 Aplikasi web Streamlit
│   ├── Beranda.py
│   └── pages/        Peta Topik · Kejenuhan Topik · Cek Judul · Jadwal Saya
├── bot/              🤖 Bot Telegram + database jadwal (SQLite)
├── data/olahan/      📊 Data bersih & hasil analisis (tanpa nama/NIM)
├── model/            📦 Model topik siap pakai (topik.joblib)
├── eksplorasi/       🧪 Script coba-coba selama pengembangan
└── requirements.txt
```

---

## 🔒 Privasi Data

- Data yang dipakai aplikasi (`data/olahan/`) **tidak memuat nama maupun NIM** mahasiswa. Setiap judul hanya diberi `id`.
- Pasangan `id ↔ NIM` disimpan di `data/rahasia/` dan **tidak ikut di-upload** (lihat `.gitignore`).
- Database bot (`bot/data/`) dan token (`.env`) juga tidak ikut di-upload.

---

## 🛠️ Dibangun Dengan

`Python` · `Streamlit` · `Plotly` · `scikit-learn` · `Sastrawi` · `rapidfuzz` · `pandas` · `pdfplumber` · `Tesseract OCR` · `pyTelegramBotAPI` · `SQLite`

---

## 🧭 Rencana Berikutnya

- [ ] Flask API sebagai penghubung data dan tampilan
- [ ] Menambah data skripsi angkatan terbaru secara berkala
- [ ] Menghubungkan Cek Judul ke bot Telegram

---

<p align="center">
Dibuat dengan ☕ untuk mahasiswa Teknologi Informasi UNY yang sedang mencari judul.<br/>
<i>Semoga skripsimu lancar! 🎓</i>
</p>
