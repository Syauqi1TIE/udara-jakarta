"""
Tampilan aplikasi: tema Siang/Malam (sepenuhnya lewat CSS), menu atas, banner bergambar,
kartu, tabel HTML, dan kartu hasil bergaya indeks kualitas udara.
"""
import base64
from html import escape

import numpy as np
import pandas as pd
import streamlit as st

from core import config as C
from core import latar


# =====================================================================
# Tema
# =====================================================================
def tema_aktif() -> str:
    t = st.session_state.get("pilih_tema", C.TEMA_AWAL)
    return t if t in C.TEMA else C.TEMA_AWAL


def warna() -> dict:
    return C.TEMA[tema_aktif()]


def ganti_tema():
    st.session_state["pilih_tema"] = "Malam" if tema_aktif() == "Siang" else "Siang"


# =====================================================================
# CSS
# =====================================================================
FONT = ("'Plus Jakarta Sans', 'Inter', 'Segoe UI', system-ui, -apple-system, Roboto, Arial, sans-serif")


def _css(w: dict) -> str:
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {{
  --utama:{w['utama']}; --latar:{w['latar']}; --latar2:{w['latar2']}; --kartu:{w['kartu']};
  --input:{w['input']}; --teks:{w['teks']}; --redup:{w['redup']}; --garis:{w['garis']};
  --tombol:{w['tombol']}; --tombol-teks:{w['tombol_teks']}; --bayang:{w['bayang']};
}}

/* ---------- Dasar ---------- */
html, body, .stApp, button, input, textarea, select {{ font-family: {FONT} !important; }}
.stApp {{ background: var(--latar) !important; color: var(--teks); }}
.stApp p, .stApp li, .stApp label, .stApp td, .stApp th, .stApp span, .stApp div {{ color: inherit; }}
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stWidgetLabel"] p, [data-testid="stText"] {{ color: var(--teks); font-weight: 500; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{ color: var(--redup) !important; }}
h1, h2, h3, h4, h5 {{ color: var(--teks) !important; font-weight: 800 !important; letter-spacing: -.02em; }}
h2 {{ font-size: clamp(1.5rem, 2.6vw, 2rem) !important; margin-top: 1.6rem !important; }}
h3 {{ font-size: 1.3rem !important; margin-top: .8rem !important; }}
h4 {{ font-size: 1.05rem !important; }}
[data-testid="stHeaderActionElements"], .stMarkdown a.anchor-link {{ display: none !important; }}
a {{ color: var(--utama); }}
code {{ background: var(--latar2) !important; color: var(--teks) !important; border-radius: 6px; padding: .1rem .35rem; }}
hr {{ border-color: var(--garis) !important; }}

/* Sembunyikan bagian bawaan Streamlit yang tidak dipakai */
[data-testid="stHeader"], [data-testid="stDecoration"], [data-testid="stToolbar"],
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], #MainMenu, footer {{ display: none !important; }}
/* Isi halaman selebar layar, hanya menyisakan jarak tipis di tepi */
.block-container {{ padding: 1rem 2.2rem 0 2.2rem !important; max-width: 100% !important; }}

/* ---------- Menu atas ---------- */
/* Bilah menu = satu baris kolom Streamlit yang ditandai #penanda-menu.
   Lebar kolom dibiarkan diatur Streamlit (tidak dipaksa turun baris), jadi tidak ada yang menumpuk. */
div[data-testid="stHorizontalBlock"]:has(#penanda-menu) {{
  background: var(--kartu); border: 1px solid var(--garis); border-radius: 999px; box-shadow: var(--bayang);
  padding: .45rem .6rem .45rem 1.1rem; margin-bottom: 1.1rem; align-items: center; }}
