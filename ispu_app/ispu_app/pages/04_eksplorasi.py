"""Halaman Eksplorasi Data: grafik interaktif Plotly dengan filter tahun, stasiun, dan kelas."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core import config as C
from core import grafik, ui
from core.data import DataTidakAda, angka, data_bersih

ui.judul("Eksplorasi Data",
         "Grafik dari data bersih (5.514 baris). Atur filter dulu, lalu pilih tab grafik yang ingin dilihat. "
         "Arahkan kursor ke grafik untuk melihat angkanya.",
         kecil="Analisis data", suasana="kabut")

try:
    df = data_bersih()
except DataTidakAda as e:
    ui.error_data(str(e))
    st.stop()

NAMA_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

# ---------- Filter ----------
with st.container(border=True):
    st.subheader("1. Filter data")
    f1, f2, f3 = st.columns([1.3, 1.4, 1])
    th_min, th_max = int(df["tahun"].min()), int(df["tahun"].max())
    rentang = f1.slider("Rentang tahun", th_min, th_max, (th_min, th_max))
    daftar_stasiun = sorted(df["stasiun"].unique())
    stasiun = f2.multiselect("Stasiun", daftar_stasiun, default=daftar_stasiun,
                             placeholder="Pilih stasiun")
    kelas = f3.multiselect("Kelas", C.URUTAN, default=C.URUTAN, placeholder="Pilih kelas")

d = df[df["tahun"].between(*rentang) & df["stasiun"].isin(stasiun) & df["kelas"].isin(kelas)]
if d.empty:
    st.warning("Tidak ada data yang cocok dengan filter. Longgarkan filternya.")
    st.stop()

st.subheader("2. Ringkasan data terpilih")
m1, m2, m3, m4 = st.columns(4)
with m1:
    ui.angka_ringkas("Baris terpilih", angka(len(d), 0), f"dari {angka(len(df), 0)} baris")
for kol, k in zip((m2, m3, m4), C.URUTAN):
    with kol:
        n = int((d["kelas"] == k).sum())
        ui.angka_ringkas(f"Kelas {k}", angka(n, 0), f"{angka(n / len(d) * 100, 1)}% dari data terpilih")

st.subheader("3. Grafik")

tab = st.tabs(["Distribusi kelas", "Polutan per kelas", "Korelasi", "Tren per tahun",
               "Stasiun dan bulan", "Polutan dominan"])

# ---------- 1. Distribusi kelas ----------
with tab[0]:
    a, b = st.columns([1, 1.4])
    jml = d["kelas"].value_counts().reindex(C.URUTAN).dropna().reset_index()
    jml.columns = ["Kelas", "Jumlah"]
    fig = px.pie(jml, names="Kelas", values="Jumlah", hole=.55, color="Kelas",
                 color_discrete_map=C.WARNA_KELAS)
    fig.update_traces(textinfo="percent+label", sort=False)
    with a:
        grafik.tampil(grafik.rapikan(fig, 360, "Proporsi kelas"))
    per_th = d.groupby(["tahun", "kelas"]).size().reset_index(name="Jumlah")
    fig = px.bar(per_th, x="tahun", y="Jumlah", color="kelas", category_orders={"kelas": C.URUTAN},
                 color_discrete_map=C.WARNA_KELAS, labels={"tahun": "Tahun", "kelas": "Kelas"})
    fig.update_xaxes(dtick=1)
    with b:
        grafik.tampil(grafik.rapikan(fig, 360, "Jumlah hari per kelas menurut tahun"))
    ui.catatan("Data tidak seimbang: kelas Sedang paling banyak, kelas Baik paling sedikit dan "
               "terkumpul di beberapa tahun saja (misalnya 2010). Karena itu model memakai "
               "<b>bobot kelas</b> dan dinilai dengan <b>F1 macro</b>.")

# ---------- 2. Polutan per kelas ----------
with tab[1]:
    p1, p2 = st.columns([1, 1])
    pol = p1.selectbox("Pilih polutan", C.KOLOM_POLUTAN, format_func=lambda x: C.LABEL_POLUTAN[x])
    jenis = p2.radio("Jenis grafik", ["Kotak (boxplot)", "Biola (violin)", "Histogram"], horizontal=True)
    dd = d.dropna(subset=[pol])
    if dd.empty:
        st.info(f"Tidak ada nilai {C.LABEL_POLUTAN[pol]} pada data terpilih. "
                "Ingat, PM2,5 baru tersedia sejak 2021.")
    else:
        lab = {pol: f"Nilai indeks {C.LABEL_POLUTAN[pol]}", "kelas": "Kelas"}
        if jenis.startswith("Kotak"):
            fig = px.box(dd, x="kelas", y=pol, color="kelas", category_orders={"kelas": C.URUTAN},
                         color_discrete_map=C.WARNA_KELAS, points="outliers", labels=lab)
        elif jenis.startswith("Biola"):
            fig = px.violin(dd, x="kelas", y=pol, color="kelas", category_orders={"kelas": C.URUTAN},
                            color_discrete_map=C.WARNA_KELAS, box=True, labels=lab)
        else:
            fig = px.histogram(dd, x=pol, color="kelas", category_orders={"kelas": C.URUTAN},
                               color_discrete_map=C.WARNA_KELAS, nbins=50, barmode="overlay",
                               histnorm="probability density", opacity=.6, labels=lab)
        fig.update_layout(showlegend=jenis == "Histogram")
        grafik.tampil(grafik.rapikan(fig, 420, f"Sebaran {C.LABEL_POLUTAN[pol]} menurut kelas"))
        ring = dd.groupby("kelas")[pol].agg(["count", "median", "mean", "min", "max"]).reindex(C.URUTAN).dropna(how="all")
        ring.columns = ["Jumlah terisi", "Median", "Rata-rata", "Minimum", "Maksimum"]
        ui.tabel_df(ring.reset_index(names="Kelas"), tinggi=None)
        if pol == "pm25":
            st.caption("PM2,5 hanya terisi sejak 2021, jadi grafik ini hanya mewakili periode tersebut.")

    with st.expander("Lihat semua polutan sekaligus"):
        panjang = d.melt(id_vars="kelas", value_vars=C.KOLOM_POLUTAN, var_name="polutan", value_name="nilai").dropna()
        panjang["polutan"] = panjang["polutan"].map(C.LABEL_POLUTAN)
        fig = px.box(panjang, x="polutan", y="nilai", color="kelas", category_orders={"kelas": C.URUTAN},
                     color_discrete_map=C.WARNA_KELAS, points=False,
                     labels={"polutan": "Polutan", "nilai": "Nilai indeks", "kelas": "Kelas"})
        grafik.tampil(grafik.rapikan(fig, 440))

# ---------- 3. Korelasi ----------
with tab[2]:
    metode = st.radio("Metode korelasi", ["pearson", "spearman"], horizontal=True,
                      format_func=lambda x: {"pearson": "Pearson (hubungan lurus)",
                                             "spearman": "Spearman (urutan)"}[x])
    kor = d[C.KOLOM_POLUTAN].corr(method=metode).rename(index=C.LABEL_POLUTAN, columns=C.LABEL_POLUTAN)
    fig = go.Figure(go.Heatmap(
        z=kor.values, x=kor.columns, y=kor.index, zmin=-1, zmax=1,
        colorscale=[[0, C.WARNA_KELAS["Buruk"]], [0.5, ui.warna()["latar2"]], [1, ui.warna()["utama"]]],
        text=np.round(kor.values, 2), texttemplate="%{text}", hovertemplate="%{y} – %{x}: %{z:.2f}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed")
    grafik.tampil(grafik.rapikan(fig, 460, "Korelasi antar polutan"))
    ui.catatan("Angka mendekati 1 berarti dua polutan cenderung naik bersama, mendekati −1 berarti "
               "berlawanan, dan mendekati 0 berarti hampir tidak berhubungan. Korelasi dengan PM2,5 "
               "hanya dihitung dari data sejak 2021.")

# ---------- 4. Tren per tahun ----------
with tab[3]:
    t1, t2 = st.columns([1.2, 1])
    pilih = t1.multiselect("Polutan", C.KOLOM_POLUTAN, default=["pm25", "pm10", "o3", "so2"],
                           format_func=lambda x: C.LABEL_POLUTAN[x])
    ukuran = t2.radio("Ukuran", ["median", "mean"], horizontal=True,
                      format_func=lambda x: {"median": "Median", "mean": "Rata-rata"}[x])
    if pilih:
        tren = d.groupby("tahun")[pilih].agg(ukuran).reset_index().melt("tahun", var_name="polutan", value_name="nilai")
        tren["polutan"] = tren["polutan"].map(C.LABEL_POLUTAN)
        fig = px.line(tren.dropna(), x="tahun", y="nilai", color="polutan", markers=True,
                      color_discrete_sequence=C.PALET_SERI,
                      labels={"tahun": "Tahun", "nilai": f"{'Median' if ukuran == 'median' else 'Rata-rata'} nilai indeks",
                              "polutan": "Polutan"})
        fig.update_xaxes(dtick=1)
        grafik.tampil(grafik.rapikan(fig, 420, "Tren nilai polutan per tahun"))
    persen = (pd.crosstab(d["tahun"], d["kelas"], normalize="index") * 100).reindex(columns=C.URUTAN).fillna(0)
    fig = go.Figure()
    for k in C.URUTAN:
        fig.add_trace(go.Scatter(x=persen.index, y=persen[k], name=k, stackgroup="satu", mode="lines",
                                 line=dict(width=.5, color=C.WARNA_KELAS[k]),
                                 hovertemplate=f"{k}: " + "%{y:.1f}%<extra></extra>"))
    fig.update_xaxes(dtick=1, title="Tahun")
    fig.update_yaxes(title="% hari", range=[0, 100])
    grafik.tampil(grafik.rapikan(fig, 360, "Proporsi kelas per tahun (%)"))
    ui.catatan("Sejak 2021 median O₃ turun tajam, sedangkan SO₂ dan NO₂ naik. Pergeseran pola ini "
               "menjadi salah satu alasan model A kurang andal untuk data periode terbaru.")

# ---------- 5. Stasiun dan bulan ----------
with tab[4]:
    s1, s2 = st.columns(2)
    mode = s1.radio("Tampilkan sebagai", ["Jumlah hari", "Persentase"], horizontal=True, key="mode_stasiun")
    norm = "index" if mode == "Persentase" else False
    st_tab = pd.crosstab(d["stasiun"], d["kelas"], normalize=norm).reindex(columns=C.URUTAN).fillna(0)
    if norm:
        st_tab = st_tab * 100
    panjang = st_tab.reset_index().melt("stasiun", var_name="kelas", value_name="nilai")
    fig = px.bar(panjang, y="stasiun", x="nilai", color="kelas", orientation="h",
                 color_discrete_map=C.WARNA_KELAS, category_orders={"kelas": C.URUTAN},
                 labels={"stasiun": "", "nilai": mode, "kelas": "Kelas"})
    grafik.tampil(grafik.rapikan(fig, 380, "Kelas menurut stasiun"))

    bl = pd.crosstab(d["bulan"], d["kelas"], normalize="index" if norm else False).reindex(columns=C.URUTAN).fillna(0)
    bl = bl.reindex(range(1, 13), fill_value=0)
    if norm:
        bl = bl * 100
    bl.index = NAMA_BULAN
    panjang = bl.reset_index(names="bulan").melt("bulan", var_name="kelas", value_name="nilai")
    fig = px.bar(panjang, x="bulan", y="nilai", color="kelas", color_discrete_map=C.WARNA_KELAS,
                 category_orders={"kelas": C.URUTAN, "bulan": NAMA_BULAN},
                 labels={"bulan": "Bulan", "nilai": mode, "kelas": "Kelas"})
    grafik.tampil(grafik.rapikan(fig, 380, "Kelas menurut bulan"))
    ui.catatan("Hari Baik paling sering muncul pada Desember – Februari (musim hujan), sedangkan "
               "hari Buruk lebih sering pada Mei – November.")

# ---------- 6. Polutan dominan ----------
with tab[5]:
    dd = d.dropna(subset=["critical"]).copy()
    dd["periode"] = np.where(dd["tahun"] < 2021, "Sebelum 2021", "Sejak 2021")
    prop = (pd.crosstab(dd["critical"], dd["periode"], normalize="columns") * 100).round(1)
    panjang = prop.reset_index().melt("critical", var_name="periode", value_name="persen")
    panjang["critical"] = panjang["critical"].replace({"PM25": "PM2,5", "SO2": "SO₂", "O3": "O₃", "NO2": "NO₂"})
    fig = px.bar(panjang, x="critical", y="persen", color="periode", barmode="group",
                 color_discrete_sequence=[C.ABU, ui.warna()["utama"]],
                 category_orders={"periode": ["Sebelum 2021", "Sejak 2021"]},
                 labels={"critical": "Parameter kritis", "persen": "% hari", "periode": "Periode"})
    grafik.tampil(grafik.rapikan(fig, 400, "Polutan dominan (parameter kritis) per periode"))
    ui.catatan("Pada data lengkap, sebelum 2021 polutan dominan adalah O₃ (72,4%) dan PM10 (23,4%). "
               "Sejak 2021, PM2,5 mendominasi (90,6% hari). Angka pada grafik mengikuti filter yang dipilih.")

ui.footer()
