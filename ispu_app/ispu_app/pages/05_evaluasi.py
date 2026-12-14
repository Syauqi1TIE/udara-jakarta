"""Halaman Perbandingan Model dan Evaluasi."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core import config as C
from core import grafik, ui
from core.data import DataTidakAda, angka, hasil_evaluasi, matriks_konfusi
from core.model import muat_model

ui.judul("Perbandingan Model dan Evaluasi", kecil="Hasil evaluasi", suasana="senja", sub=
         ("Semua angka di halaman ini diambil dari hasil_evaluasi.csv dan notebook proyek. Metrik utama adalah "
         "F1 macro, yaitu rata-rata F1 ketiga kelas, karena jumlah data tiap kelas tidak seimbang."))

try:
    ev = hasil_evaluasi()
except DataTidakAda as e:
    ui.error_data(str(e))
    st.stop()

METRIK = ["Akurasi", "F1 macro", "Recall Baik", "Recall Sedang", "Recall Buruk"]
WARNA_METODE = {"Dummy (kelas terbanyak)": "#A3AAB4", "Aturan nilai terbesar": C.ABU, "Random Forest": ui.warna()["utama"]}

tab = st.tabs(["Tabel hasil", "Grafik F1 macro", "Confusion matrix", "Kepentingan fitur", "Catatan jujur"])

# ---------- Tabel ----------
with tab[0]:
    skenario = st.radio("Skenario", ["Semua"] + list(ev["Skenario"].unique()), horizontal=True)
    t = ev if skenario == "Semua" else ev[ev["Skenario"] == skenario]
    tampil = t[["Metode", "Skenario"] + METRIK]
    baris = []
    for _, r in tampil.iterrows():
        f1 = r["F1 macro"]
        sel_f1 = (f'<div class="batang"><div class="rel"><i style="width:{f1 * 100:.0f}%"></i></div>'
                  f'<b>{angka(f1)}</b></div>')
        baris.append([f"<b>{r['Metode']}</b>", r["Skenario"], angka(r["Akurasi"]), sel_f1]
                     + [angka(r[m]) for m in METRIK[2:]])
    ui.tabel(["Metode", "Skenario", "Akurasi", "F1 macro"] + METRIK[2:], baris, kanan=(2, 5, 6, 7), tinggi=None)
    st.write("")
    st.download_button("Unduh hasil_evaluasi.csv", ev[["Model"] + METRIK].to_csv(index=False).encode(),
                       "hasil_evaluasi.csv", "text/csv")
    st.markdown("**Keterangan skenario**")
    st.markdown(
        "- **A, pembagian bertingkat**: 5 polutan tanpa PM2,5, data diacak 80:20 dengan proporsi kelas dijaga "
        "(1.103 baris uji).\n"
        "- **A, pembagian menurut waktu**: latih 2010 – 2022, uji Januari 2023 – Februari 2025 (769 baris uji).\n"
        "- **B, pembagian bertingkat**: 6 polutan termasuk PM2,5, data 2021 – Februari 2025, 80:20 (300 baris uji, "
        "kelas Baik hanya 4 baris).")
    with st.expander("Parameter terbaik hasil grid search (dari notebook)"):
        ui.tabel_df(pd.DataFrame([
            ["A, bertingkat", 500, "tanpa batas", 2, "seimbang", "0,9305 (simpangan 0,0128)"],
            ["A, menurut waktu", 100, "tanpa batas", 2, "seimbang", "0,9555"],
            ["B, bertingkat", 100, "tanpa batas", 5, "seimbang", "0,9022 (simpangan 0,0294)"],
        ], columns=["Skenario", "Jumlah pohon", "Kedalaman", "Min. data per daun", "Bobot kelas",
                    "F1 macro validasi silang"]), tinggi=None)

# ---------- Grafik F1 ----------
with tab[1]:
    metrik = st.selectbox("Metrik", METRIK, index=1)
    fig = px.bar(ev, x=metrik, y="Skenario", color="Metode", barmode="group", orientation="h",
                 color_discrete_map=WARNA_METODE, text=ev[metrik].map(lambda v: angka(v)),
                 category_orders={"Metode": list(WARNA_METODE)})
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0, 1.12], title=metrik)
    fig.update_yaxes(title="", autorange="reversed")
    grafik.tampil(grafik.rapikan(fig, 460, f"{metrik} semua model"))

    rf = ev[ev["Metode"] == "Random Forest"]
    rad = go.Figure()
    for (_, r), w in zip(rf.iterrows(), [ui.warna()["utama"], C.ABU, "#8DB0DB"]):
        rad.add_trace(go.Scatterpolar(r=[r[m] for m in METRIK] + [r[METRIK[0]]], theta=METRIK + [METRIK[0]],
                                      name=r["Skenario"], fill="toself", opacity=.55, line=dict(color=w)))
    rad.update_layout(polar=dict(radialaxis=dict(range=[0, 1], gridcolor=ui.warna()["grid"]),
                                angularaxis=dict(gridcolor=ui.warna()["grid"]), bgcolor="rgba(0,0,0,0)"))
    grafik.tampil(grafik.rapikan(rad, 440, "Profil metrik Random Forest per skenario"))

# ---------- Confusion matrix ----------
with tab[2]:
    try:
        cm_semua = matriks_konfusi()
    except DataTidakAda as e:
        ui.error_data(str(e))
        cm_semua = {}
    if cm_semua:
        pilihan = list(cm_semua)
        urut = ["Random Forest - A bertingkat", "Random Forest - A waktu", "Random Forest - B bertingkat"]
        pilihan = [p for p in urut if p in pilihan] + [p for p in pilihan if p not in urut]
        c1, c2 = st.columns([1.3, 1])
        nama = c1.selectbox("Model", pilihan)
        tampil_persen = c2.toggle("Tampilkan persentase per baris (recall)", value=False)
        cm = np.array(cm_semua[nama]["matriks"])
        persen = cm / cm.sum(axis=1, keepdims=True) * 100
        z = persen if tampil_persen else cm
        teks = [[f"{cm[i, j]}<br>({persen[i, j]:.1f}%)".replace(".", ",") for j in range(3)] for i in range(3)]
        fig = go.Figure(go.Heatmap(
            z=z, x=[f"Tebakan {k}" for k in C.URUTAN], y=[f"Asli {k}" for k in C.URUTAN],
            colorscale=grafik.warna_heatmap(), text=teks, texttemplate="%{text}",
            hovertemplate="%{y} → %{x}<br>%{text}<extra></extra>", showscale=False))
        fig.update_yaxes(autorange="reversed")
        fig.update_traces(textfont=dict(size=15))
        grafik.tampil(grafik.rapikan(fig, 400, nama))
        st.caption(f"Sumber: {cm_semua[nama]['sumber']}. Total baris uji: {int(cm.sum())}.")
        benar = np.trace(cm)
        ui.catatan(f"Diagonal (kiri atas ke kanan bawah) adalah tebakan yang benar: <b>{benar}</b> dari "
                   f"<b>{int(cm.sum())}</b> baris. Kotak di luar diagonal adalah kesalahan.")
        if nama == "Random Forest - A waktu":
            ui.catatan("Dari 255 hari Buruk pada 2023 – Feb 2025, <b>205 hari tertebak Sedang</b>. "
                       "Hari Buruk pada periode ini kebanyakan karena PM2,5, yang tidak dilihat model A.",
                       "peringatan")
        if nama == "Random Forest - A bertingkat":
            ui.catatan("Kesalahan hanya terjadi antara kelas yang bertetangga (Baik–Sedang dan Sedang–Buruk). "
                       "Tidak ada hari Baik yang tertebak Buruk atau sebaliknya.")

# ---------- Kepentingan fitur ----------
with tab[3]:
    # Angka cadangan dari notebook (Tahap 8.5), dipakai bila model tidak bisa dimuat
    BAWAAN = {
        "A": {"o3": .495, "pm10": .283, "so2": .112, "no2": .065, "co": .046},
        "B": {"pm25": .564, "pm10": .187, "co": .096, "so2": .071, "o3": .054, "no2": .027},
    }
    PERMUTASI = {
        "A": {"o3": .473, "pm10": .263, "so2": .142, "no2": .061, "co": .031},
        "B": {"pm25": .542, "pm10": .120, "so2": .105, "co": .077, "o3": .062, "no2": .049},
    }
    jenis = st.radio("Cara mengukur", ["Bawaan Random Forest (penurunan ketidakmurnian)",
                                       "Permutation importance (penurunan F1 macro saat fitur diacak)"],
                     horizontal=False)
    kolom = st.columns(2)
    for kol, kode in zip(kolom, ["A", "B"]):
        if jenis.startswith("Bawaan"):
            hm = muat_model(kode)
            fitur = C.FITUR_A if kode == "A" else C.FITUR_B
            if hm.error is None:
                nilai = dict(zip(fitur, hm.model.named_steps["rf"].feature_importances_))
                sumber = "dihitung langsung dari model"
            else:
                nilai, sumber = BAWAAN[kode], "dari notebook (model tidak bisa dimuat)"
        else:
            nilai, sumber = PERMUTASI[kode], "dari notebook, data uji, 10 kali pengacakan"
        s = pd.Series(nilai).sort_values()
        fig = go.Figure(go.Bar(
            x=s.values, y=[C.LABEL_POLUTAN[i] for i in s.index], orientation="h",
            marker_color=[ui.warna()["utama"] if v == s.max() else C.ABU for v in s.values],
            text=[angka(v) for v in s.values], textposition="outside", cliponaxis=False))
        fig.update_xaxes(range=[0, max(s.max() * 1.25, .1)])
        with kol:
            grafik.tampil(grafik.rapikan(fig, 320, f"Model {kode}"))
            st.caption(f"Sumber: {sumber}.")
    ui.catatan("Pada model A, <b>O₃</b> paling berpengaruh, disusul PM10. Pada model B, <b>PM2,5</b> "
               "mengambil alih dengan selisih besar. Ini sesuai dengan polutan dominan tiap periode. "
               "Kedua cara pengukuran memberi urutan dua teratas yang sama.")

# ---------- Catatan jujur ----------
with tab[4]:
    ui.catatan("<b>Aturan nilai terbesar menyamai atau mengalahkan model B.</b> Pada skenario B, aturan "
               "sederhana \"ambil nilai polutan terbesar lalu cocokkan dengan batas ISPU\" mencapai akurasi dan "
               "F1 macro <b>1,000</b>, sedangkan Random Forest B mencapai F1 macro <b>0,902</b>. Ini wajar, "
               "karena label kategori ISPU memang <b>ditentukan dari nilai terbesar</b> di antara polutan. "
               "Begitu semua polutan tersedia, kategori bisa dihitung langsung tanpa model.", "peringatan")
    ui.catatan("<b>Model A terlihat bagus pada pembagian acak, tetapi tidak pada data baru.</b> F1 macro turun "
               "dari 0,925 (bertingkat) menjadi 0,408 (menurut waktu). Penyebabnya: sejak 2021 label lebih banyak "
               "ditentukan PM2,5 yang tidak dipakai model A, dan pola polutan lain ikut bergeser "
               "(median O₃ turun dari 86 ke 28, SO₂ naik dari 14 ke 40).", "peringatan")
    ui.catatan("<b>Kelas Baik sangat sedikit</b> pada skenario B (4 baris di data uji), sehingga angka per kelas "
               "Baik tidak bisa diandalkan.", "peringatan")
    ui.catatan("<b>Kesimpulan.</b> Aplikasi ini lebih berfungsi sebagai <b>demonstrasi alur machine learning</b> "
               "(pemeriksaan data, pembersihan, pembagian data, penyetelan, evaluasi yang jujur, dan analisis "
               "fitur) daripada alat pengganti perhitungan ISPU resmi. Nilai tambah model paling terasa pada "
               "skenario A, ketika PM2,5 tidak tersedia: F1 macro Random Forest (0,925) jauh di atas aturan "
               "nilai terbesar (0,798).")

ui.footer()
