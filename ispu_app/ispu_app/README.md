# Klasifikasi Kualitas Udara (ISPU) DKI Jakarta Menggunakan Random Forest

Aplikasi web Streamlit untuk proyek Machine Learning: menebak kelas kualitas udara harian DKI Jakarta
(**Baik**, **Sedang**, **Buruk**) dari nilai enam polutan, lengkap dengan eksplorasi data, evaluasi model,
penjelasan algoritma, dan panduan ISPU.

## Struktur folder

```
ispu_app/
├── app.py                      # titik masuk + KONFIGURASI PROFIL (NAMA, NIM, FOTO) + navigasi
├── pages/
│   ├── 01_beranda.py           # ringkasan, kartu metrik, pintasan
│   ├── 02_prediksi.py          # form input, model A/B otomatis, peluang, contoh data
│   ├── 03_prediksi_massal.py   # (tambahan) prediksi banyak baris dari file CSV
│   ├── 04_eksplorasi.py        # grafik Plotly + filter tahun, stasiun, kelas
│   ├── 05_evaluasi.py          # tabel metrik, grafik F1, confusion matrix, kepentingan fitur
│   ├── 06_algoritma.py         # Random Forest sederhana + demo suara pohon + alur Tahap 1–8
│   ├── 07_data_sumber.py       # pratinjau, cari, filter, unduh CSV, penjelasan kolom, sumber
│   ├── 08_tentang.py           # latar belakang, rumusan masalah, tujuan, batasan, risiko
│   ├── 09_panduan_ispu.py      # tabel kategori ISPU dan artinya
│   ├── 10_faq.py               # tanya jawab
│   └── 11_profil.py            # profil developer (foto bulat)
├── core/
│   ├── config.py               # path relatif, palet warna, urutan fitur, konstanta
│   ├── data.py                 # pemuatan data (st.cache_data), format angka
│   ├── model.py                # pemuatan model (st.cache_resource), fungsi prediksi
│   ├── ui.py                   # tema Siang/Malam, CSS, menu atas, banner, kartu, tabel
│   ├── latar.py                # ilustrasi siluet kota Jakarta untuk banner (SVG dari kode)
│   └── grafik.py               # gaya grafik Plotly
├── models/
│   ├── model_A.pkl             # PM10, SO2, CO, O3, NO2
│   └── model_B.pkl             # PM2,5, PM10, SO2, CO, O3, NO2
├── data/
│   ├── ispu_dki_all.csv        # data asli
│   ├── ispu_bersih.csv         # data bersih (5.514 baris)
│   ├── hasil_evaluasi.csv      # hasil evaluasi semua model
│   └── matriks_konfusi.json    # confusion matrix (dibuat oleh tools/buat_matriks_konfusi.py)
├── assets/
│   └── foto.jpg                # foto profil (bisa diganti)
├── tools/
│   └── buat_matriks_konfusi.py # membuat ulang matriks_konfusi.json
├── .streamlit/config.toml      # tema
├── requirements.txt
└── README.md
```

## Menjalankan di komputer sendiri

Butuh Python 3.10 – 3.12 (disarankan 3.12).

```bash
cd ispu_app
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Aplikasi terbuka di `http://localhost:8501`.

> **Penting:** model disimpan dengan **scikit-learn 1.6.1** dan NumPy 2.x, jadi versi di `requirements.txt`
> sengaja dikunci. Bila model gagal dimuat, aplikasi menampilkan pesan error, bukan crash.

## Mengisi profil dan mengganti foto

1. Buka `app.py`. Di bagian paling atas ada blok konfigurasi:

   ```python
   NAMA = "Syauqi Rahman El Khair"
   NIM = "2455301185"
   FOTO = "assets/foto.jpg"
   KAMPUS = "Politeknik Caltex Riau"
   PRODI = "Teknik Informatika"
   KELAS = "3TIE"
   DOSEN = "Assad Hidayat S.Kom., M.Kom."
   AIL_PLP = "Rezky Kurniawan S.Tr.Kom."
   EMAIL = ""      # opsional
   GITHUB = ""     # opsional
   ```

   Ubah nilainya sesuai kebutuhan.
2. Taruh foto di `assets/foto.jpg` (boleh `.png` atau `.webp`, asal `FOTO` disesuaikan).
   Foto otomatis dipotong menjadi lingkaran. Agar rapi, pakai foto persegi (rasio 1:1), wajah di tengah.
3. Bila file foto belum ada, aplikasi menampilkan lingkaran berisi inisial nama, tidak error.

## Deploy ke Streamlit Community Cloud lewat GitHub

1. Buat repository baru di GitHub (misalnya `klasifikasi-ispu-jakarta`).
2. Unggah **seluruh isi** folder `ispu_app/` ke root repository, termasuk folder `models/`, `data/`,
   `.streamlit/`, dan `requirements.txt`. Ukuran `model_A.pkl` sekitar 21 MB, masih di bawah batas 100 MB GitHub.

   ```bash
   cd ispu_app
   git init
   git add .
   git commit -m "Aplikasi klasifikasi ISPU"
   git branch -M main
   git remote add origin https://github.com/USERNAME/klasifikasi-ispu-jakarta.git
   git push -u origin main
   ```

   Bila mengunggah lewat situs GitHub (drag and drop), pastikan folder `.streamlit` ikut terunggah.
3. Buka [share.streamlit.io](https://share.streamlit.io), masuk dengan akun GitHub, lalu pilih **Create app**.
4. Pilih repository dan branch `main`, isi **Main file path** dengan `app.py`.
5. Buka **Advanced settings**, pilih **Python 3.12**, lalu klik **Deploy**.
6. Tunggu proses pemasangan library (beberapa menit). Setelah selesai, aplikasi mendapat alamat
   `https://NAMA-APP.streamlit.app`.

Setiap kali ada `git push` baru, aplikasi diperbarui otomatis.

## Catatan

- Nilai polutan kemungkinan adalah **nilai indeks ISPU**, bukan kadar dalam µg/m³.
- PM2,5 diisi → **model B**; PM2,5 kosong → **model A**. Model A kurang andal untuk data periode terbaru
  (F1 macro 0,408 pada pembagian menurut waktu).
- Semua angka evaluasi berasal dari `hasil_evaluasi.csv` dan notebook. Confusion matrix model A, B, dan aturan
  dihitung ulang dari model dan data bersih (hasilnya sama persis dengan `hasil_evaluasi.csv`). Model
  "Random Forest - A waktu" tidak disimpan di notebook, jadi matriksnya disusun ulang dari classification report.
- Aturan nilai terbesar menyamai atau mengalahkan model B karena label ISPU ditentukan dari nilai terbesar.
  Aplikasi ini lebih berfungsi sebagai demonstrasi alur machine learning.
- Tema **Siang** dan **Malam** diganti lewat tombol *Mode Malam / Mode Siang* di menu atas. Warnanya diatur di `core/config.py` (variabel `TEMA`).
- Peta stasiun di Beranda memakai perkiraan lokasi stasiun (`LOKASI_STASIUN` di `core/config.py`) dan butuh koneksi internet untuk memuat peta dasar.

## Sumber data

"Air Quality Index in Jakarta" oleh **senadu34** di Kaggle
(<https://www.kaggle.com/datasets/senadu34/air-quality-index-in-jakarta-2010-2021>), dengan penyedia asli
Pemerintah Provinsi DKI Jakarta melalui Satu Data Jakarta (<https://data.jakarta.go.id>).
