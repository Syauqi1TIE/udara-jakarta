"""Halaman Tentang Proyek: isi diambil dari laporan proyek."""
import pandas as pd
import streamlit as st

from core import ui

ui.judul("Tentang Proyek",
         "Latar belakang, rumusan masalah, tujuan, batasan, serta kendala dan risiko, diringkas dari laporan proyek.",
         kecil="Informasi", suasana="senja")

tab = st.tabs(["1. Latar belakang", "2. Rumusan masalah", "3. Tujuan dan manfaat", "4. Batasan", "5. Kendala dan risiko"])

with tab[0]:
    st.markdown("""
Kualitas udara sangat berpengaruh terhadap kesehatan masyarakat. Polutan seperti partikulat (PM10 dan PM2,5),
sulfur dioksida (SO₂), karbon monoksida (CO), ozon (O₃), dan nitrogen dioksida (NO₂) dapat mengganggu pernapasan
dan jantung, terutama pada anak, orang tua, dan penderita penyakit pernapasan seperti asma. Di kota padat seperti
DKI Jakarta, pencemaran udara sering terjadi sehingga perlu dipantau terus-menerus.

Di Indonesia, kualitas udara disampaikan melalui **Indeks Standar Pencemar Udara (ISPU)** yang diatur dalam
Peraturan Menteri LHK Nomor P.14/MENLHK/SETJEN/KUM.1/7/2020. Nilai ISPU diambil dari polutan dengan indeks
tertinggi (parameter kritis), sehingga satu polutan yang dominan dapat menentukan kategori hari itu.

Pemerintah Provinsi DKI Jakarta mengelola lima stasiun pemantau dan membuka datanya melalui Satu Data Jakarta.
Data proyek mencakup ISPU harian **1 Januari 2010 – 28 Februari 2025** (5.538 baris, 11 kolom). Setiap hari diwakili
satu baris dari stasiun dengan ISPU tertinggi. Lima kategori disederhanakan menjadi tiga kelas: Sedang 57,6%,
Buruk 36,7%, dan Baik hanya 5,7%.
""")
    ui.catatan("<b>Tantangan data.</b> kelas tidak seimbang, ada nilai kosong, PM2,5 baru tersedia sejak 2021, "
               "dan kolom <code>max</code> serta <code>critical</code> langsung menentukan kategori, sehingga bila "
               "dipakai sebagai fitur model seolah sudah tahu jawabannya (kebocoran data).")
    st.markdown("**Random Forest** dipilih karena cocok untuk data tabel, mampu menangkap hubungan yang tidak lurus "
                "antar polutan, cukup tahan terhadap nilai sangat tinggi atau rendah, dan dapat menunjukkan "
                "tingkat kepentingan fitur yang mudah dipahami.")

with tab[1]:
    st.markdown("\n".join(f"{i}. {t}" for i, t in enumerate([
        "Bagaimana karakteristik data ISPU DKI Jakarta 2010 – Februari 2025, meliputi kategori, nilai yang hilang, "
        "dan ketersediaan data PM2,5?",
        "Bagaimana membangun model Random Forest untuk mengklasifikasikan kualitas udara ke dalam tiga kelas "
        "(Baik, Sedang, Buruk) berdasarkan kadar polutan?",
        "Seberapa baik kinerja model, diukur dengan akurasi, presisi, recall, F1-score, dan confusion matrix, "
        "terutama pada kelas yang datanya sedikit?",
        "Polutan apa yang paling berpengaruh terhadap penentuan kategori kualitas udara berdasarkan tingkat "
        "kepentingan fitur?",
        "Bagaimana pengaruh penggunaan PM2,5 (model tanpa dan dengan PM2,5) serta cara pembagian data "
        "(bertingkat dan menurut waktu) terhadap kinerja model?",
    ], start=1)))

