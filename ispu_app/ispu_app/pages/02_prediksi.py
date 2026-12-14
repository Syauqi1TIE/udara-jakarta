"""Prediksi: isi nilai polutan, lalu lihat kelas, peluang, dan perbandingan dengan aturan ISPU."""
import streamlit as st

from core import config as C
from core import grafik, ui
from core.data import angka
from core.model import muat_model, prediksi

ui.judul("Prediksi Kualitas Udara",
         "Isi nilai polutan lalu tekan Prediksi. Bila PM2,5 diisi, aplikasi memakai model B; "
         "bila tidak, memakai model A.", kecil="Prediksi satu data", suasana="pagi")

# ---------- Contoh data (baris asli dari data uji, ditebak benar oleh kedua model) ----------
CONTOH = {
    "Baik": dict(pm25=50, pm10=29, so2=34, co=12, o3=10, no2=20, ket="19 Januari 2025, DKI1 Bunderan HI"),
    "Sedang": dict(pm25=62, pm10=40, so2=51, co=11, o3=29, no2=19, ket="21 November 2022, DKI3 Jagakarsa"),
    "Buruk": dict(pm25=123, pm10=71, so2=47, co=17, o3=72, no2=27, ket="22 Juni 2022, DKI4 Lubang Buaya"),
}

# ---------- State awal ----------
# "nilai_*" menyimpan angka; "in_*" adalah kunci kotak isian (bisa terhapus saat pindah halaman)
for f in C.KOLOM_POLUTAN:
    st.session_state.setdefault(f"nilai_{f}", float(C.NILAI_AWAL[f]))
    st.session_state.setdefault(f"in_{f}", st.session_state[f"nilai_{f}"])
st.session_state.setdefault("pakai_pm25", False)
st.session_state.setdefault("hasil_prediksi", None)
st.session_state.setdefault("contoh_aktif", None)


def _set(f, v):
    v = float(min(max(v, C.BATAS_INPUT[0]), C.BATAS_INPUT[1]))
    st.session_state[f"nilai_{f}"] = v
    st.session_state[f"in_{f}"] = v


def _ubah(f):
    v = st.session_state[f"in_{f}"]
    _set(f, 0.0 if v is None else v)
    st.session_state["hasil_prediksi"] = None
    st.session_state["contoh_aktif"] = None


def _isi_contoh(k):
    for f in C.KOLOM_POLUTAN:
        _set(f, CONTOH[k][f])
    st.session_state["pakai_pm25"] = True
    st.session_state["contoh_aktif"] = k
    st.session_state["hasil_prediksi"] = None


def _reset():
    for f in C.KOLOM_POLUTAN:
        _set(f, C.NILAI_AWAL[f])
    st.session_state["pakai_pm25"] = False
    st.session_state["contoh_aktif"] = None
    st.session_state["hasil_prediksi"] = None


# ---------- Cek model ----------
status_A, status_B = muat_model("A"), muat_model("B")
if status_A.error and status_B.error:
    st.error(f"Model belum bisa dipakai.\n\n- Model A: {status_A.error}\n- Model B: {status_B.error}")
    st.stop()

kiri, kanan = st.columns([1.05, 1], gap="large")

with kiri:
    with st.container(border=True):
        st.subheader("1. Isi cepat dengan contoh")
        b1, b2, b3, b4 = st.columns(4)
        b1.button("Baik", on_click=_isi_contoh, args=("Baik",), use_container_width=True)
        b2.button("Sedang", on_click=_isi_contoh, args=("Sedang",), use_container_width=True)
        b3.button("Buruk", on_click=_isi_contoh, args=("Buruk",), use_container_width=True)
        b4.button("Atur ulang", on_click=_reset, use_container_width=True)
        aktif = st.session_state["contoh_aktif"]
        st.caption(f"Contoh {aktif}: data asli {CONTOH[aktif]['ket']} (bagian dari data uji). Matikan PM2,5 "
                   "untuk mencoba model A pada data yang sama." if aktif else
                   "Setiap contoh adalah baris asli dari data uji yang ditebak benar oleh kedua model.")

        st.subheader("2. Isi nilai polutan")
        pakai_pm25 = st.toggle("Saya punya nilai PM2,5 (pakai model B)", key="pakai_pm25",
                               on_change=lambda: st.session_state.update(hasil_prediksi=None))
        daftar = C.FITUR_B if pakai_pm25 else C.FITUR_A
        kolom = st.columns(3)
        for i, f in enumerate(daftar):
            lo, hi = C.RENTANG_DATA[f]
            kolom[i % 3].number_input(
                C.LABEL_POLUTAN[f], min_value=0.0, max_value=C.BATAS_INPUT[1], step=1.0, format="%.0f",
                key=f"in_{f}", on_change=_ubah, args=(f,),
                help=f"{C.NAMA_POLUTAN[f]}. Rentang pada data latih: {lo} – {hi}.")
        st.caption("Yang diisi adalah nilai indeks ISPU tiap polutan, bukan kadar dalam µg/m³. Rentang 0 sampai 500."
                   + ("" if pakai_pm25 else " PM2,5 tidak diisi, jadi model A (tanpa PM2,5) yang dipakai."))

        tekan = st.button("Prediksi sekarang", type="primary", use_container_width=True)

# ---------- Validasi ----------
nilai = {f: st.session_state[f"nilai_{f}"] for f in C.KOLOM_POLUTAN}
masalah, terlalu_tinggi = [], []
for f in daftar:
    v = nilai[f]
    if v is None or v < 0 or v > C.BATAS_INPUT[1]:
        masalah.append(f"{C.LABEL_POLUTAN[f]} harus di antara 0 dan 500.")
    elif v > C.RENTANG_DATA[f][1]:
        terlalu_tinggi.append(f"{C.LABEL_POLUTAN[f]} = {v:.0f} (tertinggi di data latih: {C.RENTANG_DATA[f][1]})")