[data-testid="stElementContainer"]:has(#penanda-menu), [data-testid="element-container"]:has(#penanda-menu),
[data-testid="stElementContainer"]:has(.menu-aktif), [data-testid="element-container"]:has(.menu-aktif) {{ display: none !important; }}
.menu-aktif {{ display: none; }}
.logo {{ display: flex; align-items: center; gap: .55rem; white-space: nowrap; overflow: hidden; }}
.logo .tanda-logo {{ width: 30px; height: 30px; border-radius: 8px; background: var(--teks); position: relative; flex: none; }}
.logo .tanda-logo::before {{ content: ""; position: absolute; left: 7px; right: 7px; bottom: 8px; height: 3px;
  background: var(--kartu); border-radius: 2px; box-shadow: 0 -6px 0 var(--kartu), 0 -12px 0 var(--kartu); }}
.logo .tanda-logo::after {{ content: ""; position: absolute; right: 5px; top: 5px; width: 7px; height: 7px;
  border-radius: 50%; background: #FDD64B; }}
.logo b {{ font-size: 1.05rem; font-weight: 800; letter-spacing: -.02em; color: var(--teks); display: block; }}
.logo small {{ font-size: .78rem; color: var(--redup); font-weight: 600; display: block; margin-top: -2px; }}

/* Item menu: pil polos, rata tengah, selebar kolomnya */
div[data-testid="stHorizontalBlock"]:has(#penanda-menu) [data-testid="stPageLink"] a,
div[data-testid="stHorizontalBlock"]:has(#penanda-menu) [data-testid="stPopover"] button {{
  width: 100%; justify-content: center; border-radius: 999px !important; padding: .45rem .7rem !important;
  background: transparent !important; border: none !important; box-shadow: none !important; min-height: 0 !important; }}
div[data-testid="stHorizontalBlock"]:has(#penanda-menu) [data-testid="stPageLink"] a p,
div[data-testid="stHorizontalBlock"]:has(#penanda-menu) [data-testid="stPopover"] button p {{
  color: var(--teks) !important; font-weight: 600 !important; font-size: .95rem !important; white-space: nowrap; }}
div[data-testid="stHorizontalBlock"]:has(#penanda-menu) [data-testid="stPopover"] button svg {{ fill: var(--teks) !important; }}
div[data-testid="stHorizontalBlock"]:has(#penanda-menu) [data-testid="stPageLink"] a:hover,
div[data-testid="stHorizontalBlock"]:has(#penanda-menu) [data-testid="stPopover"] button:hover {{ background: var(--latar2) !important; }}
/* Menu yang sedang dibuka: pil gelap */
div[data-testid="stColumn"]:has(.menu-aktif) [data-testid="stPageLink"] a,
div[data-testid="stColumn"]:has(.menu-aktif) [data-testid="stPopover"] > div > button,
div[data-testid="column"]:has(.menu-aktif) [data-testid="stPageLink"] a,
div[data-testid="column"]:has(.menu-aktif) [data-testid="stPopover"] > div > button,
div[data-testid="stColumn"]:has(.menu-aktif) [data-testid="stPopover"] button {{ background: var(--tombol) !important; }}
div[data-testid="stColumn"]:has(.menu-aktif) [data-testid="stPageLink"] p,
div[data-testid="stColumn"]:has(.menu-aktif) [data-testid="stPopover"] button p,
div[data-testid="column"]:has(.menu-aktif) [data-testid="stPageLink"] p,
div[data-testid="column"]:has(.menu-aktif) [data-testid="stPopover"] button p {{ color: var(--tombol-teks) !important; }}
div[data-testid="stColumn"]:has(.menu-aktif) [data-testid="stPopover"] button svg {{ fill: var(--tombol-teks) !important; }}

/* Kotak submenu (dropdown): latar dan teks mengikuti tema */
[data-baseweb="popover"] > div, [data-testid="stPopoverBody"], [data-testid="stPopoverBody"] div {{
  background: var(--kartu) !important; }}
[data-testid="stPopoverBody"] {{ border: 1px solid var(--garis) !important; border-radius: 18px !important;
  box-shadow: var(--bayang) !important; padding: .4rem !important; min-width: 240px; }}
[data-baseweb="popover"] > div {{ border-radius: 18px !important; }}
[data-testid="stPopoverBody"] [data-testid="stPageLink"] a,
div[data-testid="stColumn"]:has(.menu-aktif) [data-testid="stPopoverBody"] [data-testid="stPageLink"] a,
div[data-testid="column"]:has(.menu-aktif) [data-testid="stPopoverBody"] [data-testid="stPageLink"] a {{
  background: transparent !important; border: none !important; border-radius: 10px !important; width: 100%;
  padding: .55rem .8rem !important; justify-content: flex-start; }}
[data-testid="stPopoverBody"] [data-testid="stPageLink"] a p,
div[data-testid="stColumn"]:has(.menu-aktif) [data-testid="stPopoverBody"] [data-testid="stPageLink"] a p,
div[data-testid="column"]:has(.menu-aktif) [data-testid="stPopoverBody"] [data-testid="stPageLink"] a p {{
  color: var(--teks) !important; font-weight: 600 !important; }}
[data-testid="stPopoverBody"] [data-testid="stPageLink"] a:hover,
div[data-testid="stColumn"]:has(.menu-aktif) [data-testid="stPopoverBody"] [data-testid="stPageLink"] a:hover {{
  background: var(--latar2) !important; }}

/* Tombol tema di menu: pil berbingkai tebal */
div[data-testid="stHorizontalBlock"]:has(#penanda-menu) .stButton button {{
  width: 100%; border-radius: 999px !important; background: var(--latar2) !important; border: 1.5px solid var(--teks) !important;
  padding: .4rem .8rem !important; min-height: 0 !important; }}
div[data-testid="stHorizontalBlock"]:has(#penanda-menu) .stButton button p {{ color: var(--teks) !important;
  font-size: .85rem !important; white-space: nowrap; }}

/* Tautan antarhalaman di dalam isi halaman */
[data-testid="stPageLink"] a {{ border-radius: 999px !important; padding: .4rem .9rem !important;
  border: 1px solid var(--garis) !important; background: var(--kartu) !important; }}
[data-testid="stPageLink"] a p {{ color: var(--teks) !important; font-weight: 600 !important; }}
[data-testid="stPageLink"] a:hover {{ background: var(--latar2) !important; }}

/* ---------- Banner (hero) ---------- */
.hero {{ position: relative; border-radius: 28px; overflow: hidden; min-height: 330px; display: flex; align-items: flex-end;
  padding: 2.4rem 2.6rem; margin-bottom: 1.6rem; background-size: cover; background-position: center bottom; }}
.hero .isi {{ position: relative; max-width: 760px; }}
.hero .label {{ color: #9EC1FF !important; font-size: .8rem; font-weight: 700; letter-spacing: .32em; text-transform: uppercase; margin-bottom: .8rem; }}
.hero h1 {{ color: #FFFFFF !important; font-size: clamp(2rem, 4.6vw, 3.4rem) !important; line-height: 1.05 !important;
  font-weight: 800 !important; letter-spacing: -.035em; margin: 0 0 .9rem 0 !important; padding: 0 !important; }}
.hero p {{ color: rgba(255,255,255,.9) !important; font-size: 1.05rem; line-height: 1.6; margin: 0; font-weight: 500; }}

/* ---------- Kartu ---------- */
.kotak {{ background: var(--kartu); border: 1px solid var(--garis); border-radius: 20px; padding: 1.3rem 1.4rem;
  box-shadow: var(--bayang); height: 100%; }}
.kotak h4 {{ margin: 0 0 .55rem 0 !important; padding: 0 !important; font-size: 1.05rem !important; }}
.kotak p, .kotak li {{ font-size: .95rem; line-height: 1.6; margin: 0 0 .4rem 0; color: var(--teks); }}
.kotak .kecil {{ font-size: .72rem; font-weight: 700; letter-spacing: .2em; text-transform: uppercase; color: var(--utama); margin-bottom: .45rem; }}

.angka {{ background: var(--kartu); border: 1px solid var(--garis); border-radius: 20px; padding: 1.15rem 1.3rem;
  box-shadow: var(--bayang); height: 100%; }}
.angka .label {{ font-size: .74rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: var(--redup); }}
.angka .nilai {{ font-size: 2.1rem; font-weight: 800; letter-spacing: -.03em; line-height: 1.15; margin: .35rem 0 .15rem 0; color: var(--teks); }}
.angka .ket {{ font-size: .86rem; color: var(--redup); }}

/* ---------- Kartu hasil bergaya indeks udara ---------- */
.aqi {{ border-radius: 22px; overflow: hidden; box-shadow: var(--bayang); border: 1px solid var(--garis); background: var(--kartu); }}
.aqi .atas {{ padding: 1.2rem 1.3rem 1rem 1.3rem; }}
.aqi .baris {{ display: flex; align-items: center; gap: 1rem; }}
.aqi .nomor {{ border-radius: 12px; padding: .55rem .7rem; min-width: 74px; text-align: left; }}
.aqi .nomor b {{ display: block; font-size: 1.7rem; font-weight: 800; line-height: 1; }}
.aqi .nomor small {{ font-size: .66rem; font-weight: 700; letter-spacing: .04em; }}
.aqi .status {{ flex: 1; }}
.aqi .status .judul-status {{ font-size: 1.7rem; font-weight: 800; letter-spacing: -.02em; line-height: 1.1; }}
.aqi .status .sub {{ font-size: .92rem; font-weight: 600; opacity: .85; margin-top: .15rem; }}
.aqi .wajah {{ width: 58px; height: 58px; flex: none; }}
.aqi .garis-bagi {{ height: 1px; margin: 1rem 0 .8rem 0; opacity: .35; }}
.aqi .info {{ display: flex; justify-content: space-between; font-size: .95rem; font-weight: 600; }}
.aqi .bawah {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(90px, 1fr)); gap: .2rem; padding: .85rem 1.1rem;
  background: var(--kartu); }}
.aqi .bawah div {{ text-align: center; }}
.aqi .bawah small {{ display: block; font-size: .72rem; color: var(--redup); font-weight: 600; }}
.aqi .bawah b {{ font-size: 1rem; color: var(--teks); }}

/* Kotak kecil nilai polutan */
.ubin {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(96px, 1fr)); gap: .6rem; }}
.ubin div {{ background: var(--kartu); border: 1px solid var(--garis); border-radius: 14px; padding: .6rem .75rem; }}
.ubin small {{ display: block; font-size: .74rem; color: var(--redup); font-weight: 700; }}
.ubin b {{ font-size: 1.15rem; color: var(--teks); }}
.ubin div.tinggi {{ border-color: var(--teks); }}

/* Label kelas */
.tanda {{ display: inline-block; padding: .1rem .62rem; border-radius: 999px; font-size: .82rem; font-weight: 700; line-height: 1.5; }}
.chip {{ display: inline-block; padding: .12rem .65rem; border-radius: 999px; font-size: .8rem; font-weight: 700;
  background: var(--tombol); color: var(--tombol-teks) !important; }}

/* Catatan */
.catatan {{ background: var(--kartu); border: 1px solid var(--garis); border-left: 5px solid var(--utama);
  border-radius: 14px; padding: .9rem 1.1rem; margin: .7rem 0; font-size: .95rem; line-height: 1.6; color: var(--teks); }}
.catatan.peringatan {{ border-left-color: #F5A524; }}

/* Langkah bernomor */
.langkah {{ counter-reset: no; list-style: none; padding: 0; margin: 0; display: grid; gap: .7rem; }}
.langkah li {{ counter-increment: no; position: relative; background: var(--kartu); border: 1px solid var(--garis);
  border-radius: 16px; padding: .9rem 1rem .9rem 3.6rem; box-shadow: var(--bayang); }}
.langkah li::before {{ content: counter(no, decimal-leading-zero); position: absolute; left: 1rem; top: .95rem;
  font-weight: 800; font-size: 1.05rem; color: var(--utama); }}
.langkah li b {{ display: block; font-size: 1rem; color: var(--teks); }}
.langkah li span {{ color: var(--redup); font-size: .92rem; }}

/* Tabel HTML */
.bungkus-tabel {{ background: var(--kartu); border: 1px solid var(--garis); border-radius: 18px; overflow: auto;
  box-shadow: var(--bayang); }}
.tabel {{ width: 100%; border-collapse: collapse; font-size: .92rem; }}
.tabel th {{ text-align: left; padding: .75rem .9rem; font-size: .74rem; font-weight: 700; letter-spacing: .08em;
  text-transform: uppercase; color: var(--redup); background: var(--latar2); position: sticky; top: 0; white-space: nowrap; }}
.tabel td {{ padding: .7rem .9rem; border-top: 1px solid var(--garis); vertical-align: top; color: var(--teks); }}
.tabel tr:hover td {{ background: var(--latar2); }}
.tabel td.angka-sel {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.batang {{ display: flex; align-items: center; gap: .5rem; min-width: 140px; }}
.batang i {{ display: block; height: 8px; border-radius: 99px; background: var(--utama); }}
.batang .rel {{ flex: 1; background: var(--latar2); border-radius: 99px; }}

/* Diagram teks */
.pohon {{ font-family: Consolas, 'Courier New', monospace; font-size: .92rem; font-weight: 600; line-height: 1.65;
  background: var(--kartu); border: 1px solid var(--garis); border-radius: 18px; padding: 1.1rem 1.3rem;
  white-space: pre; overflow-x: auto; color: var(--teks); box-shadow: var(--bayang); }}

/* Profil */
.profil {{ background: var(--kartu); border: 1px solid var(--garis); border-radius: 24px; overflow: hidden; box-shadow: var(--bayang); }}
.profil .sampul {{ height: 120px; background-size: cover; background-position: center bottom; }}
.profil .badan {{ text-align: center; padding: 0 1.2rem 1.4rem 1.2rem; margin-top: -80px; }}
.foto-bulat {{ width: 160px; height: 160px; border-radius: 50%; object-fit: cover; display: block; margin: 0 auto;
  border: 5px solid var(--kartu); box-shadow: var(--bayang); }}
.profil .nama {{ font-size: 1.35rem; font-weight: 800; margin-top: .7rem; letter-spacing: -.02em; color: var(--teks); }}
.profil .nim {{ color: var(--redup); font-weight: 600; }}

/* Kaki halaman */
.kaki {{ margin: 3rem -2.2rem 0 -2.2rem; background: {w['kaki']}; color: #C9CED6; padding: 2rem 2.2rem 1.6rem 2.2rem;
  border-radius: 28px 28px 0 0; }}
.kaki .kolom {{ display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 1.5rem; }}
.kaki b {{ color: #fff; display: block; margin-bottom: .4rem; }}
.kaki p, .kaki span {{ color: #9AA3B2 !important; font-size: .88rem; margin: 0 0 .25rem 0; }}
.kaki .hak {{ border-top: 1px solid #262D38; margin-top: 1.3rem; padding-top: .9rem; font-size: .8rem; color: #7B8494; }}

/* ---------- Komponen bawaan Streamlit mengikuti tema ---------- */
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {{
  border-radius: 999px !important; font-weight: 700 !important; padding: .55rem 1.3rem !important;
  background: var(--kartu) !important; color: var(--teks) !important; border: 1px solid var(--garis) !important;
  transition: transform .15s ease, box-shadow .15s ease !important;
}}
.stButton > button p, .stDownloadButton > button p {{ color: inherit !important; font-weight: 700 !important; }}
.stButton > button:hover, .stDownloadButton > button:hover {{ transform: translateY(-1px); box-shadow: var(--bayang); border-color: var(--teks) !important; }}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {{
  background: var(--tombol) !important; color: var(--tombol-teks) !important; border-color: var(--tombol) !important; }}

[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div, [data-baseweb="textarea"],
[data-testid="stNumberInputContainer"], [data-testid="stDateInput"] [data-baseweb="input"] {{
  background: var(--input) !important; border-color: var(--garis) !important; border-radius: 12px !important; }}
input, textarea, [data-baseweb="select"] div {{ color: var(--teks) !important; -webkit-text-fill-color: var(--teks) !important; }}
input::placeholder {{ color: var(--redup) !important; -webkit-text-fill-color: var(--redup) !important; }}
[data-testid="stNumberInputContainer"] button {{ background: var(--latar2) !important; color: var(--teks) !important; border: none !important; }}
[data-testid="stNumberInputContainer"] button svg {{ fill: var(--teks) !important; }}
[data-baseweb="select"] svg {{ fill: var(--redup) !important; }}
[data-baseweb="popover"] [data-baseweb="menu"], [data-baseweb="popover"] ul, [data-baseweb="popover"] li,
[data-baseweb="calendar"], [data-baseweb="calendar"] div {{ background: var(--kartu) !important; color: var(--teks) !important; }}
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"] {{ background: var(--latar2) !important; }}
[data-baseweb="calendar"] button {{ color: var(--teks) !important; }}
[data-baseweb="tag"] {{ background: var(--latar2) !important; border-radius: 999px !important; }}
[data-baseweb="tag"] span {{ color: var(--teks) !important; }}
[data-baseweb="tag"] svg {{ fill: var(--teks) !important; }}
[data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"], [data-testid="stTickBarMin"],
[data-testid="stTickBarMax"] {{ color: var(--redup) !important; }}
[data-testid="stThumbValue"], [data-testid="stSliderThumbValue"] {{ color: var(--teks) !important; font-weight: 700; }}
[data-testid="stCheckbox"] label span, [data-testid="stRadio"] label span {{ border-color: var(--redup); }}

.stTabs [data-baseweb="tab-list"] {{ gap: .4rem; flex-wrap: wrap; border-bottom: none !important; background: transparent; }}
.stTabs [data-baseweb="tab"] {{ border-radius: 999px !important; padding: .45rem 1rem !important; height: auto !important;
  background: var(--kartu) !important; border: 1px solid var(--garis) !important; }}
.stTabs [data-baseweb="tab"] p {{ color: var(--teks) !important; font-weight: 700 !important; font-size: .9rem !important; }}
.stTabs [data-baseweb="tab"][aria-selected="true"] {{ background: var(--tombol) !important; border-color: var(--tombol) !important; }}
.stTabs [data-baseweb="tab"][aria-selected="true"] p {{ color: var(--tombol-teks) !important; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none !important; }}
.stTabs [data-baseweb="tab-panel"] {{ padding-top: 1.1rem !important; }}

[data-testid="stExpander"] details {{ background: var(--kartu) !important; border: 1px solid var(--garis) !important;
  border-radius: 16px !important; }}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary p {{ color: var(--teks) !important; font-weight: 700 !important; }}
[data-testid="stExpander"] summary svg {{ fill: var(--teks) !important; }}
[data-testid="stFileUploaderDropzone"] {{ background: var(--kartu) !important; border: 2px dashed var(--garis) !important;
  border-radius: 18px !important; }}
[data-testid="stFileUploaderDropzone"] span, [data-testid="stFileUploaderDropzone"] small,
[data-testid="stFileUploaderDropzoneInstructions"] * {{ color: var(--redup) !important; }}
[data-testid="stFileUploaderFile"] * {{ color: var(--teks) !important; }}
[data-testid="stAlert"] {{ border-radius: 14px !important; }}
[data-testid="stAlert"] * {{ color: var(--teks) !important; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-color: var(--garis) !important; border-radius: 20px !important; }}
.js-plotly-plot .plotly .main-svg {{ border-radius: 14px; }}
[data-testid="stTooltipIcon"] svg {{ stroke: var(--redup) !important; }}

/* Layar sedang: menu sedikit lebih rapat */
@media (max-width: 1250px) {{
  div[data-testid="stHorizontalBlock"]:has(#penanda-menu) [data-testid="stPageLink"] a p,
  div[data-testid="stHorizontalBlock"]:has(#penanda-menu) [data-testid="stPopover"] button p {{ font-size: .86rem !important; }}
  .logo small {{ display: none; }}
}}

/* ---------- Layar HP ---------- */
@media (max-width: 760px) {{
  .block-container {{ padding: .6rem .9rem 0 .9rem !important; }}
  .hero {{ min-height: 260px; padding: 1.5rem 1.3rem; border-radius: 22px; }}
  .hero p {{ font-size: .95rem; }}
  .angka .nilai {{ font-size: 1.6rem; }}
  .kaki {{ margin: 2.5rem -.9rem 0 -.9rem; }}
  .kaki .kolom {{ grid-template-columns: 1fr; }}
  .foto-bulat {{ width: 130px; height: 130px; }}
  /* Di HP menu jadi satu baris yang bisa digeser ke samping */
  div[data-testid="stHorizontalBlock"]:has(#penanda-menu) {{ border-radius: 20px; flex-wrap: nowrap !important;
    overflow-x: auto; scrollbar-width: none; padding: .45rem .6rem; }}
  div[data-testid="stHorizontalBlock"]:has(#penanda-menu) > div {{ flex: 0 0 auto !important; width: auto !important;
    min-width: max-content !important; }}
}}
</style>
"""


def pasang_css():
    st.markdown(_css(warna()), unsafe_allow_html=True)


# =====================================================================
# Komponen
# =====================================================================
def html(teks: str):
    st.markdown(teks, unsafe_allow_html=True)


def judul(teks: str, sub: str = "", kecil: str = "", suasana: str = "senja"):
    """Banner besar bergambar siluet kota Jakarta di bagian atas halaman."""
    uri = latar.data_uri("malam" if tema_aktif() == "Malam" and suasana != "kabut" else suasana)
    lab = f'<div class="label">{escape(kecil)}</div>' if kecil else ""
    s = f"<p>{sub}</p>" if sub else ""
    html(f'<div class="hero" style="background-image:linear-gradient(90deg, rgba(7,10,18,.82) 0%, '
         f'rgba(7,10,18,.5) 45%, rgba(7,10,18,.05) 85%), url({uri})">'
         f'<div class="isi">{lab}<h1>{escape(teks)}</h1>{s}</div></div>')


def menu_atas(menu: list, aktif: str):
    """
    Menu atas bergaya IQAir: logo di kiri, menu (dengan submenu) dan tombol tema di kanan.
    Memakai st.page_link dan st.popover, jadi pindah halaman tanpa memuat ulang aplikasi.
    """
    kolom = st.columns([2.4] + [1.05] * len(menu) + [1.25], vertical_alignment="center", gap="small")
    with kolom[0]:
        html('<div id="penanda-menu"></div>')
        html('<div class="logo"><div class="tanda-logo"></div>'
             '<div><b>Udara Jakarta</b><small>Klasifikasi ISPU · Random Forest</small></div></div>')
    for kol, (judul_menu, isi) in zip(kolom[1:], menu):
        with kol:
            if any(nama == aktif for _, nama, _ in isi):
                html('<div class="menu-aktif"></div>')
            if len(isi) == 1:
                st.page_link(isi[0][0], label=judul_menu)
            else:
                with st.popover(judul_menu, use_container_width=True):
                    for path, nama, _ in isi:
                        st.page_link(path, label=nama)
    with kolom[-1]:
        st.button("Mode Malam" if tema_aktif() == "Siang" else "Mode Siang", on_click=ganti_tema,
                  key="tombol_tema", use_container_width=True)


def angka_ringkas(label: str, nilai: str, ket: str = ""):
    html(f'<div class="angka"><div class="label">{escape(label)}</div>'
         f'<div class="nilai">{escape(nilai)}</div><div class="ket">{ket}</div></div>')


def kotak(judul_: str, isi: str, kecil: str = ""):
    k = f'<div class="kecil">{escape(kecil)}</div>' if kecil else ""
    h = f"<h4>{escape(judul_)}</h4>" if judul_ else ""
    html(f'<div class="kotak">{k}{h}{isi}</div>')


def kelas(k: str) -> str:
    return (f'<span class="tanda" style="background:{C.WARNA_KELAS.get(k, C.ABU)};'
            f'color:{C.TEKS_KELAS.get(k, "#111")}">{escape(k)}</span>')


def catatan(teks: str, jenis: str = ""):
    html(f'<div class="catatan {jenis}">{teks}</div>')


def langkah(daftar: list[tuple[str, str]]):
    isi = "".join(f"<li><b>{escape(j)}</b><span>{k}</span></li>" for j, k in daftar)
    html(f'<ol class="langkah">{isi}</ol>')


def tabel(kolom: list[str], baris: list[list[str]], kanan: tuple = (), tinggi: int | None = None):
    """Tabel HTML. Isi sel boleh HTML. `kanan` = indeks kolom yang rata kanan (angka)."""
    kepala = "".join(f"<th>{escape(str(k))}</th>" for k in kolom)
    badan = "".join(
        "<tr>" + "".join(f'<td class="{"angka-sel" if i in kanan else ""}">{v}</td>' for i, v in enumerate(b)) + "</tr>"
        for b in baris)
    gaya = f' style="max-height:{tinggi}px"' if tinggi else ""
    html(f'<div class="bungkus-tabel"{gaya}><table class="tabel"><thead><tr>{kepala}</tr></thead>'
         f"<tbody>{badan}</tbody></table></div>")


def _sel(v, desimal: int) -> str:
    if v is None or (isinstance(v, float) and np.isnan(v)) or v is pd.NaT:
        return "<span style='color:var(--redup)'>–</span>"
    if isinstance(v, pd.Timestamp):
        return v.strftime("%d/%m/%Y")
    if isinstance(v, (float, np.floating)):
        t = f"{v:,.{desimal}f}" if not float(v).is_integer() or desimal > 0 else f"{v:,.0f}"
        return t.replace(",", "_").replace(".", ",").replace("_", ".")
    if isinstance(v, (int, np.integer)):
        return f"{v:,}".replace(",", ".")
    return escape(str(v))


def tabel_df(df: pd.DataFrame, desimal: dict | None = None, kolom_kelas: tuple = ("kelas", "prediksi", "Kelas"),
             tinggi: int | None = 460, indeks: bool = False):
    """Tampilkan DataFrame sebagai tabel HTML yang mengikuti tema."""
    desimal = desimal or {}
    d = df.reset_index() if indeks else df
    kolom = list(d.columns)
    kanan = tuple(i for i, k in enumerate(kolom) if pd.api.types.is_numeric_dtype(d[k]))
    baris = []
    for _, r in d.iterrows():
        sel = []
        for k in kolom:
            v = r[k]
            if k in kolom_kelas and isinstance(v, str) and v in C.WARNA_KELAS:
                sel.append(kelas(v))
            else:
                sel.append(_sel(v, desimal.get(k, 1 if pd.api.types.is_float_dtype(d[k]) else 0)))
        baris.append(sel)
    tabel(kolom, baris, kanan=kanan, tinggi=tinggi)


def wajah(k: str, warna_garis: str) -> str:
    """Ilustrasi wajah garis sederhana untuk tiap kelas (digambar sendiri dengan SVG)."""
    mulut = {"Baik": "M20 36 Q29 44 38 36", "Sedang": "M21 38 L37 38", "Buruk": "M20 41 Q29 33 38 41"}[k]
    alis = "" if k != "Buruk" else (f'<path d="M17 19 L24 21 M41 19 L34 21" stroke="{warna_garis}" '
                                    f'stroke-width="2.2" stroke-linecap="round" fill="none"/>')
    return (f'<svg class="wajah" viewBox="0 0 58 58" xmlns="http://www.w3.org/2000/svg">'
            f'<circle cx="29" cy="29" r="25" fill="none" stroke="{warna_garis}" stroke-width="2.4"/>'
            f'<circle cx="21" cy="25" r="2.6" fill="{warna_garis}"/><circle cx="37" cy="25" r="2.6" fill="{warna_garis}"/>'
            f'{alis}<path d="{mulut}" stroke="{warna_garis}" stroke-width="2.6" stroke-linecap="round" fill="none"/></svg>')


def kartu_aqi(k: str, nilai_atas: str, label_nilai: str, sub: str, info_kiri: str, info_kanan: str,
              bawah: list[tuple[str, str]]):
    """Kartu hasil bergaya indeks kualitas udara: latar penuh berwarna kelas."""
    bg, tk = C.WARNA_KELAS[k], C.TEKS_KELAS[k]
    sel_bawah = "".join(f"<div><small>{escape(a)}</small><b>{b}</b></div>" for a, b in bawah)
    html(f"""
<div class="aqi">
  <div class="atas" style="background:{bg};color:{tk}">
    <div class="baris">
      <div class="nomor" style="background:rgba(255,255,255,.35);color:{tk}"><b>{escape(nilai_atas)}</b><small>{escape(label_nilai)}</small></div>
      <div class="status"><div class="judul-status">{escape(k)}</div><div class="sub">{sub}</div></div>
      {wajah(k, tk)}
    </div>
    <div class="garis-bagi" style="background:{tk}"></div>
    <div class="info"><span>{info_kiri}</span><span>{info_kanan}</span></div>
  </div>
  <div class="bawah">{sel_bawah}</div>
</div>""")


def ubin_polutan(nilai: dict, fitur: list, tertinggi: str | None = None):
    isi = "".join(f'<div class="{"tinggi" if f == tertinggi else ""}"><small>{C.LABEL_POLUTAN[f]}</small>'
                  f'<b>{nilai[f]:.0f}</b></div>' for f in fitur)
    html(f'<div class="ubin">{isi}</div>')


def error_data(pesan: str):
    st.error(f"Data tidak tersedia. {pesan} Pastikan file ada di folder `data/` sesuai README.")


def footer():
    P = C.PROFIL
    html(f"""
<div class="kaki"><div class="kolom">
  <div><b>Klasifikasi Kualitas Udara DKI Jakarta</b>
    <p>Proyek Machine Learning dengan Random Forest untuk mengelompokkan kualitas udara harian Jakarta
    menjadi Baik, Sedang, dan Buruk.</p></div>
  <div><b>Pembuat</b><p>{escape(P.get('nama', ''))}</p><p>{escape(P.get('nim', ''))}</p>
    <p>{escape(P.get('prodi', ''))}, {escape(P.get('kelas', ''))}</p></div>
  <div><b>Sumber data</b><p>Air Quality Index in Jakarta (Kaggle)</p><p>Satu Data Jakarta</p></div>
</div><div class="hak">{escape(P.get('kampus', ''))} · {escape(P.get('mata_kuliah', ''))} · {escape(P.get('tahun_ajaran', ''))}</div></div>""")


def foto_bulat(path, nama: str) -> str:
    try:
        if path is not None and path.exists() and path.stat().st_size > 0:
            ext = path.suffix.lower().lstrip(".")
            mime = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp"}.get(ext, "jpeg")
            b64 = base64.b64encode(path.read_bytes()).decode()
            return f'<img class="foto-bulat" src="data:image/{mime};base64,{b64}" alt="Foto {escape(nama)}">'
    except Exception:
        pass
    w = warna()
    inisial = "".join(k[0] for k in nama.split()[:2]).upper() or "?"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
           f'<rect width="200" height="200" fill="{w["latar2"]}"/>'
           f'<text x="100" y="118" font-size="60" font-family="Arial, sans-serif" font-weight="700" '
           f'fill="{w["teks"]}" text-anchor="middle">{escape(inisial)}</text></svg>')
    return f'<img class="foto-bulat" src="data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}" alt="Foto">'