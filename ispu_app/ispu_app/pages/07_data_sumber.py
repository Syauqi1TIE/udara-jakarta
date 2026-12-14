"""Halaman Data dan Sumber: pratinjau, pencarian, filter, unduh, penjelasan kolom, dan sumber."""
import pandas as pd
import streamlit as st

from core import config as C
from core import ui
from core.data import DataTidakAda, angka, baca_bytes, data_asli, data_bersih

ui.judul("Data dan Sumber",
         "Unduh dataset, lihat dan saring isinya, pahami arti tiap kolom, dan cek sumber datanya.",
         kecil="Informasi", suasana="kabut")

# ---------- Unduh ----------
st.subheader("1. Unduh dataset")
u1, u2 = st.columns(2)
with u1:
    with st.container(border=True):
        st.markdown("**Data asli** · `ispu_dki_all.csv`")
        st.caption("5.538 baris, 11 kolom, apa adanya dari Kaggle.")
        isi = baca_bytes(str(C.FILE_DATA_ASLI))
        if isi:
            st.download_button("Unduh data asli", isi, "ispu_dki_all.csv", "text/csv",
                               use_container_width=True, type="primary")
        else:
            st.error("File `data/ispu_dki_all.csv` tidak ditemukan.")
with u2:
    with st.container(border=True):
        st.markdown("**Data bersih** · `ispu_bersih.csv`")
        st.caption("5.514 baris, 12 kolom, sudah ada kolom `kelas`.")
        isi = baca_bytes(str(C.FILE_DATA_BERSIH))
        if isi:
            st.download_button("Unduh data bersih", isi, "ispu_bersih.csv", "text/csv",
                               use_container_width=True, type="primary")
        else:
            st.error("File `data/ispu_bersih.csv` tidak ditemukan.")

# ---------- Pratinjau ----------
st.subheader("2. Lihat isi tabel")
pilih = st.radio("Dataset", ["Data bersih", "Data asli"], horizontal=True)
try:
    df = data_bersih().drop(columns=["tahun", "bulan"]) if pilih == "Data bersih" else data_asli()
except DataTidakAda as e:
    ui.error_data(str(e))
    st.stop()

with st.container(border=True):
    a, b, c = st.columns([1.4, 1.2, 1.2])
    cari = a.text_input("Cari (stasiun, kategori, polutan kritis, tanggal)", placeholder="contoh: Kelapa Gading")
    stasiun = b.multiselect("Stasiun", sorted(df["stasiun"].dropna().unique()), placeholder="Semua stasiun")
    kategori = c.multiselect("Kategori ISPU", sorted(df["categori"].dropna().unique()), placeholder="Semua kategori")
    d1, d2 = st.columns(2)
    tmin, tmax = df["tanggal"].min().date(), df["tanggal"].max().date()
    rentang = d1.date_input("Rentang tanggal", (tmin, tmax), min_value=tmin, max_value=tmax, format="DD/MM/YYYY")
    hanya_pm25 = d2.toggle("Hanya baris yang punya nilai PM2,5", value=False)

t = df
if cari:
    kunci = cari.strip().lower()
    teks = (t["stasiun"].astype(str) + " " + t["categori"].astype(str) + " " + t["critical"].astype(str)
            + " " + t["tanggal"].dt.strftime("%Y-%m-%d")).str.lower()
    t = t[teks.str.contains(kunci, regex=False)]
if stasiun:
    t = t[t["stasiun"].isin(stasiun)]
if kategori:
    t = t[t["categori"].isin(kategori)]
if isinstance(rentang, (tuple, list)) and len(rentang) == 2:
    t = t[t["tanggal"].dt.date.between(rentang[0], rentang[1])]
if hanya_pm25:
    t = t[t["pm25"].notna()]

