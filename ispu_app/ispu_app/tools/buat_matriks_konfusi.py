"""
Membuat data/matriks_konfusi.json dari model dan data bersih.

Pembagian data diulang persis seperti notebook (train_test_split, stratify,
random_state=42), lalu hasilnya dicocokkan dengan hasil_evaluasi.csv.
Model "Random Forest - A waktu" tidak disimpan di notebook, sehingga
matriksnya disusun ulang dari classification report di notebook
(recall, presisi, dan jumlah data per kelas) dan dari catatan
"205 hari Buruk tertebak Sedang".

Jalankan dari folder utama aplikasi:  python tools/buat_matriks_konfusi.py
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
URUTAN = ["Baik", "Sedang", "Buruk"]
FITUR_A = ["pm10", "so2", "co", "o3", "no2"]
FITUR_B = ["pm25"] + FITUR_A


def kelas_dari_max(n):
    if pd.isna(n):
        return np.nan
    return "Baik" if n <= 50 else ("Sedang" if n <= 100 else "Buruk")


def aturan_max(X):
    return X.max(axis=1).apply(kelas_dari_max).fillna("Sedang").values


def muat(p):
    m = joblib.load(p)
    imp = m.named_steps["imputer"]
    if not hasattr(imp, "_fill_dtype") and hasattr(imp, "_fit_dtype"):
        imp._fill_dtype = imp._fit_dtype  # hanya untuk scikit-learn yang lebih baru
    m.named_steps["rf"].n_jobs = 1
    return m


df = pd.read_csv(ROOT / "data/ispu_bersih.csv", parse_dates=["tanggal"])
model_A = muat(ROOT / "models/model_A.pkl")
model_B = muat(ROOT / "models/model_B.pkl")

hasil = {}

# Skenario A, bertingkat
XA_tr, XA_te, yA_tr, yA_te = train_test_split(
    df[FITUR_A], df["kelas"], test_size=0.2, stratify=df["kelas"], random_state=42)
hasil["Random Forest - A bertingkat"] = (yA_te, model_A.predict(XA_te))
hasil["Aturan nilai terbesar - A bertingkat"] = (yA_te, aturan_max(XA_te))

# Skenario A, menurut waktu (hanya aturan; model waktu tidak disimpan)
uji_w = df["tanggal"] > "2022-12-31"
hasil["Aturan nilai terbesar - A waktu"] = (df.loc[uji_w, "kelas"], aturan_max(df.loc[uji_w, FITUR_A]))

# Skenario B, bertingkat
dB = df[df["tanggal"] >= "2021-01-01"]
XB_tr, XB_te, yB_tr, yB_te = train_test_split(
    dB[FITUR_B], dB["kelas"], test_size=0.2, stratify=dB["kelas"], random_state=42)
hasil["Random Forest - B bertingkat"] = (yB_te, model_B.predict(XB_te))
hasil["Aturan nilai terbesar - B bertingkat"] = (yB_te, aturan_max(XB_te))

keluaran = {}
for nama, (y, p) in hasil.items():
    cm = confusion_matrix(y, p, labels=URUTAN)
    keluaran[nama] = {"matriks": cm.tolist(), "sumber": "dihitung ulang dari model dan data bersih"}
    print(f"{nama:40s} akurasi={accuracy_score(y, p):.3f} f1={f1_score(y, p, average='macro'):.3f}")

# Disusun ulang dari classification report notebook (Tahap 7.3)
keluaran["Random Forest - A waktu"] = {
    "matriks": [[4, 8, 0], [32, 443, 27], [1, 205, 49]],
    "sumber": "disusun ulang dari classification report di notebook (model waktu tidak disimpan)",
}

(ROOT / "data/matriks_konfusi.json").write_text(json.dumps(keluaran, indent=2, ensure_ascii=False))
print("Tersimpan: data/matriks_konfusi.json")
