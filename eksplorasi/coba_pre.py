import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# # --- kode uji ditulis di bawah sini ---
# from inti import preprocessing
# print("OK")

# from inti.preprocessing import normalisasi

# print(normalisasi("Desain UI/UX Website E-Learning dengan Next.js"))
# print(normalisasi("User Interface dan User Experience Situs Web Desa"))
# print(normalisasi("Website Wisata sebagai Medai Promosi"))
# print(repr(normalisasi(None)))

# from inti.preprocessing import normalisasi, tokenisasi

# print(tokenisasi("desain ui/ux web elearning dengan nextjs versi 4.0, covid-19 & media sosial x"))
# print(tokenisasi(normalisasi("Pengenalan HTML5 untuk Siswa SD (Kelas 4)")))

# from inti.preprocessing import STOPWORD, hapus_stopword

# print(len(STOPWORD))
# print(hapus_stopword(["aplikasi", "web", "untuk", "membantu", "penyandang", "tunanetra", "di", "yogyakarta"]))
# print(hapus_stopword(["development", "of", "boarding", "house", "web", "app", "based", "on", "reactjs"]))

# from inti.aspek import ekstrak_aspek

# from inti.preprocessing import stem

# print(stem(["pembelajaran", "pemetaan", "pengguna", "kesehatan", "sistem", "chatbot"]))

from inti.aspek import ekstrak_aspek
from inti.preprocessing import praproses

# Alur yang benar: judul -> ekstrak_aspek() -> objek -> praproses()
for judul in [
    "User Interface Website Pemetaan Pedagang Makanan Kota Yogyakarta",
    "Sistem Informasi Pemetaan Geografis Pedagang Makanan",
    "Development of Boarding House Web App Based on React.js",
]:
    objek = ekstrak_aspek(judul)["objek"]
    print(judul)
    print("  objek    :", objek)
    print("  praproses:", praproses(objek))

print(praproses(None))