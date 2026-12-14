"""Halaman Penjelasan Algoritma: Random Forest dengan bahasa sederhana, ilustrasi, dan alur proyek."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core import config as C
from core import grafik, ui
from core.model import muat_model

ui.judul("Penjelasan Algoritma Random Forest",
         "Penjelasan singkat dengan bahasa sederhana: dari satu pohon keputusan sampai ratusan pohon yang "
         "memberi suara bersama, lalu alur proyek dari data mentah sampai evaluasi.",
         kecil="Cara kerja model", suasana="malam")

tab = st.tabs(["1. Konsep dasar", "2. Coba suara pohon", "3. Penyetelan dan penilaian", "4. Alur proyek"])

# ---------- Konsep dasar ----------
with tab[0]:
    st.subheader("Pohon keputusan (decision tree)")
    st.write("Pohon keputusan menebak kelas dengan serangkaian pertanyaan ya/tidak, seperti permainan "
             "tebak-tebakan. Setiap pertanyaan memisahkan data menjadi kelompok yang lebih seragam.")
    ui.html('''<div class="pohon">Apakah O3 &gt; 100 ?
├── ya    →  Buruk
└── tidak →  Apakah PM10 &gt; 50 ?
             ├── ya    →  Sedang
             └── tidak →  Baik</div>''')
    st.caption("Ilustrasi sederhana. Pohon asli di model jauh lebih dalam dan pertanyaannya dipilih otomatis dari data.")
    st.write("Kelemahannya: satu pohon mudah terlalu hafal data latih, sehingga hasilnya kurang stabil pada data baru.")

    st.subheader("Bagging: banyak pohon, data latih berbeda-beda")
    st.write("Random Forest membuat banyak pohon. Setiap pohon dilatih dengan sampel data yang diambil acak "
             "dengan pengembalian (sebagian baris bisa terambil dua kali, sebagian tidak terambil). Di setiap "
             "percabangan, pohon juga hanya boleh memilih dari sebagian fitur secara acak. Akibatnya setiap pohon "
             "sedikit berbeda dan kesalahannya tidak sama.")
    ui.html('''<div class="pohon">Data latih ─┬─ sampel acak 1 → pohon 1 ─┐
            ├─ sampel acak 2 → pohon 2 ─┤
            ├─ sampel acak 3 → pohon 3 ─┼─→ gabungkan suara → kelas akhir
            └─ ... sampai ratusan pohon ┘</div>''')

    st.subheader("Voting: suara terbanyak")
    st.write("Saat menebak, setiap pohon memberi peluang tiap kelas, lalu peluang semua pohon dirata-rata. "
             "Kelas dengan peluang rata-rata tertinggi menjadi jawaban. Peluang inilah yang ditampilkan di "
             "halaman Prediksi.")

    a, b = st.columns(2)
    with a:
        ui.kotak("Bobot kelas", "<p>Kelas Baik hanya sekitar 5% data. Agar model tidak mengabaikannya, "
                 "kesalahan pada kelas kecil diberi bobot lebih besar. Pada data latih A, bobotnya "
                 "Baik 6,178, Sedang 0,577, dan Buruk 0,905 (<code>class_weight='balanced'</code>).</p>")
    with b:
        ui.kotak("Kenapa Random Forest?", "<p>Cocok untuk data tabel, bisa menangkap hubungan yang tidak lurus "
                 "antar polutan, cukup tahan terhadap nilai yang sangat tinggi, tidak perlu penyamaan skala, "
                 "dan bisa menunjukkan tingkat kepentingan fitur.</p>")

# ---------- Demo suara pohon ----------
with tab[1]:
    st.write("Geser nilai polutan, lalu lihat bagaimana **setiap pohon** di model A memberi suaranya. "
             "Model A berisi 500 pohon.")
    hm = muat_model("A")
    if hm.error:
        st.error(hm.error)
    else:
        kol = st.columns(5)
        nilai = {}
        bawaan = {"pm10": 60.0, "so2": 20.0, "co": 18.0, "o3": 95.0, "no2": 12.0}
        for k, f in zip(kol, C.FITUR_A):
            nilai[f] = k.number_input(C.LABEL_POLUTAN[f], 0.0, 500.0, bawaan[f], step=5.0, key=f"demo_{f}")
        X = pd.DataFrame([[nilai[f] for f in C.FITUR_A]], columns=C.FITUR_A)
        model = hm.model
        X_imp = model.named_steps["imputer"].transform(X)
        pohon = model.named_steps["rf"].estimators_
        kelas_model = list(model.classes_)
        proba_tiap = np.array([t.predict_proba(X_imp)[0] for t in pohon])  # urutan kelas = model.classes_
        suara = pd.Series([kelas_model[i] for i in proba_tiap.argmax(axis=1)]).value_counts() \
            .reindex(C.URUTAN, fill_value=0)
        rata = dict(zip(kelas_model, proba_tiap.mean(axis=0)))

        c1, c2 = st.columns(2)
        fig = go.Figure(go.Bar(x=C.URUTAN, y=suara.values, marker_color=[C.WARNA_KELAS[k] for k in C.URUTAN],
                               text=suara.values, textposition="outside", cliponaxis=False))
        fig.update_yaxes(title="Jumlah pohon", range=[0, len(pohon) * 1.15])
        with c1:
            grafik.tampil(grafik.rapikan(fig, 320, f"Suara {len(pohon)} pohon (kelas teratas tiap pohon)"))
        fig = go.Figure(go.Bar(x=C.URUTAN, y=[rata[k] * 100 for k in C.URUTAN],
                               marker_color=[C.WARNA_KELAS[k] for k in C.URUTAN],
                               text=[f"{rata[k] * 100:.1f}%".replace(".", ",") for k in C.URUTAN],
                               textposition="outside", cliponaxis=False))
        fig.update_yaxes(title="Peluang rata-rata (%)", range=[0, 115])
        with c2:
            grafik.tampil(grafik.rapikan(fig, 320, "Rata-rata peluang semua pohon"))
        hasil = max(rata, key=rata.get)
        ui.catatan(f"Hasil akhir model: {ui.kelas(hasil)}. Jumlah suara dan rata-rata peluang biasanya "
                   "sejalan, tetapi model memakai <b>rata-rata peluang</b>.")

        with st.expander("Lihat suara 20 pohon pertama"):
            tabel = pd.DataFrame(proba_tiap[:20], columns=kelas_model)[C.URUTAN].round(2)
            tabel.insert(0, "Pohon ke", range(1, 21))
            tabel["Suara"] = tabel[C.URUTAN].idxmax(axis=1)
            ui.tabel_df(tabel, desimal={k: 2 for k in C.URUTAN}, kolom_kelas=("Suara",), tinggi=None)

# ---------- Penyetelan dan penilaian ----------
with tab[2]:
    a, b = st.columns(2)
    with a:
        ui.kotak("Validasi silang (cross validation)",
                 "<p>Data latih dibagi menjadi 5 bagian. Model dilatih pada 4 bagian dan diuji pada 1 bagian, "
                 "diulang 5 kali bergantian. Nilai rata-ratanya lebih bisa dipercaya daripada satu kali uji.</p>"
                 "<p>Pada skenario A, F1 macro tiap lipatan 0,910 – 0,949 (simpangan baku 0,013), jadi model stabil.</p>")
    with b:
        ui.kotak("Grid search",
                 "<p>Mencoba semua kombinasi pengaturan, lalu memilih yang F1 macro validasi silangnya tertinggi:</p>"
                 "<ul><li>Jumlah pohon: 100, 300, 500</li><li>Kedalaman maksimum: tanpa batas, 10, 20</li>"
                 "<li>Minimum data di daun: 1, 2, 5</li><li>Bobot kelas: tidak ada atau seimbang</li></ul>"
                 "<p>Total 54 kombinasi × 5 lipatan = 270 kali pelatihan (skenario A).</p>")
    st.write("")
    ui.kotak("F1 macro",
             "<p><b>Presisi</b>: dari semua tebakan \"Baik\", berapa yang benar Baik. "
             "<b>Recall</b>: dari semua hari yang benar Baik, berapa yang berhasil ditebak. "
             "<b>F1</b> menggabungkan keduanya. <b>F1 macro</b> adalah rata-rata F1 ketiga kelas dengan bobot sama.</p>"
             "<p>Contoh: menebak selalu \"Sedang\" memberi akurasi 0,578 tetapi F1 macro hanya 0,244, karena kelas "
             "Baik dan Buruk tidak pernah tertebak. Karena itu F1 macro dipakai sebagai metrik utama.</p>")
    st.write("")
    ui.kotak("Mencegah kebocoran data",
             "<p>Kolom <code>max</code> dan <code>critical</code> tidak dipakai sebagai fitur karena langsung "
             "menentukan label. Pengisian nilai kosong (median) dimasukkan ke dalam <b>Pipeline</b>, sehingga "
             "median dihitung ulang hanya dari data latih di setiap lipatan, dan data uji tidak ikut memengaruhi "
             "pelatihan.</p>")

# ---------- Alur proyek ----------
with tab[3]:
    st.write("Alur kerja proyek sesuai tahapan di notebook:")
    ui.langkah([
        ("Pengambilan data", "Unduh <code>ispu_dki_all.csv</code> dari Kaggle (5.538 baris, 11 kolom) dan catat sumbernya."),
        ("Eksplorasi data", "Ringkasan statistik, nilai kosong per tahun, distribusi kelas, sebaran polutan, korelasi, "
                            "polutan dominan, pola stasiun dan bulan, serta kecocokan label dengan kolom max."),
        ("Pembersihan data", "Buang 4 baris Tidak Ada Data, bentuk 3 kelas, hapus 20 baris yang labelnya tidak sesuai "
                             "dengan nilai max. Nilai ekstrem tidak dihapus karena merupakan kejadian polusi nyata. "
                             "Hasil: 5.514 baris."),
        ("Transformasi dan fitur", "Skenario A (5 polutan, 2010 – Feb 2025) dan B (6 polutan, 2021 – Feb 2025). "
                                   "Pembagian bertingkat 80:20 dan pembagian menurut waktu. Isi nilai kosong dengan "
                                   "median data latih, hitung bobot kelas. Tanpa penyamaan skala."),
        ("Pelatihan model", "Pembanding: tebakan kelas terbanyak dan aturan nilai terbesar. Random Forest disetel dengan "
                            "grid search dan validasi silang 5 lipatan (metrik F1 macro)."),
        ("Prediksi data uji", "Semua model menebak data uji yang tidak pernah dipakai saat pelatihan."),
        ("Evaluasi", "Akurasi, presisi, recall, F1 per kelas, F1 macro, dan confusion matrix, lalu disimpan ke "
                     "<code>hasil_evaluasi.csv</code>."),
        ("Analisis hasil", "Kestabilan model, perbandingan dengan pembanding, pengaruh pembagian menurut waktu, "
                           "pengaruh PM2,5, dan tingkat kepentingan fitur. Model disimpan sebagai "
                           "<code>model_A.pkl</code> dan <code>model_B.pkl</code>."),
    ])

ui.footer()
