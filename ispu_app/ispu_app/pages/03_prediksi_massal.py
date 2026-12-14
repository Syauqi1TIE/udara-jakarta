"""Halaman tambahan: prediksi banyak baris dari file CSV."""
import io

import pandas as pd
import plotly.express as px
import streamlit as st

from core import config as C
from core import grafik, ui
from core.model import prediksi_tabel

ui.judul("Prediksi dari File CSV",
         "Unggah file CSV berisi banyak baris nilai polutan. Baris yang punya PM2,5 diprediksi dengan "
         "model B, sisanya dengan model A. Hasilnya bisa diunduh.",
         kecil="Prediksi banyak data", suasana="pagi")

st.subheader("1. Siapkan file")

with st.expander("Lihat format file yang diterima", expanded=False):
    st.markdown(
        "- Kolom wajib: `pm10`, `so2`, `co`, `o3`, `no2` (huruf kecil).\n"
        "- Kolom `pm25` boleh ada atau tidak. Bila kosong pada suatu baris, baris itu memakai model A.\n"
        "- Kolom lain (misalnya `tanggal`, `stasiun`) boleh ada dan akan ikut ditampilkan.\n"
        "- Nilai adalah **nilai indeks ISPU** (bukan µg/m³), angka 0 sampai 500. "
        "Sel kosong diisi median data latih oleh model.\n"
        "- Maksimal 10.000 baris.")
    contoh = pd.DataFrame({
        "tanggal": ["2025-01-19", "2022-11-21", "2022-06-22", "2015-03-01"],
        "pm25": [50, 62, 123, None], "pm10": [29, 40, 71, 45], "so2": [34, 51, 47, 12],
        "co": [12, 11, 17, 20], "o3": [10, 29, 72, 60], "no2": [20, 19, 27, 10],
    })
    ui.tabel_df(contoh, desimal={"pm25": 0}, tinggi=None)
    st.download_button("Unduh templat CSV", contoh.to_csv(index=False).encode(),
                       "templat_prediksi_ispu.csv", "text/csv")

st.subheader("2. Unggah file")
berkas = st.file_uploader("Pilih file CSV", type=["csv"])
if berkas is None:
    st.info("Belum ada file. Unduh templat di atas bila ingin mencoba.")
    ui.footer()
    st.stop()

# ---------- Baca dan validasi ----------
try:
    mentah = berkas.getvalue()
    df = pd.read_csv(io.BytesIO(mentah), sep=None, engine="python")
except Exception as e:
    st.error(f"File tidak bisa dibaca sebagai CSV: {e}")
    st.stop()

df.columns = [str(c).strip().lower().replace(".", "").replace(",", "") for c in df.columns]
df = df.rename(columns={"pm2.5": "pm25", "pm2,5": "pm25", "pm_25": "pm25"})
kurang = [f for f in C.FITUR_A if f not in df.columns]
if kurang:
    st.error(f"Kolom wajib belum ada: {', '.join(kurang)}. Lihat format file di atas.")
    st.stop()
if len(df) == 0:
    st.error("File tidak berisi baris data.")
    st.stop()
if len(df) > 10_000:
    st.warning("File lebih dari 10.000 baris, hanya 10.000 baris pertama yang diproses.")
    df = df.head(10_000)
if "pm25" not in df.columns:
    df["pm25"] = pd.NA

kolom_num = C.KOLOM_POLUTAN
for k in kolom_num:
    df[k] = pd.to_numeric(df[k], errors="coerce")
tidak_valid = ((df[kolom_num] < 0) | (df[kolom_num] > 500)).any(axis=1)
semua_kosong = df[C.FITUR_A].isna().all(axis=1) & df["pm25"].isna()
if tidak_valid.any():
    st.warning(f"{int(tidak_valid.sum())} baris punya nilai di luar 0–500 dan dilewati.")
if semua_kosong.any():
    st.warning(f"{int(semua_kosong.sum())} baris tidak punya nilai polutan sama sekali dan dilewati.")
dipakai = df[~tidak_valid & ~semua_kosong].copy()
if dipakai.empty:
    st.error("Tidak ada baris yang bisa diprediksi.")
    st.stop()

# ---------- Prediksi ----------
try:
    with st.spinner("Memprediksi..."):
        hasil = prediksi_tabel(dipakai)
except Exception as e:
    st.error(f"Prediksi gagal: {e}")
    st.stop()

st.subheader("3. Hasil")
c1, c2, c3 = st.columns(3)
with c1:
    ui.angka_ringkas("Baris diprediksi", f"{len(hasil):,}".replace(",", "."))
with c2:
    ui.angka_ringkas("Memakai model A", str(int((hasil['model_dipakai'] == 'A').sum())), "tanpa PM2,5")
with c3:
    ui.angka_ringkas("Memakai model B", str(int((hasil['model_dipakai'] == 'B').sum())), "dengan PM2,5")

st.write("")
jumlah = hasil["prediksi"].value_counts().reindex(C.URUTAN, fill_value=0).reset_index()
jumlah.columns = ["Kelas", "Jumlah"]
fig = px.bar(jumlah, x="Kelas", y="Jumlah", color="Kelas", color_discrete_map=C.WARNA_KELAS, text="Jumlah")
grafik.tampil(grafik.rapikan(fig, 300, "Jumlah hasil prediksi per kelas"))


ui.tabel_df(hasil.head(300), desimal={k: 0 for k in C.KOLOM_POLUTAN} | {f"peluang_{k.lower()}": 3 for k in C.URUTAN})
if len(hasil) > 300:
    st.caption(f"Tabel menampilkan 300 baris pertama dari {len(hasil)} baris. Semua baris ada di file unduhan.")
st.download_button("Unduh hasil prediksi (CSV)", hasil.to_csv(index=False).encode("utf-8"),
                   "hasil_prediksi_ispu.csv", "text/csv", type="primary")
ui.catatan("Baris yang memakai model A (tanpa PM2,5) kurang andal untuk data 2021 ke atas.", "peringatan")
ui.footer()
