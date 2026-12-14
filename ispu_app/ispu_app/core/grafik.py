"""Gaya grafik Plotly yang seragam dan mengikuti tema Siang/Malam yang dipilih."""
import plotly.graph_objects as go
import streamlit as st

from core import config as C
from core.ui import warna


def rapikan(fig: go.Figure, tinggi: int = 400, judul: str | None = None) -> go.Figure:
    w = warna()
    fig.update_layout(
        height=tinggi,
        margin=dict(l=12, r=12, t=56 if judul else 18, b=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    title=dict(text=""), font=dict(color=w["teks"], size=12)),
        font=dict(family="Plus Jakarta Sans, Segoe UI, Arial, sans-serif", color=w["teks"], size=13),
        hoverlabel=dict(font_size=13, bgcolor=w["kartu"], font_color=w["teks"], bordercolor=w["garis"]),
        paper_bgcolor=w["kartu"],
        plot_bgcolor=w["kartu"],
        bargap=.28,
    )
    # Judul hanya diatur bila ada, agar grafik tanpa judul tidak menampilkan "undefined"
    if judul:
        fig.update_layout(title=dict(text=f"<b>{judul}</b>", x=.02, y=.97, font=dict(size=16, color=w["teks"])))
    fig.update_xaxes(gridcolor=w["grid"], zeroline=False, linecolor=w["garis"],
                     tickfont=dict(color=w["redup"]), title_font=dict(color=w["redup"]))
    fig.update_yaxes(gridcolor=w["grid"], zeroline=False, linecolor=w["garis"],
                     tickfont=dict(color=w["redup"]), title_font=dict(color=w["redup"]))
    return fig


def tampil(fig: go.Figure, **kw):
    """Tampilkan grafik dengan warna tema aplikasi (bukan tema bawaan Streamlit)."""
    st.plotly_chart(fig, use_container_width=True, theme=None,
                    config={"displaylogo": False, "displayModeBar": False}, **kw)


def batang_peluang(peluang: dict) -> go.Figure:
    kelas = C.URUTAN
    nilai = [peluang[k] * 100 for k in kelas]
    fig = go.Figure(go.Bar(
        x=nilai, y=kelas, orientation="h",
        marker=dict(color=[C.WARNA_KELAS[k] for k in kelas], line=dict(width=0), cornerradius=8),
        text=[f"{v:.1f}%".replace(".", ",") for v in nilai], textposition="outside",
        hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
    ))
    fig.update_xaxes(range=[0, 115], title="Peluang (%)")
    fig.update_yaxes(autorange="reversed")
    return rapikan(fig, tinggi=230)


def warna_heatmap() -> list:
    w = warna()
    return [[0, w["latar2"]], [1, w["utama"]]]


def peta_stasiun(ringkas) -> go.Figure:
    """
    Peta stasiun pemantau. `ringkas` berisi kolom: stasiun, lat, lon, hari, persen_buruk, kelas_dominan, label.
    Warna titik mengikuti kelas yang paling sering muncul, ukuran mengikuti jumlah hari.
    Peta dasar memakai ubin Esri yang tidak butuh kunci API.
    """
    w = warna()
    fig = go.Figure()
    # Posisi label diatur per stasiun agar tidak saling tumpuk (Bunderan HI dan Kebon Jeruk berdekatan)
    posisi = {"Kebon Jeruk": "middle left", "Bunderan HI": "middle right"}
    sudah = set()
    besar_maks = ringkas["hari"].max()
    for _, r in ringkas.iterrows():
        k = r["kelas_dominan"]
        fig.add_trace(go.Scattermapbox(
            lat=[r["lat"]], lon=[r["lon"]], mode="markers+text",
            name=f"Paling sering {k}", legendgroup=k, showlegend=k not in sudah,
            marker=dict(size=r["hari"] / besar_maks * 26 + 16, color=C.WARNA_KELAS[k], opacity=.95),
            text=[f"  {r['label']}  "], textposition=posisi.get(r["label"], "top center"),
            textfont=dict(size=12, color=w["teks"]),
            customdata=[[r["stasiun"], r["hari"], r["persen_buruk"]]],
            hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]} hari tercatat<br>"
                          "Hari Buruk: %{customdata[2]:.1f}%<extra></extra>",
        ))
        sudah.add(k)
    fig.update_layout(
        mapbox=dict(style="white-bg", center=dict(lat=-6.245, lon=106.84), zoom=9.7,
                    layers=[dict(below="traces", sourcetype="raster", source=[w["peta"]],
                                 sourceattribution="Tiles © Esri")]),
        height=420, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor=w["kartu"],
        legend=dict(orientation="h", yanchor="bottom", y=.01, xanchor="left", x=.01,
                    bgcolor=w["kartu"], bordercolor=w["garis"], borderwidth=1, font=dict(color=w["teks"])),
        font=dict(family="Plus Jakarta Sans, Segoe UI, Arial, sans-serif"),
    )
    return fig