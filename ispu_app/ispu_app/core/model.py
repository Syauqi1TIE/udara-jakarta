"""Pemuatan model (st.cache_resource) dan fungsi prediksi."""
from dataclasses import dataclass

import numpy as np
import pandas as pd
import streamlit as st

from core import config as C
from core.data import kelas_dari_max


@dataclass
class HasilMuat:
    model: object | None
    error: str | None


def _rapikan(model):
    """Penyesuaian kecil agar model stabil di server."""
    try:
        imp = model.named_steps["imputer"]
        # Jaga-jaga bila dimuat di scikit-learn yang lebih baru dari 1.6.1
        if not hasattr(imp, "_fill_dtype") and hasattr(imp, "_fit_dtype"):
            imp._fill_dtype = imp._fit_dtype
        model.named_steps["rf"].n_jobs = 1  # hemat memori di Streamlit Cloud
    except Exception:
        pass
    return model


@st.cache_resource(show_spinner="Memuat model...")
def muat_model(nama: str) -> HasilMuat:
    """nama: 'A' atau 'B'. Tidak pernah melempar error, hasilnya dicek pemanggil."""
    path = C.FILE_MODEL_A if nama == "A" else C.FILE_MODEL_B
    if not path.exists():
        return HasilMuat(None, f"File `models/{path.name}` tidak ditemukan. "
                               f"Taruh file model hasil notebook di folder `models/`.")
    try:
        import joblib
        model = joblib.load(path)
    except ModuleNotFoundError as e:
        return HasilMuat(None, f"Library yang dibutuhkan model belum terpasang ({e.name}). "
                               "Jalankan `pip install -r requirements.txt`.")
    except Exception as e:
        return HasilMuat(None, f"Model `{path.name}` gagal dimuat: {type(e).__name__}: {e}. "
                               "Pastikan versi scikit-learn adalah 1.6.1 (lihat requirements.txt).")
    fitur = C.FITUR_A if nama == "A" else C.FITUR_B
    terbaca = list(getattr(model, "feature_names_in_", fitur))
    if terbaca != fitur:
        return HasilMuat(None, f"Urutan fitur model `{path.name}` ({terbaca}) "
                               f"tidak sama dengan yang diharapkan ({fitur}).")
    return HasilMuat(_rapikan(model), None)


def prediksi(nilai: dict, pakai_pm25: bool) -> dict:
    """
    nilai: dict polutan -> angka. Bila pakai_pm25 True, model B dipakai,
    bila False, model A. Mengembalikan dict berisi kelas, peluang, dan info model.
    """
    kode = "B" if pakai_pm25 else "A"
    fitur = C.FITUR_B if pakai_pm25 else C.FITUR_A
    hasil_muat = muat_model(kode)
    if hasil_muat.error:
        return {"error": hasil_muat.error, "model": kode}

    X = pd.DataFrame([[float(nilai[f]) for f in fitur]], columns=fitur)
    model = hasil_muat.model
    peluang = model.predict_proba(X)[0]
    peta = dict(zip(model.classes_, peluang))
    peluang_urut = {k: float(peta.get(k, 0.0)) for k in C.URUTAN}
    kelas = max(peluang_urut, key=peluang_urut.get)

    nilai_max = max(float(nilai[f]) for f in fitur)
    return {
        "error": None,
        "model": kode,
        "fitur": fitur,
        "kelas": kelas,
        "peluang": peluang_urut,
        "aturan": kelas_dari_max(nilai_max),
        "nilai_max": nilai_max,
        "polutan_max": max(fitur, key=lambda f: float(nilai[f])),
    }


def prediksi_tabel(df: pd.DataFrame) -> pd.DataFrame:
    """Prediksi banyak baris sekaligus. PM2,5 terisi -> model B, kosong -> model A."""
    hasil = df.copy()
    hasil["model_dipakai"] = np.where(df.get("pm25", pd.Series(np.nan, index=df.index)).notna(), "B", "A")
    hasil["prediksi"] = None
    for k in C.URUTAN:
        hasil[f"peluang_{k.lower()}"] = np.nan

    for kode, fitur in (("A", C.FITUR_A), ("B", C.FITUR_B)):
        idx = hasil.index[hasil["model_dipakai"] == kode]
        if len(idx) == 0:
            continue
        hm = muat_model(kode)
        if hm.error:
            raise RuntimeError(hm.error)
        X = hasil.loc[idx, fitur].astype(float)
        p = hm.model.predict_proba(X)
        kolom = list(hm.model.classes_)
        for k in C.URUTAN:
            hasil.loc[idx, f"peluang_{k.lower()}"] = p[:, kolom.index(k)].round(3)
        hasil.loc[idx, "prediksi"] = np.array(kolom)[p.argmax(axis=1)]
    return hasil