with tab[2]:
    a, b = st.columns([1.3, 1])
    with a:
        st.markdown("#### Tujuan")
        st.markdown("""
1. Memeriksa kualitas data ISPU DKI Jakarta: distribusi kelas, nilai yang hilang, dan data tidak valid.
2. Menyiapkan data: membuang baris tidak valid, mengelompokkan lima kategori menjadi tiga kelas, membuang baris
   yang labelnya tidak sesuai, menangani nilai kosong, dan mengatasi kelas yang tidak seimbang.
3. Membangun model klasifikasi tiga kelas dengan Random Forest dari kadar polutan, tanpa memakai nilai ISPU
   tertinggi dan parameter kritis.
4. Menilai kinerja dengan akurasi, presisi, recall, F1 macro, dan confusion matrix, serta menyetel parameter model.
5. Mengidentifikasi polutan yang paling berpengaruh melalui tingkat kepentingan fitur.
""")
    with b:
        st.markdown("#### Manfaat")
        ui.kotak("Pemantauan udara", "<p>Memberi gambaran polutan yang paling menentukan kualitas udara "
                 "Jakarta sebagai bahan pertimbangan pemantauan dan pengendalian pencemaran.</p>")
        st.write("")
        ui.kotak("Bisa diulang", "<p>Alur analisis dapat dipakai ulang untuk kota lain, termasuk daerah "
                 "yang sering terkena kabut asap seperti Pekanbaru.</p>")

with tab[3]:
    st.markdown("""
1. Data sekunder ISPU harian DKI Jakarta 1 Januari 2010 – 28 Februari 2025 dari Satu Data Jakarta melalui Kaggle,
   sehingga hasilnya belum tentu berlaku untuk kota lain.
2. Setiap hari hanya diwakili satu baris dari stasiun dengan ISPU tertinggi, jadi data menggambarkan **kondisi
   terburuk**, bukan rata-rata kualitas udara Jakarta.
3. PM2,5 baru tersedia sejak 2021. Bila dipakai, jumlah data menjadi lebih sedikit; bila tidak, analisis mencakup
   periode yang lebih panjang.
4. Baris *Tidak Ada Data* (4 baris) dibuang. Kategori *Berbahaya* (1 baris) digabung ke kelas Buruk. Kelas Buruk
   bukan istilah resmi ISPU, sehingga tingkat keparahan Tidak Sehat, Sangat Tidak Sehat, dan Berbahaya tidak dibedakan.
5. Nilai ISPU tertinggi dan parameter kritis tidak dipakai sebagai fitur karena menentukan kategori secara langsung.
6. Algoritma utama adalah Random Forest; yang lain hanya pembanding sederhana. Proyek menentukan kelas pada
   **hari yang sama**, bukan meramalkan hari berikutnya.
7. Label kategori mengikuti ketentuan ISPU di data dan tidak diperiksa ulang terhadap kondisi kesehatan masyarakat.
""")

with tab[4]:
    risiko = pd.DataFrame([
        ["Label ditentukan dari nilai terbesar fitur", "Akurasi bisa tampak sangat tinggi tanpa model benar-benar istimewa",
         "Memakai pembanding aturan sederhana dan melaporkan F1 macro"],
        ["PM2,5 hanya ada sejak 2021", "Model skenario A tidak melihat polutan yang dominan pada periode terbaru",
         "Membandingkan skenario A dan B, serta pembagian menurut waktu"],
        ["Kelas Baik sedikit dan tidak merata menurut tahun (5,4% pada skenario A, 18 baris pada skenario B)",
         "Model cenderung condong ke kelas Sedang, hasil kelas Baik tidak stabil",
         "Pembagian bertingkat, bobot kelas, dan pelaporan hasil per kelas dengan hati-hati"],
        ["Kualitas label dan kolom max (20 baris label tidak sesuai, 43 baris max tidak cocok saat PM2,5 kosong)",
         "Dapat mengganggu pelatihan dan membuat fitur tidak lengkap",
         "20 baris dihapus dan dicatat, sisanya dicatat sebagai keterbatasan"],
        ["Cakupan data terbatas: hanya Jakarta dan hanya stasiun terburuk per hari; satuan nilai dan lisensi belum dipastikan",
         "Hasil belum tentu berlaku untuk kota lain dan bukan rata-rata kualitas udara",
         "Menyebutnya sebagai batasan, serta memeriksa satuan dan lisensi di sumber data"],
    ], columns=["Kendala atau risiko", "Dampak", "Rencana penanganan"])
    ui.tabel_df(risiko, tinggi=None)
    st.caption("Kebutuhan komputasi rendah (sekitar 5.500 baris) dan risiko privasi rendah karena data tidak memuat "
               "data pribadi.")

ui.footer()
