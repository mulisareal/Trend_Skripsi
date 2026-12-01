import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # supaya folder inti bisa di-import

from inti.aspek import cari_metode, keluarga_dari

print(cari_metode("Sistem Informasi Prediksi Harga Sewa Indekos dengan Algoritma Linear Regression"))
print(cari_metode("Perancangan UI/UX Website Desa Menggunakan Metode Design Thinking dan SUS"))
print(cari_metode("Analisis tampilan khusus pada ragam radio"))      # jebakan!
m = cari_metode("Klasifikasi Sentimen dengan SVM dan Naive Bayes")
print(m, keluarga_dari(m))

from inti.aspek import tebak_keluarga

print(tebak_keluarga("Sistem Pendukung Keputusan Pemilihan Karyawan Terbaik"))
print(tebak_keluarga("Pengembangan Media Pembelajaran Interaktif Pencak Silat"))
print(tebak_keluarga("Eksplorasi Topik Tugas Akhir Mahasiswa"))

from inti.aspek import cari_studi_kasus

for j in ["Pengembangan Chatbot Layanan Informasi (Studi Kasus: Puskesmas Wates)",
          "Sistem Informasi Posyandu berbasi Web Studi Kasus Posyandu Handayani",
          "Pengembangan Sistem Arsip Dokumen Digital Berbasis Website di Puskesmas Wates",
          "Pengembangan Sistem Keamanan Otomatis pada Museum untuk Melindungi Benda Bersejarah",
          "Analisis Sentimen Masyarakat pada Media Sosial X"]:
    print(cari_studi_kasus(j))
    
from inti.aspek import _POLA_PLATFORM, bersihkan_objek

j = "Pengembangan Sistem Arsip Dokumen Digital Berbasis Website"
mp = _POLA_PLATFORM.search(j)
print(mp.group("p") if mp else "")
print(repr(_POLA_PLATFORM.sub(" ", j)))
print(repr(bersihkan_objek("Pengembangan Sistem Arsip Dokumen Digital  ")))
print(repr(bersihkan_objek("Rancang Bangun Aplikasi \"Pantau-Gizi\" Menggunakan Metode")))

from inti.aspek import ekstrak_aspek

j = "Pengembangan Sistem Arsip Dokumen Digital Berbasis Website di Puskesmas Wates"
print(ekstrak_aspek(j))
print(ekstrak_aspek(j, kata_kunci="arsip digital, waterfall, ISO 25010"))