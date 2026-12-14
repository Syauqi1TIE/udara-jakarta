"""Pemuatan data (st.cache_data) dan fungsi bantu angka."""
import json

import numpy as np
import pandas as pd
import streamlit as st

from core import config as C


class DataTidakAda(Exception):
    """Dilempar bila file data tidak ditemukan atau gagal dibaca."""


def _baca_csv(path, **kw):
    if not path.exists():
        raise DataTidakAda(f"File `{path.relative_to(C.ROOT)}` tidak ditemukan.")
    try:
        return pd.read_csv(path, **kw)
    except Exception as e:  # file rusak, format salah, dll.
        raise DataTidakAda(f"File `{path.name}` gagal dibaca: {e}") from e


@st.cache_data(show_spinner="Memuat data bersih...")
def data_bersih() -> pd.DataFrame:
    df = _baca_csv(C.FILE_DATA_BERSIH, parse_dates=["tanggal"])
    df["tahun"] = df["tanggal"].dt.year
    df["bulan"] = df["tanggal"].dt.month
    df["stasiun"] = df["stasiun"].fillna("Tidak tercatat")
    return df


@st.cache_data(show_spinner="Memuat data asli...")
def data_asli() -> pd.DataFrame:
    return _baca_csv(C.FILE_DATA_ASLI, parse_dates=["tanggal"])


@st.cache_data
def hasil_evaluasi() -> pd.DataFrame:
    df = _baca_csv(C.FILE_EVALUASI)
    # "Random Forest - A bertingkat" -> Metode + Skenario
    bagian = df["Model"].str.rsplit(" - ", n=1, expand=True)
    df["Metode"] = bagian[0]
    df["Skenario"] = bagian[1].map({
        "A bertingkat": "A, pembagian bertingkat",
        "A waktu": "A, pembagian menurut waktu",
        "B bertingkat": "B, pembagian bertingkat",
    }).fillna(bagian[1])
    return df


@st.cache_data
def matriks_konfusi() -> dict:
    if not C.FILE_MATRIKS.exists():
        raise DataTidakAda("File `data/matriks_konfusi.json` tidak ditemukan.")
    return json.loads(C.FILE_MATRIKS.read_text(encoding="utf-8"))


@st.cache_data
def baca_bytes(path_str: str) -> bytes | None:
    from pathlib import Path
    p = Path(path_str)
    return p.read_bytes() if p.exists() else None


def kelas_dari_max(nilai):
    """Aturan nilai terbesar: batas ISPU 50 dan 100."""
    if nilai is None or pd.isna(nilai):
        return None
    if nilai <= 50:
        return "Baik"
    if nilai <= 100:
        return "Sedang"
    return "Buruk"


def angka(x, desimal: int = 3) -> str:
    """Format angka gaya Indonesia: 5.514 dan 0,925."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "-"
    teks = f"{x:,.{desimal}f}"
    return teks.replace(",", "_").replace(".", ",").replace("_", ".")