if all((nilai[f] or 0) == 0 for f in daftar):
    masalah.append("Semua nilai masih 0. Isi minimal satu polutan.")

model_dipilih = "B" if pakai_pm25 else "A"
status = status_B if pakai_pm25 else status_A

if tekan:
    if masalah:
        st.session_state["hasil_prediksi"] = {"error_validasi": masalah}
    elif status.error:
        st.session_state["hasil_prediksi"] = {"error": status.error}
    else:
        try:
            st.session_state["hasil_prediksi"] = prediksi(nilai, pakai_pm25)
        except Exception as e:
            st.session_state["hasil_prediksi"] = {"error": f"Prediksi gagal: {e}"}

hasil = st.session_state["hasil_prediksi"]

# ---------- Hasil ----------
with kanan:
    st.subheader("3. Hasil")
    if model_dipilih == "A":
        ui.html("<p><span class='chip'>Model A</span>&nbsp; PM10, SO₂, CO, O₃, NO₂ · data 2010 – Feb 2025</p>")
    else:
        ui.html("<p><span class='chip'>Model B</span>&nbsp; PM2,5, PM10, SO₂, CO, O₃, NO₂ · data 2021 – Feb 2025</p>")
    if status.error:
        st.error(status.error)
    if terlalu_tinggi:
        st.warning("Ada nilai yang lebih tinggi dari data latih, hasil bisa kurang tepat:\n\n- "
                   + "\n- ".join(terlalu_tinggi))

    if not hasil:
        ui.kotak("Hasil belum ada", "<p>Isi nilai polutan atau pilih contoh, lalu tekan <b>Prediksi sekarang</b>. "
                 "Hasilnya akan tampil di sini sebagai kartu berwarna sesuai kelas.</p>")
    elif hasil.get("error_validasi"):
        st.error("Input belum valid:\n\n- " + "\n- ".join(hasil["error_validasi"]))
    elif hasil.get("error"):
        st.error(hasil["error"])
    else:
        k = hasil["kelas"]
        sub = {"Baik": "Udara sangat baik", "Sedang": "Masih dapat diterima",
               "Buruk": "Tidak sehat sampai berbahaya"}[k]
        ui.kartu_aqi(
            k, f"{hasil['nilai_max']:.0f}", "INDEKS MAKS", sub,
            f"Polutan tertinggi: <b>{C.LABEL_POLUTAN[hasil['polutan_max']]}</b>",
            f"Model {hasil['model']}",
            [("Keyakinan", f"{angka(hasil['peluang'][k] * 100, 1)}%"),
             ("Aturan ISPU", hasil["aturan"]),
             ("Fitur", str(len(hasil["fitur"])))],
        )
        st.write("")
        ui.ubin_polutan(nilai, hasil["fitur"], hasil["polutan_max"])
        st.write("")
        with st.container(border=True):
            grafik.tampil(grafik.rapikan(grafik.batang_peluang(hasil["peluang"]), 250, "Peluang tiap kelas"))

        cocok = hasil["aturan"] == k
        if cocok:
            ket = "Hasil model <b>sama</b> dengan aturan."
        elif hasil["model"] == "B":
            ket = ("Hasil model <b>berbeda</b> dengan aturan. Karena keenam polutan tersedia, aturan ini "
                   "sebenarnya lebih tepat, sebab label ISPU memang ditentukan dari nilai terbesar.")
        else:
            ket = ("Hasil model <b>berbeda</b> dengan aturan. Tanpa PM2,5, aturan ini hanya melihat lima polutan "
                   "sehingga bisa meleset bila PM2,5 sebenarnya tinggi; model A menebak dari pola kelima polutan itu.")
        ui.catatan(f"<b>Pembanding, aturan nilai terbesar.</b> Nilai terbesar adalah "
                   f"{C.LABEL_POLUTAN[hasil['polutan_max']]} = {hasil['nilai_max']:.0f}. Menurut batas ISPU "
                   f"(≤50 Baik, 51–100 Sedang, >100 Buruk), kelasnya {ui.kelas(hasil['aturan'])}. {ket}",
                   "" if cocok else "peringatan")

        arti = {
            "Baik": "Kualitas udara sangat baik dan tidak berdampak buruk bagi kesehatan.",
            "Sedang": "Kualitas udara masih dapat diterima. Orang yang sangat sensitif sebaiknya "
                      "membatasi kegiatan berat di luar ruangan.",
            "Buruk": "Gabungan kategori Tidak Sehat, Sangat Tidak Sehat, dan Berbahaya. Kurangi kegiatan di luar "
                     "ruangan dan pakai masker, terutama anak, lansia, dan penderita penyakit pernapasan.",
        }
        ui.kotak(f"Arti kelas {k}", f"<p>{arti[k]}</p>")

    st.write("")
    if model_dipilih == "A":
        ui.catatan("<b>Model A kurang andal untuk data periode terbaru.</b> Saat diuji pada 2023 – Feb 2025, "
                   "F1 macro-nya hanya <b>0,408</b>, karena sejak 2021 kualitas udara lebih banyak ditentukan "
                   "PM2,5 yang tidak dipakai model A. Bila punya nilai PM2,5, nyalakan pilihan PM2,5.", "peringatan")
    else:
        ui.catatan("Kelas Baik pada data model B hanya 18 baris, jadi peluang kelas Baik perlu dibaca hati-hati.")

ui.footer()
