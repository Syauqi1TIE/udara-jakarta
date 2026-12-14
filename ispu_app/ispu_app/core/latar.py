"""
Ilustrasi latar banner: siluet gedung-gedung Jakarta dengan Monas, digambar sebagai SVG.
Dibuat dari kode (tanpa file gambar luar), dengan beberapa suasana langit.
"""
import base64
import random
from functools import lru_cache

# Warna langit (atas -> bawah), warna kabut, dan warna gedung (jauh, tengah, dekat)
SUASANA = {
    "senja": dict(langit=["#2B3A67", "#6C7BA6", "#E7A57E", "#F3C9A0"], kabut="#F3C9A0",
                  gedung=["#7E7F9E", "#4A4E70", "#1F2238"], matahari="#FFD9A8"),
    "kabut": dict(langit=["#5D6B80", "#93A0B3", "#C9CFD8", "#DADDE2"], kabut="#D8DCE2",
                  gedung=["#A3ABB8", "#6E7889", "#363E4C"], matahari="#F2F2EE"),
    "pagi": dict(langit=["#1E4F96", "#4C85C9", "#9CC3EA", "#D6E7F5"], kabut="#D6E7F5",
                 gedung=["#8AA6C6", "#4E6D96", "#1D3355"], matahari="#FFF6D8"),
    "malam": dict(langit=["#070B17", "#111C38", "#22345E", "#3A4D7A"], kabut="#3A4D7A",
                  gedung=["#2C3A5C", "#1A2440", "#0B1020"], matahari="#E8ECF5"),
}

L, T = 1600, 520  # ukuran kanvas SVG


def _baris_gedung(acak: random.Random, dasar: int, tinggi_min: int, tinggi_max: int,
                  lebar_min: int, lebar_max: int, warna: str, jendela: str | None) -> str:
    """Satu lapis deretan gedung di sepanjang lebar kanvas."""
    bagian, x = [], -20
    while x < L + 20:
        w = acak.randint(lebar_min, lebar_max)
        h = acak.randint(tinggi_min, tinggi_max)
        y = dasar - h
        bagian.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h + 4}" fill="{warna}"/>')
        jenis = acak.random()
        if jenis < 0.18:   # atap runcing
            bagian.append(f'<polygon points="{x},{y} {x + w / 2},{y - acak.randint(14, 34)} {x + w},{y}" fill="{warna}"/>')
        elif jenis < 0.34:  # menara antena
            ax = x + w * acak.uniform(.3, .7)
            bagian.append(f'<rect x="{ax:.1f}" y="{y - acak.randint(18, 46)}" width="3" height="50" fill="{warna}"/>')
        elif jenis < 0.48:  # atap bertingkat
            bagian.append(f'<rect x="{x + w * .2:.1f}" y="{y - 14}" width="{w * .6:.1f}" height="16" fill="{warna}"/>')
        if jendela and w > 26 and h > 60:
            for jy in range(y + 10, dasar - 10, 14):
                for jx in range(x + 6, x + w - 8, 10):
                    if acak.random() < 0.28:
                        bagian.append(f'<rect x="{jx}" y="{jy}" width="4" height="6" fill="{jendela}" opacity="{acak.uniform(.35, .9):.2f}"/>')
        x += w + acak.randint(0, 6)
    return "".join(bagian)


def _monas(cx: float, dasar: float, warna: str, emas: str) -> str:
    """Siluet Monumen Nasional: pelataran, cawan, tugu meruncing, dan lidah api."""
    return (
        f'<rect x="{cx - 95}" y="{dasar - 16}" width="190" height="20" fill="{warna}"/>'
        f'<polygon points="{cx - 70},{dasar - 16} {cx + 70},{dasar - 16} {cx + 52},{dasar - 46} {cx - 52},{dasar - 46}" fill="{warna}"/>'
        f'<rect x="{cx - 56}" y="{dasar - 54}" width="112" height="10" fill="{warna}"/>'
        f'<polygon points="{cx - 13},{dasar - 54} {cx + 13},{dasar - 54} {cx + 8},{dasar - 300} {cx - 8},{dasar - 300}" fill="{warna}"/>'
        f'<polygon points="{cx - 20},{dasar - 300} {cx + 20},{dasar - 300} {cx + 12},{dasar - 312} {cx - 12},{dasar - 312}" fill="{warna}"/>'
        f'<path d="M{cx - 7},{dasar - 312} C{cx - 12},{dasar - 330} {cx - 2},{dasar - 338} {cx},{dasar - 352} '
        f'C{cx + 3},{dasar - 338} {cx + 12},{dasar - 330} {cx + 7},{dasar - 312} Z" fill="{emas}"/>'
    )


@lru_cache(maxsize=16)
def svg(suasana: str = "senja", benih: int = 7) -> str:
    s = SUASANA.get(suasana, SUASANA["senja"])
    acak = random.Random(benih + sum(map(ord, suasana)))
    langit = s["langit"]
    stop = "".join(f'<stop offset="{i / (len(langit) - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(langit))
    jauh, tengah, dekat = s["gedung"]
    malam = suasana == "malam"
    bintang = ""
    if malam:
        bintang = "".join(f'<circle cx="{acak.uniform(0, L):.0f}" cy="{acak.uniform(0, T * .45):.0f}" '
                          f'r="{acak.uniform(.6, 1.6):.1f}" fill="#fff" opacity="{acak.uniform(.3, .9):.2f}"/>'
                          for _ in range(90))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {L} {T}" preserveAspectRatio="xMidYMax slice" shape-rendering="crispEdges">
<defs>
  <linearGradient id="l" x1="0" y1="0" x2="0" y2="1">{stop}</linearGradient>
  <radialGradient id="m" cx="0.72" cy="0.58" r="0.35">
    <stop offset="0" stop-color="{s['matahari']}" stop-opacity=".95"/>
    <stop offset="0.25" stop-color="{s['matahari']}" stop-opacity=".45"/>
    <stop offset="1" stop-color="{s['matahari']}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="k" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{s['kabut']}" stop-opacity="0"/>
    <stop offset="1" stop-color="{s['kabut']}" stop-opacity=".55"/>
  </linearGradient>
</defs>
<rect width="{L}" height="{T}" fill="url(#l)"/>
{bintang}
<rect width="{L}" height="{T}" fill="url(#m)"/>
<g opacity=".75">{_baris_gedung(acak, T - 40, 90, 230, 30, 80, jauh, None)}</g>
<rect y="{T * .45:.0f}" width="{L}" height="{T * .55:.0f}" fill="url(#k)"/>
<g shape-rendering="geometricPrecision">{_monas(L * .68, T - 28, tengah, "#E8B04A")}</g>
<g>{_baris_gedung(acak, T - 20, 60, 170, 36, 96, tengah, "#FFE7A8" if malam else None)}</g>
<g>{_baris_gedung(acak, T + 2, 30, 110, 50, 130, dekat, "#FFD27A" if malam else None)}</g>
<rect y="{T - 6}" width="{L}" height="6" fill="{dekat}"/>
</svg>'''


def data_uri(suasana: str = "senja") -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg(suasana).encode()).decode()
