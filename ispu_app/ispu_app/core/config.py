"""
Konstanta aplikasi: path relatif, palet warna, fitur model, dan teks tetap.
Profil developer diisi dari app.py (lihat variabel di bagian atas app.py).
"""
from pathlib import Path

# ---------- Path (relatif terhadap folder aplikasi, tanpa path absolut) ----------
ROOT = Path(__file__).resolve().parents[1]
DIR_DATA = ROOT / "data"
DIR_MODEL = ROOT / "models"
DIR_ASSETS = ROOT / "assets"

FILE_DATA_ASLI = DIR_DATA / "ispu_dki_all.csv"
FILE_DATA_BERSIH = DIR_DATA / "ispu_bersih.csv"
FILE_EVALUASI = DIR_DATA / "hasil_evaluasi.csv"
FILE_MATRIKS = DIR_DATA / "matriks_konfusi.json"
FILE_MODEL_A = DIR_MODEL / "model_A.pkl"
FILE_MODEL_B = DIR_MODEL / "model_B.pkl"

# ---------- Tema Siang dan Malam ----------
# Seluruh warna aplikasi (CSS, tabel, grafik) diambil dari sini.
TEMA = {
    "Siang": {
        "utama": "#2457C5",       # biru aksen
        "latar": "#F4F5F7",       # latar halaman
        "latar2": "#ECEEF2",      # latar sekunder (pil, sel tabel)
        "kartu": "#FFFFFF",
        "input": "#FFFFFF",
        "teks": "#111418",
        "redup": "#5E6673",
        "garis": "#E1E4EA",
        "grid": "#E9ECF1",
        "tombol": "#111418",      # tombol utama: pil hitam
        "tombol_teks": "#FFFFFF",
        "bayang": "0 1px 2px rgba(16,24,40,.04), 0 8px 24px rgba(16,24,40,.06)",
        "peta": "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
        "kaki": "#0F1216",
    },
    "Malam": {
        "utama": "#7FA7FF",
        "latar": "#0D1014",
        "latar2": "#1A1F27",
        "kartu": "#151A21",
        "input": "#1C222B",
        "teks": "#ECEFF3",
        "redup": "#9AA3B2",
        "garis": "#262D38",
        "grid": "#222934",
        "tombol": "#ECEFF3",
        "tombol_teks": "#0D1014",
        "bayang": "0 1px 2px rgba(0,0,0,.3), 0 10px 30px rgba(0,0,0,.35)",
        "peta": "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
        "kaki": "#1A2029",
    },
}
TEMA_AWAL = "Siang"

# Warna kelas ala skala AQI: latar pastel + teks gelap senada
WARNA_KELAS = {"Baik": "#A8E05F", "Sedang": "#FDD64B", "Buruk": "#FE6A69"}
TEKS_KELAS = {"Baik": "#3F5A12", "Sedang": "#6B4F07", "Buruk": "#7A1620"}
URUTAN = ["Baik", "Sedang", "Buruk"]

# Warna untuk banyak seri (polutan, stasiun)
PALET_SERI = ["#2457C5", "#5B8DEF", "#9DBAF5", "#3B4252", "#7B8494", "#B7BDC8"]
ABU = "#8A93A3"

# Perkiraan lokasi stasiun pemantau (untuk peta di Beranda)
LOKASI_STASIUN = {
    "DKI1 (Bunderan HI)": (-6.1950, 106.8230),
    "DKI2 (Kelapa Gading)": (-6.1530, 106.9090),
    "DKI3 (Jagakarsa)": (-6.3370, 106.8230),
    "DKI4 (Lubang Buaya)": (-6.2890, 106.9090),
    "DKI5 (Kebon Jeruk)": (-6.1930, 106.7690),
}

# ---------- Fitur (urutan HARUS sama dengan saat training, lihat notebook) ----------
FITUR_A = ["pm10", "so2", "co", "o3", "no2"]
FITUR_B = ["pm25", "pm10", "so2", "co", "o3", "no2"]
KOLOM_POLUTAN = ["pm25", "pm10", "so2", "co", "o3", "no2"]

LABEL_POLUTAN = {
    "pm25": "PM2,5", "pm10": "PM10", "so2": "SO₂",
    "co": "CO", "o3": "O₃", "no2": "NO₂",
}
NAMA_POLUTAN = {
    "pm25": "Partikel halus (≤ 2,5 mikrometer)",
    "pm10": "Partikel (≤ 10 mikrometer)",
    "so2": "Sulfur dioksida",
    "co": "Karbon monoksida",
    "o3": "Ozon",
    "no2": "Nitrogen dioksida",
}
# Rentang nilai pada data latih (dari ringkasan statistik di notebook)
RENTANG_DATA = {
    "pm25": (10, 287), "pm10": (2, 187), "so2": (0, 112),
    "co": (0, 119), "o3": (4, 314), "no2": (1, 202),
}
# Median data latih skenario A (dipakai sebagai nilai awal form)
NILAI_AWAL = {"pm25": 90.0, "pm10": 57.0, "so2": 18.0, "co": 18.0, "o3": 70.0, "no2": 12.0}
BATAS_INPUT = (0.0, 500.0)

# ---------- Sumber data ----------
URL_KAGGLE = "https://www.kaggle.com/datasets/senadu34/air-quality-index-in-jakarta-2010-2021"
URL_SATU_DATA = "https://data.jakarta.go.id"

# ---------- Profil (diisi ulang oleh app.py) ----------
PROFIL: dict = {}
