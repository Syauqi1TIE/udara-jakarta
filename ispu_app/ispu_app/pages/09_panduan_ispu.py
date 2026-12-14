"""Panduan Membaca ISPU: kategori, arti, cara menentukan nilai, dan pengenalan polutan."""
import streamlit as st

from core import config as C
from core import ui

ui.judul("Panduan Membaca ISPU",
         "Indeks Standar Pencemar Udara (ISPU) adalah angka tanpa satuan yang menggambarkan kualitas udara. "
         "Ketentuannya diatur dalam Peraturan Menteri LHK Nomor P.14 Tahun 2020.",
         kecil="Panduan", suasana="pagi")

# ---------- 1. Kategori ----------
st.subheader("1. Kategori ISPU dan artinya")
KATEGORI = [
    ("Baik", "1 – 50", "Hijau", "Baik",
     "Tingkat mutu udara yang sangat baik, tidak memberikan efek negatif terhadap manusia, hewan, dan tumbuhan.",
     "Aman untuk semua kegiatan di luar ruangan."),
    ("Sedang", "51 – 100", "Biru", "Sedang",
     "Tingkat mutu udara masih dapat diterima pada kesehatan manusia, hewan, dan tumbuhan.",
     "Orang yang sangat sensitif sebaiknya mengurangi kegiatan berat di luar ruangan."),
    ("Tidak Sehat", "101 – 200", "Kuning", "Buruk",
     "Tingkat mutu udara yang bersifat merugikan pada manusia, hewan, dan tumbuhan.",
     "Kurangi kegiatan berat di luar ruangan dan pakai masker, terutama kelompok rentan."),
    ("Sangat Tidak Sehat", "201 – 300", "Merah", "Buruk",
     "Tingkat mutu udara yang dapat meningkatkan risiko kesehatan pada sejumlah segmen populasi yang terpapar.",
     "Hindari kegiatan di luar ruangan, tutup jendela, kelompok rentan tetap di dalam ruangan."),
    ("Berbahaya", "≥ 301", "Hitam", "Buruk",
     "Tingkat mutu udara yang dapat merugikan kesehatan serius pada populasi dan perlu penanganan cepat.",
     "Tetap di dalam ruangan dan ikuti arahan pemerintah setempat."),
]
ui.tabel(["Kategori", "Rentang", "Warna resmi", "Arti", "Saran umum", "Kelas di aplikasi"],
         [[f"<b>{n}</b>", r, w, a, s, ui.kelas(k)] for n, r, w, k, a, s in KATEGORI])
st.caption("Kolom Arti mengikuti penjelasan kategori dalam Permen LHK P.14/2020. Kolom Saran umum bukan nasihat "
           "medis. Warna kelas di aplikasi ini (Baik hijau, Sedang kuning, Buruk merah) sengaja disederhanakan "
           "dan berbeda dari warna resmi.")

# ---------- 2. Cara menentukan ----------
st.subheader("2. Cara nilai ISPU ditentukan")
ui.langkah([
    ("Hitung indeks tiap polutan", "Kadar setiap polutan (PM10, PM2,5, SO₂, CO, O₃, NO₂) diubah menjadi nilai "
                                   "indeks dengan rumus dan batas yang ditetapkan peraturan."),
    ("Ambil nilai terbesar", "ISPU hari itu adalah nilai indeks terbesar. Polutannya disebut parameter kritis "
                             "(kolom critical di data)."),
    ("Cocokkan dengan kategori", "Nilai terbesar dicocokkan dengan rentang pada tabel di atas."),
])
ui.catatan("<b>Contoh.</b> PM2,5 = 123, PM10 = 71, SO₂ = 47, CO = 17, O₃ = 72, NO₂ = 27. Nilai terbesar adalah "
           "PM2,5 = 123, jadi ISPU = 123, parameter kritisnya PM2,5, dan kategorinya Tidak Sehat "
           f"(kelas {ui.kelas('Buruk')} di aplikasi ini).")
ui.catatan("Karena aturan ini, bila keenam polutan tersedia, kategori bisa dihitung langsung tanpa model. "
           "Itulah sebabnya aturan nilai terbesar mendapat F1 macro 1,000 pada skenario B.", "peringatan")

# ---------- 3. Polutan ----------
st.subheader("3. Mengenal enam polutan")
INFO = {
    "pm25": "Partikel sangat halus dari asap kendaraan, pembakaran, dan industri. Bisa masuk dalam ke paru-paru.",
    "pm10": "Partikel debu dari jalan, konstruksi, dan pembakaran.",
    "so2": "Gas dari pembakaran bahan bakar yang mengandung belerang, misalnya batu bara dan solar.",
    "co": "Gas tak berwarna dan tak berbau dari pembakaran tidak sempurna, terutama kendaraan.",
    "o3": "Ozon di permukaan tanah, terbentuk dari reaksi polutan lain dengan sinar matahari.",
    "no2": "Gas dari kendaraan bermotor dan pembangkit listrik.",
}
ui.tabel(["Polutan", "Nama", "Asal dan keterangan"],
         [[f"<b>{C.LABEL_POLUTAN[f]}</b>", C.NAMA_POLUTAN[f], INFO[f]] for f in C.KOLOM_POLUTAN])

st.write("")
st.page_link("pages/10_faq.py", label="Punya pertanyaan? Buka halaman Tanya Jawab")
ui.footer()
