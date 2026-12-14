"""Halaman Tanya Jawab (FAQ)."""
import streamlit as st

from core import ui

ui.judul("Tanya Jawab", "Pertanyaan yang sering muncul tentang aplikasi, data, dan model.",
         kecil="Bantuan", suasana="kabut")

FAQ = {
    "Tentang aplikasi": [
        ("Apa yang dilakukan aplikasi ini?",
         "Aplikasi ini menebak kelas kualitas udara harian DKI Jakarta (Baik, Sedang, atau Buruk) dari nilai enam "
         "polutan memakai Random Forest, lalu menampilkan eksplorasi data dan hasil evaluasi model."),
        ("Apakah hasil prediksi bisa dipakai sebagai informasi resmi?",
         "Tidak. Ini proyek pembelajaran. Untuk informasi resmi, lihat ISPU yang diumumkan pemerintah."),
        ("Kenapa ada model A dan model B?",
         "PM2,5 baru tercatat sejak 2021. Model A tidak memakai PM2,5 sehingga bisa dilatih dengan data 2010 – 2025. "
         "Model B memakai PM2,5 tetapi hanya dilatih dengan data 2021 – 2025. Di halaman Prediksi, bila PM2,5 diisi "
         "aplikasi memakai model B, bila tidak memakai model A."),
        ("Kenapa ada peringatan bahwa model A kurang andal?",
         "Saat diuji pada data 2023 – Februari 2025 (pembagian menurut waktu), F1 macro model A hanya 0,408. "
         "Sejak 2021 kualitas udara lebih banyak ditentukan PM2,5, yang tidak dilihat model A, dan pola polutan "
         "lain ikut berubah."),
    ],
    "Tentang data": [
        ("Satuan nilai polutan apa?",
         "Kemungkinan besar nilai indeks ISPU tiap polutan, bukan kadar dalam µg/m³. Pada 5.491 dari 5.534 baris "
         "valid, kolom max sama persis dengan nilai terbesar di antara kolom polutan."),
        ("Kenapa hanya satu stasiun per hari?",
         "Dataset hanya menyimpan stasiun dengan ISPU tertinggi setiap hari, jadi data menggambarkan kondisi "
         "terburuk di Jakarta, bukan rata-rata kota."),
        ("Kenapa kategori digabung menjadi tiga kelas?",
         "Kategori Berbahaya hanya punya satu baris dan Sangat Tidak Sehat relatif sedikit, sehingga sulit dipelajari "
         "model. Tidak Sehat, Sangat Tidak Sehat, dan Berbahaya digabung menjadi kelas Buruk."),
        ("Baris apa saja yang dibuang?",
         "4 baris Tidak Ada Data dan 20 baris yang kelasnya tidak sesuai dengan nilai max (semuanya Desember 2024). "
         "Data bersih berisi 5.514 baris."),
        ("Bagaimana dengan nilai yang kosong?",
         "Nilai kosong diisi median data latih di dalam Pipeline model. Pada halaman Prediksi dari CSV, sel kosong "
         "juga diisi median secara otomatis."),
    ],
    "Tentang model dan evaluasi": [
        ("Kenapa memakai F1 macro, bukan akurasi?",
         "Kelas Baik hanya sekitar 5%. Menebak selalu Sedang sudah memberi akurasi 0,578, tetapi F1 macro hanya 0,244. "
         "F1 macro memberi bobot sama untuk ketiga kelas sehingga kelas kecil tidak tertutupi."),
        ("Kenapa aturan sederhana bisa lebih baik dari model B?",
         "Label ISPU ditentukan dari nilai polutan terbesar. Bila keenam polutan tersedia, aturan 'ambil nilai terbesar "
         "lalu cocokkan dengan batas ISPU' pasti benar (F1 macro 1,000). Random Forest B mencapai 0,902."),
        ("Lalu apa gunanya model ini?",
         "Proyek ini terutama demonstrasi alur machine learning yang jujur. Nilai tambah model terlihat ketika PM2,5 "
         "tidak tersedia: Random Forest A (F1 macro 0,925) jauh di atas aturan nilai terbesar (0,798) pada pembagian bertingkat."),
        ("Polutan apa yang paling berpengaruh?",
         "Pada model A: O₃, lalu PM10. Pada model B: PM2,5 dengan selisih besar."),
        ("Kenapa max dan critical tidak dipakai sebagai fitur?",
         "Keduanya langsung menentukan kategori. Bila dipakai, model seolah sudah tahu jawabannya (kebocoran data)."),
    ],
    "Teknis": [
        ("Model gagal dimuat, apa yang harus dilakukan?",
         "Pastikan file model_A.pkl dan model_B.pkl ada di folder models/, dan versi scikit-learn adalah 1.6.1 "
         "sesuai requirements.txt."),
        ("Bagaimana mengganti tema Siang atau Malam?",
         "Pilih Siang atau Malam pada bagian Tema di sidebar kiri."),
        ("Bagaimana mengganti foto dan profil?",
         "Ubah variabel NAMA, NIM, dan FOTO di bagian atas app.py, lalu taruh foto di assets/foto.jpg. "
         "Panduan lengkap ada di README.md."),
    ],
}

cari = st.text_input("Cari pertanyaan", placeholder="contoh: PM2,5")
ditemukan = 0
for bagian, daftar in FAQ.items():
    cocok = [(t, j) for t, j in daftar if not cari or cari.lower() in (t + " " + j).lower()]
    if not cocok:
        continue
    st.subheader(bagian)
    for t, j in cocok:
        ditemukan += 1
        with st.expander(t, expanded=bool(cari)):
            st.write(j)
if ditemukan == 0:
    st.info("Tidak ada pertanyaan yang cocok. Coba kata kunci lain.")

ui.footer()
