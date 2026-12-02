import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from inti.judul import saran_kapital

for judul in [
    "sistem informasi posyandu berbasis web di posyandu melati",
    "SISTEM INFORMASI POSYANDU BERBASIS WEB (STUDI KASUS: POSYANDU MELATI)",
    "Perancangan UI/UX Aplikasi e-Learning Dengan Metode Design Thinking Pada SMK N 2",
    "Penerapan Retrieval Augmented Generation (RAG) Untuk Chatbot SIMAK UNY",
    "pengembangan aplikasi iOS dan android untuk umkm",
]:
    print(saran_kapital(judul))
    
from inti.format_judul import periksa_judul

for judul in [
    "sistem informasi posyandu berbasis web  studi kasus : posyandu melati.",
    "Perancangan UI/UX Aplikasi e-Learning Dengan Metode Design Thinking Pada SMK N 2 Depok",
    "Sistem Informasi Posyandu Berbasis Web (Studi Kasus: Posyandu Melati)",
]:
    hasil, saran = periksa_judul(judul)
    print("\n" + judul)
    for h in hasil:
        print(f"  [{h['status']}] {h['aturan']}: {h['pesan']}")
    print("  saran:", saran)