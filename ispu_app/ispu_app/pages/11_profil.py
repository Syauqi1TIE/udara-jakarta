"""Profil Developer. Data diambil dari variabel di bagian atas app.py."""
from html import escape

import streamlit as st

from core import config as C
from core import latar, ui

P = C.PROFIL
ui.judul("Profil Developer", "Identitas pembuat proyek dan aplikasi ini.", kecil="Tentang pembuat", suasana="pagi")

kiri, kanan = st.columns([1, 1.7], gap="large")

with kiri:
    sampul = latar.data_uri("malam" if ui.tema_aktif() == "Malam" else "senja")
    ui.html(f"""
    <div class="profil">
      <div class="sampul" style="background-image:url({sampul})"></div>
      <div class="badan">
        {ui.foto_bulat(P.get('foto'), P.get('nama', ''))}
        <div class="nama">{escape(P.get('nama') or '-')}</div>
        <div class="nim">NIM {escape(P.get('nim') or '-')}</div>
        <div style="margin-top:.7rem"><span class="chip">{escape(P.get('prodi') or '')} · {escape(P.get('kelas') or '')}</span></div>
        <div style="margin-top:.6rem;color:var(--redup);font-weight:600">{escape(P.get('kampus') or '')}</div>
      </div>
    </div>""")
    foto = P.get("foto")
    if foto is None or not foto.exists():
        st.caption("Foto belum ada. Taruh file di assets/foto.jpg (lihat README).")

with kanan:
    st.subheader("Data diri")
    data = [
        ("Nama", P.get("nama")),
        ("NIM", P.get("nim")),
        ("Kampus", P.get("kampus")),
        ("Program studi", P.get("prodi")),
        ("Kelas", P.get("kelas")),
        ("Mata kuliah", P.get("mata_kuliah")),
        ("Dosen pengampu", P.get("dosen")),
        ("AIL/PLP", P.get("ail_plp")),
        ("Tahun ajaran", P.get("tahun_ajaran")),
    ]
    if P.get("email"):
        data.append(("Email", P.get("email")))
    if P.get("github"):
        data.append(("GitHub", P.get("github")))
    ui.tabel(["Keterangan", "Isi"],
             [[f"<span style='color:var(--redup);font-weight:600'>{escape(k)}</span>", f"<b>{escape(v or '-')}</b>"]
              for k, v in data])

st.header("Tentang aplikasi")
a, b, c = st.columns(3)
with a:
    ui.kotak("Teknologi", "<p>Python, Streamlit, scikit-learn 1.6.1, pandas, Plotly, joblib.</p>", kecil="01")
with b:
    ui.kotak("Model", "<p>Pipeline SimpleImputer (median) dan RandomForestClassifier, disetel dengan "
             "GridSearchCV dan validasi silang 5 lipatan.</p>", kecil="02")
with c:
    ui.kotak("Data", "<p>Air Quality Index in Jakarta (Kaggle, senadu34), sumber asli Satu Data Jakarta.</p>",
             kecil="03")

ui.footer()