PER_HALAMAN = 25
jumlah_hal = max(1, -(-len(t) // PER_HALAMAN))
h1, h2 = st.columns([3, 1], vertical_alignment="bottom")
h1.caption(f"Menampilkan **{angka(len(t), 0)}** dari {angka(len(df), 0)} baris, {PER_HALAMAN} baris per halaman.")
hal = h2.number_input(f"Halaman (1 – {jumlah_hal})", 1, jumlah_hal, 1, step=1)
ui.tabel_df(t.iloc[(hal - 1) * PER_HALAMAN: hal * PER_HALAMAN],
            desimal={k: 0 for k in C.KOLOM_POLUTAN + ["max"]}, tinggi=None)
if len(t) < len(df):
    st.download_button("Unduh hasil filter (CSV)", t.to_csv(index=False).encode("utf-8"),
                       "ispu_hasil_filter.csv", "text/csv")

# ---------- Penjelasan kolom ----------
st.subheader("3. Penjelasan kolom")
kolom = pd.DataFrame([
    ["tanggal", "tanggal", "Tanggal pengukuran (satu baris per hari)"],
    ["stasiun", "teks", "Stasiun yang mencatat ISPU tertinggi pada hari itu (DKI1 – DKI5)"],
    ["pm25", "angka", "Partikel halus berukuran ≤ 2,5 mikrometer, baru tersedia sejak 2021"],
    ["pm10", "angka", "Partikel berukuran ≤ 10 mikrometer"],
    ["so2", "angka", "Sulfur dioksida"],
    ["co", "angka", "Karbon monoksida"],
    ["o3", "angka", "Ozon"],
    ["no2", "angka", "Nitrogen dioksida"],
    ["max", "angka", "Nilai ISPU tertinggi di antara semua polutan pada hari itu (tidak dipakai sebagai fitur)"],
    ["critical", "teks", "Polutan dengan nilai tertinggi atau parameter kritis (tidak dipakai sebagai fitur)"],
    ["categori", "teks", "Kategori ISPU resmi: Baik, Sedang, Tidak Sehat, Sangat Tidak Sehat, Berbahaya"],
    ["kelas", "teks", "Hanya di data bersih: Baik, Sedang, atau Buruk (gabungan tiga kategori terburuk)"],
], columns=["Kolom", "Tipe", "Keterangan"])
ui.tabel_df(kolom, tinggi=None)
ui.catatan("Nilai pada kolom polutan kemungkinan adalah <b>nilai indeks ISPU</b>, bukan kadar dalam µg/m³. "
           "Buktinya, pada 5.491 dari 5.534 baris valid, nilai <code>max</code> sama persis dengan nilai terbesar "
           "di antara kolom polutan.")

with st.expander("Apa saja yang diubah dari data asli ke data bersih?"):
    st.markdown(
        "1. **4 baris** berkategori *Tidak Ada Data* dibuang (semua kolom polutannya kosong).\n"
        "2. Lima kategori dikelompokkan menjadi **3 kelas**. Kategori *Berbahaya* (1 baris) masuk ke kelas Buruk.\n"
        "3. **20 baris** yang kelasnya tidak sesuai dengan nilai `max` menurut batas ISPU dibuang. "
        "Semuanya dari Desember 2024 di stasiun DKI1 Bunderan HI.\n"
        "4. Nilai ekstrem **tidak** dihapus karena merupakan kejadian polusi nyata.\n"
        "5. Nilai kosong **tidak** diisi di file ini. Pengisian median dilakukan di dalam model, hanya dari data latih.")

# ---------- Sumber ----------
st.subheader("4. Sumber data")
s1, s2 = st.columns(2)
with s1:
    ui.kotak("Kaggle",
             f"<p><b>Air Quality Index in Jakarta</b> oleh <b>senadu34</b>.</p>"
             f"<p><a href='{C.URL_KAGGLE}' target='_blank'>{C.URL_KAGGLE}</a></p>")
with s2:
    ui.kotak("Penyedia data asli",
             f"<p>Pemerintah Provinsi DKI Jakarta melalui portal <b>Satu Data Jakarta</b>.</p>"
             f"<p><a href='{C.URL_SATU_DATA}' target='_blank'>{C.URL_SATU_DATA}</a></p>")
st.caption("Data bersifat sekunder. Lisensi dan satuan nilai mengikuti ketentuan di sumber aslinya.")

ui.footer()
