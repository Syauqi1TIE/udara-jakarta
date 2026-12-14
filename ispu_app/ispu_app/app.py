"""
Klasifikasi Kualitas Udara (ISPU) DKI Jakarta Menggunakan Random Forest
Aplikasi Streamlit multipage. Jalankan:  streamlit run app.py
"""
# =====================================================================
# KONFIGURASI PROFIL DEVELOPER (ubah di sini)
# =====================================================================
NAMA = "Syauqi Rahman El Khair"
NIM = "2455301185"
FOTO = "assets/foto.jpg"          # path relatif; bila file belum ada, lingkaran berisi inisial dipakai

KAMPUS = "Politeknik Caltex Riau"
PRODI = "Teknik Informatika"
KELAS = "3TIE"
DOSEN = "Assad Hidayat S.Kom., M.Kom."
AIL_PLP = "Rezky Kurniawan S.Tr.Kom."
MATA_KULIAH = "Machine Learning"
TAHUN_AJARAN = "2026/2027"
EMAIL = ""                         # opsional, kosongkan bila tidak ingin ditampilkan
GITHUB = ""                        # opsional, contoh: "https://github.com/username"
# =====================================================================

import streamlit as st

from core import config as C
from core import ui

st.set_page_config(
    page_title="Klasifikasi ISPU DKI Jakarta",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Simpan profil agar bisa dibaca semua halaman
C.PROFIL.update(dict(
    nama=NAMA, nim=NIM, foto=C.ROOT / FOTO, kampus=KAMPUS, prodi=PRODI, kelas=KELAS,
    dosen=DOSEN, ail_plp=AIL_PLP, mata_kuliah=MATA_KULIAH, tahun_ajaran=TAHUN_AJARAN,
    email=EMAIL, github=GITHUB,
))

# ---------- Tema Siang / Malam (diatur lewat CSS, tanpa memuat ulang halaman) ----------
st.session_state.setdefault("pilih_tema", C.TEMA_AWAL)
ui.pasang_css()

# ---------- Daftar halaman ----------
# Satu menu = satu halaman, atau beberapa halaman yang dikelompokkan dalam menu turun (dropdown).
# Isi tiap halaman: (file, judul, alamat URL). Beranda adalah halaman utama, alamatnya "/" (kosong).
MENU = [
    ("Beranda", [("pages/01_beranda.py", "Beranda", "")]),
    ("Prediksi", [("pages/02_prediksi.py", "Prediksi satu data", "prediksi"),
                  ("pages/03_prediksi_massal.py", "Prediksi dari file CSV", "prediksi-csv")]),
    ("Eksplorasi", [("pages/04_eksplorasi.py", "Eksplorasi Data", "eksplorasi")]),
    ("Evaluasi", [("pages/05_evaluasi.py", "Perbandingan dan Evaluasi", "evaluasi")]),
    ("Algoritma", [("pages/06_algoritma.py", "Penjelasan Algoritma", "algoritma")]),
    ("Informasi", [("pages/07_data_sumber.py", "Data dan sumber", "data-sumber"),
                   ("pages/08_tentang.py", "Tentang proyek", "tentang"),
                   ("pages/09_panduan_ispu.py", "Panduan membaca ISPU", "panduan-ispu"),
                   ("pages/10_faq.py", "Tanya jawab", "faq"),
                   ("pages/11_profil.py", "Profil developer", "profil")]),
]
halaman = [st.Page(path, title=nama, url_path=url or None, default=(url == ""))
           for _, isi in MENU for path, nama, url in isi]
nav = st.navigation(halaman, position="hidden")   # menu bawaan disembunyikan, diganti menu atas

# ---------- Menu atas (tombol navigasi Streamlit: pindah halaman tanpa memuat ulang) ----------
ui.menu_atas(MENU, nav.title)

nav.run()