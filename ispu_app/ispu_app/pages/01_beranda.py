"""Beranda: banner, kondisi terakhir di data, peta stasiun, angka utama, dan ringkasan proyek."""
import pandas as pd
import streamlit as st

from core import config as C
from core import grafik, ui
from core.data import DataTidakAda, angka, data_bersih, hasil_evaluasi

ui.judul("Kualitas Udara Jakarta, Dibaca oleh Random Forest",
         "Aplikasi ini menebak kelas kualitas udara harian DKI Jakarta, yaitu Baik, Sedang, atau Buruk, "
         "dari nilai enam polutan. Dilatih dengan data ISPU 2010 sampai Februari 2025.",
         kecil="Proyek Machine Learning", suasana="senja")

try:
    df = data_bersih()
    ev = hasil_evaluasi()
except DataTidakAda as e:
    ui.error_data(str(e))
    ui.footer()
    st.stop()

# ---------- Kondisi terakhir dan peta ----------
kiri, kanan = st.columns([1, 1.55], gap="large")

with kiri:
    st.subheader("Kondisi terakhir di data")
    akhir = df.sort_values("tanggal").iloc[-1]
    fitur = [f for f in C.KOLOM_POLUTAN if pd.notna(akhir[f])]
    utama = max(fitur, key=lambda f: akhir[f])
    ui.kartu_aqi(
        akhir["kelas"], f"{akhir['max']:.0f}", "ISPU",
        f"Kategori resmi: {str(akhir['categori']).title()}",
        f"Polutan utama: <b>{C.LABEL_POLUTAN[utama]}</b>",
        akhir["tanggal"].strftime("%d %b %Y"),
        [("Stasiun", str(akhir["stasiun"]).split(" (")[0]),
         ("PM2,5", f"{akhir['pm25']:.0f}" if pd.notna(akhir["pm25"]) else "–"),
         ("PM10", f"{akhir['pm10']:.0f}" if pd.notna(akhir["pm10"]) else "–")],
    )
    st.caption(f"Data asli tanggal {akhir['tanggal'].strftime('%d %B %Y')}, "
               f"stasiun {akhir['stasiun']}. Angka adalah nilai indeks ISPU.")
    st.write("")
    if st.button("Coba prediksi sendiri", type="primary", use_container_width=True):
        st.switch_page("pages/02_prediksi.py")

with kanan:
    st.subheader("Stasiun pemantau")
    ring = (df[df["stasiun"].isin(C.LOKASI_STASIUN)]
            .groupby("stasiun")
            .agg(hari=("kelas", "size"),
                 persen_buruk=("kelas", lambda s: (s == "Buruk").mean() * 100),
                 kelas_dominan=("kelas", lambda s: s.value_counts().idxmax()))
            .reset_index())
    ring["lat"] = ring["stasiun"].map(lambda s: C.LOKASI_STASIUN[s][0])
    ring["lon"] = ring["stasiun"].map(lambda s: C.LOKASI_STASIUN[s][1])
    ring["label"] = ring["stasiun"].str.extract(r"\((.*)\)")[0]
    with st.container(border=True):
        grafik.tampil(grafik.peta_stasiun(ring))
    st.caption("Ukuran titik = jumlah hari stasiun itu mencatat ISPU tertinggi Jakarta. Warna = kelas yang paling "
               "sering muncul. Letak titik adalah perkiraan lokasi stasiun.")

# ---------- Angka utama ----------
st.header("Sekilas proyek")
rf = ev[ev["Metode"] == "Random Forest"]
terbaik = rf.loc[rf["F1 macro"].idxmax()]
k1, k2, k3, k4 = st.columns(4)
with k1:
    ui.angka_ringkas("Jumlah data", angka(len(df), 0), "baris data bersih, 2010 – Feb 2025")
with k2:
    ui.angka_ringkas("Jumlah kelas", "3", f"{ui.kelas('Baik')} {ui.kelas('Sedang')} {ui.kelas('Buruk')}")
with k3:
    ui.angka_ringkas("Jumlah fitur", "5 / 6", "model A tanpa PM2,5 / model B dengan PM2,5")
with k4:
    ui.angka_ringkas("Model terbaik", angka(terbaik["F1 macro"]),
                     f"F1 macro, RF {terbaik['Model'].split(' - ')[1]}, akurasi {angka(terbaik['Akurasi'])}")

st.write("")
a, b, c = st.columns(3)
with a:
    ui.kotak("Data", "<p>ISPU harian DKI Jakarta, 1 Januari 2010 sampai 28 Februari 2025 "
             "(5.538 baris, 11 kolom). Satu baris per hari dari stasiun dengan ISPU tertinggi.</p>"
             "<p>Setelah dibersihkan tersisa 5.514 baris.</p>", kecil="01")
with b:
    ui.kotak("Target", "<p>Lima kategori ISPU disederhanakan menjadi tiga kelas, yaitu Baik, Sedang, dan Buruk.</p>"
             "<p>Buruk adalah gabungan Tidak Sehat, Sangat Tidak Sehat, dan Berbahaya.</p>", kecil="02")
with c:
    ui.kotak("Model", "<p><b>Model A</b>: PM10, SO₂, CO, O₃, NO₂ (seluruh periode).</p>"
             "<p><b>Model B</b>: ditambah PM2,5 (data 2021 – Feb 2025).</p>"
             "<p>Keduanya: isi nilai kosong dengan median, lalu Random Forest.</p>", kecil="03")

# ---------- Temuan ----------
st.header("Temuan utama")
ui.tabel(["Temuan", "Keterangan"], [
    ["<b>Polutan paling berpengaruh</b>", "O₃ lalu PM10 pada model A; PM2,5 pada model B."],
    ["<b>Model A, data diacak</b>", "F1 macro <b>0,925</b>, di atas tebakan kelas terbanyak (0,244) dan aturan nilai terbesar (0,798)."],
    ["<b>Model A, data terbaru</b>", "F1 macro turun ke <b>0,408</b> saat diuji pada 2023 – Feb 2025. Model A kurang andal untuk periode terbaru."],
    ["<b>Model B dan aturan sederhana</b>", "Aturan nilai terbesar mencapai F1 macro <b>1,000</b>, lebih tinggi dari model B (0,902), "
                                            "karena label ISPU memang ditentukan dari nilai polutan terbesar."],
], tinggi=None)
ui.catatan("Karena itu, aplikasi ini lebih tepat dilihat sebagai <b>demonstrasi alur machine learning</b>, "
           "bukan pengganti perhitungan ISPU resmi.", "peringatan")

# ---------- Cara memakai ----------
st.header("Cara memakai aplikasi")
ui.langkah([
    ("Prediksi", "Isi nilai polutan, atau pilih salah satu contoh data, lalu tekan Prediksi."),
    ("Prediksi dari file CSV", "Unggah banyak baris sekaligus dan unduh hasilnya (menu Prediksi)."),
    ("Eksplorasi", "Lihat grafik sebaran data dengan filter tahun, stasiun, dan kelas."),
    ("Evaluasi", "Bandingkan kinerja semua model, confusion matrix, dan polutan paling berpengaruh."),
    ("Informasi", "Sumber data, latar belakang proyek, panduan ISPU, tanya jawab, dan profil developer."),
])

ui.footer()
