"""Visual identity of the site: "Almaty haze".

Mountains of the Zailiysky Alatau above the city, layers of winter smog, drifting PM2.5 particles.
All decoration is inline SVG/CSS (no image files, no external JS). Motion stops for users who
prefer reduced motion. Colours of data always come from app_lib.who (one scale everywhere).
"""
import html

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from app_lib import who
from pm25.constants import WHO_DAILY

NAVY = "#0f1b2d"      # mountain night: sidebar, headings
INK = "#14213d"       # body text
SKY = "#d9e8f5"       # clear sky
HAZE = "#c9a27a"      # smog brown-amber
ACCENT = "#b4530a"    # amber accent (contrast ≥ 4.5 on white)
CARD = "#ffffff"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');
html, body, [class*="css"], .stMarkdown, p, li, label {{ font-family: 'Inter', system-ui, sans-serif; color: {INK}; }}
h1, h2, h3, .aq-title {{ font-family: 'Space Grotesk', 'Inter', sans-serif !important; letter-spacing: -0.02em; color: {NAVY}; }}
[data-testid="stAppViewContainer"] {{
  background: linear-gradient(180deg, #eef4fa 0%, #f7f4ef 55%, #f3ece3 100%);
}}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"] {{ background: linear-gradient(180deg, {NAVY} 0%, #1b2d47 70%, #3a3a46 100%); }}
[data-testid="stSidebar"] * {{ color: #e8eef6 !important; }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ background: rgba(201,162,122,0.25); border-radius: 8px; }}
[data-testid="stSidebarNav"] a:hover {{ background: rgba(255,255,255,0.08); border-radius: 8px; }}
.block-container {{ padding-top: 2.2rem; max-width: 820px; }}

/* page header with a small mountain ridge */
.aq-header {{ position: relative; padding: 1.1rem 1.2rem 1.6rem; margin-bottom: 1.2rem; border-radius: 18px;
  background: linear-gradient(160deg, {SKY} 0%, #eadfce 100%); overflow: hidden; }}
.aq-header .aq-kicker {{ text-transform: uppercase; font-size: 0.74rem; font-weight: 600; letter-spacing: 0.12em; color: {ACCENT}; }}
.aq-header .aq-title {{ font-size: clamp(1.7rem, 5vw, 2.4rem); font-weight: 700; margin: 0.15rem 0 0.3rem; line-height: 1.1; }}
.aq-header .aq-sub {{ font-size: 1rem; color: #33415c; max-width: 36rem; position: relative; z-index: 2; }}
.aq-header svg {{ position: absolute; left: 0; right: 0; bottom: 0; width: 100%; height: 46px; z-index: 1; }}

/* hero */
.aq-hero {{ position: relative; border-radius: 22px; overflow: hidden; margin-bottom: 1.4rem; min-height: 340px;
  box-shadow: 0 12px 30px rgba(15,27,45,0.18); animation: aq-rise .8s cubic-bezier(.2,.7,.2,1) both;
  background: linear-gradient(180deg, #5f5a66 0%, #8f8079 45%, #b39377 100%); }}
.aq-hero svg {{ position: absolute; left: 0; bottom: 0; width: 100%; height: auto; }}
.aq-hero .aq-hero-text {{ position: relative; z-index: 2; padding: 30px 26px 150px; color: #fff; }}
.aq-hero::after {{ content: ""; position: absolute; inset: 0; z-index: 1;
  background: linear-gradient(180deg, rgba(15,27,45,0.55) 0%, rgba(15,27,45,0.1) 55%, rgba(15,27,45,0) 100%); }}
.aq-hero .aq-hero-text .aq-kicker {{ color: #ffd9a8; font-size: 0.78rem; letter-spacing: 0.14em; text-transform: uppercase; font-weight: 600; }}
.aq-hero .aq-hero-text h1 {{ color: #fff !important; font-size: clamp(1.6rem, 6vw, 2.9rem); margin: 0.2rem 0; line-height: 1.05;
  text-shadow: 0 2px 14px rgba(0,0,0,0.35); padding: 0; }}
.aq-hero .aq-hero-text p {{ color: #f1f5fb; font-size: clamp(0.85rem, 2.6vw, 1.05rem); max-width: 30rem; text-shadow: 0 1px 8px rgba(0,0,0,0.4); }}
.aq-particle {{ animation: aq-drift 14s linear infinite; }}
.aq-sun {{ animation: aq-glow 7s ease-in-out infinite alternate; transform-origin: center; }}
.aq-header, .aq-card, .aq-sky {{ animation: aq-rise .7s cubic-bezier(.2,.7,.2,1) both; }}
.aq-card:nth-child(2), .aq-sky:nth-child(2) {{ animation-delay: .08s; }}
.aq-card:nth-child(3) {{ animation-delay: .16s; }}
.aq-card:nth-child(4) {{ animation-delay: .24s; }}
.aq-header svg path {{ animation: aq-slide 1.2s cubic-bezier(.2,.7,.2,1) both; }}
@keyframes aq-rise {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes aq-slide {{ from {{ transform: translateY(20px); opacity: 0; }} to {{ transform: none; }} }}
@keyframes aq-glow {{ from {{ opacity: 0.35; }} to {{ opacity: 0.75; }} }}
.aq-particle:nth-child(3n) {{ animation-duration: 19s; }}
.aq-particle:nth-child(4n) {{ animation-duration: 23s; animation-delay: -6s; }}
.aq-haze-band {{ animation: aq-breathe 9s ease-in-out infinite alternate; }}
@keyframes aq-drift {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-120px); }} }}
@keyframes aq-breathe {{ from {{ opacity: 0.55; }} to {{ opacity: 0.9; }} }}

/* KPI cards */
.aq-cards {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 0.4rem 0 1.2rem; }}
.aq-card {{ background: rgba(255,255,255,0.86); backdrop-filter: blur(6px); border: 1px solid rgba(15,27,45,0.08);
  border-radius: 16px; padding: 14px 16px; box-shadow: 0 4px 14px rgba(15,27,45,0.06); transition: transform .2s ease, box-shadow .2s ease; }}
.aq-card:hover {{ transform: translateY(-2px); box-shadow: 0 8px 20px rgba(15,27,45,0.12); }}
.aq-card .v {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.9rem; font-weight: 700; color: {NAVY}; line-height: 1.1; }}
.aq-card .l {{ font-size: 0.86rem; color: #3d4a63; margin-top: 4px; }}
.aq-card .bar {{ height: 4px; border-radius: 4px; margin-bottom: 10px; }}

/* two skies */
.aq-skies {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin: 0.6rem 0 1.2rem; }}
.aq-sky {{ border-radius: 16px; overflow: hidden; background: #fff; box-shadow: 0 4px 14px rgba(15,27,45,0.08); }}
.aq-sky svg {{ display: block; width: 100%; height: auto; }}
.aq-sky .cap {{ padding: 8px 12px 12px; font-size: 0.88rem; }}
.aq-sky .cap b {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.25rem; color: {NAVY}; }}

/* AQI legend */
.aq-legend {{ margin: 0.4rem 0 1rem; font-size: 0.78rem; color: #3d4a63; }}
.aq-legend .strip {{ position: relative; height: 12px; border-radius: 6px; }}
.aq-legend .who {{ position: absolute; top: -5px; width: 2px; height: 22px; background: {NAVY}; }}
.aq-legend .ticks {{ display: flex; justify-content: space-between; margin-top: 4px; }}

/* cigarettes */
.aq-cigs {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 0.6rem 0 1rem; }}
.aq-cigs svg {{ width: 104px; height: 23px; }}

.aq-footer {{ margin-top: 2.2rem; padding-top: 1rem; border-top: 1px solid rgba(15,27,45,0.12); font-size: 0.8rem; color: #4a5670; }}
[data-testid="stMetric"] {{ background: rgba(255,255,255,0.8); border-radius: 14px; padding: 10px 14px; border: 1px solid rgba(15,27,45,0.07); }}
.stAlert {{ border-radius: 14px; }}
@media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation: none !important; transition: none !important; }} }}
@media (max-width: 760px) {{ .aq-cards {{ grid-template-columns: 1fr 1fr; }} }}
@media (max-width: 640px) {{ .aq-skies {{ grid-template-columns: 1fr; }} .aq-card .v {{ font-size: 1.5rem; }} .block-container {{ padding-left: 1rem; padding-right: 1rem; }} }}
</style>
"""

# Simplified skyline of the Zailiysky Alatau above Almaty (viewBox width 800)
RIDGE_FAR = "M0,250 L60,205 L110,225 L170,160 L230,200 L290,130 L340,170 L400,105 L455,150 L510,120 L570,175 L630,140 L700,190 L760,165 L800,185 L800,400 L0,400 Z"
RIDGE_NEAR = "M0,300 L80,255 L150,280 L220,235 L300,270 L380,225 L450,262 L530,240 L610,275 L690,250 L800,280 L800,400 L0,400 Z"
SNOW = "M290,130 L305,145 L318,140 L340,170 L322,158 L300,162 Z M400,105 L418,122 L432,118 L455,150 L432,136 L410,140 Z M510,120 L524,134 L540,131 L556,150 L536,142 L518,146 Z"


def _haze_opacity(pm25: float) -> float:
    """Map a PM2.5 level to the opacity of the smog layer in the drawings (0.05 clean ... 0.85 very bad)."""
    return round(min(0.85, 0.05 + pm25 / 80), 2)


def _skyline_svg(pm25: float, height: int = 400, particles: int = 0, uid: str = "a") -> str:
    """Mountains + city + a smog layer whose density follows the PM2.5 value."""
    op = _haze_opacity(pm25)
    sky_top, sky_bottom = ("#4f7fb0", "#bcd6ea") if pm25 < 20 else ("#6f6a73", "#c9a27a")
    dots = "".join(
        f'<circle class="aq-particle" cx="{(i * 97) % 900}" cy="{60 + (i * 53) % 260}" r="{1.2 + (i % 3) * 0.8}" '
        f'fill="#fff4e6" opacity="{0.25 + (i % 4) * 0.12}"/>'
        for i in range(particles)
    )
    city = "".join(
        f'<rect x="{x}" y="{330 - h}" width="{w}" height="{h + 80}" fill="#1b2a40" opacity="0.92"/>'
        for x, w, h in [(30, 26, 40), (62, 18, 70), (86, 30, 30), (150, 22, 55), (178, 34, 90), (220, 20, 45),
                        (300, 28, 62), (336, 16, 110), (360, 30, 50), (430, 26, 75), (470, 40, 38), (540, 22, 95),
                        (570, 30, 52), (640, 26, 68), (676, 18, 42), (720, 34, 80), (765, 25, 48)]
    )
    return f"""
<svg viewBox="0 0 800 {height}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Mountains above Almaty with smog level {pm25:.0f} micrograms">
  <defs>
    <linearGradient id="sky{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky_top}"/><stop offset="1" stop-color="{sky_bottom}"/></linearGradient>
    <linearGradient id="haze{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9a27a" stop-opacity="0"/><stop offset="0.55" stop-color="#b98d63" stop-opacity="1"/><stop offset="1" stop-color="#8d6b4f" stop-opacity="1"/></linearGradient>
  </defs>
  <rect width="800" height="{height}" fill="url(#sky{uid})"/>
  <circle class="aq-sun" cx="610" cy="95" r="46" fill="#fff1c9"/>
  <circle cx="610" cy="95" r="90" fill="#fff1c9" opacity="0.18"/>
  <path d="{RIDGE_FAR}" fill="#7d93ad"/>
  <path d="{SNOW}" fill="#f4f8fc"/>
  <path d="{RIDGE_NEAR}" fill="#4f6580"/>
  {city}
  <rect class="aq-haze-band" x="0" y="150" width="800" height="{height - 150}" fill="url(#haze{uid})" opacity="{op}"/>
  <g>{dots}</g>
</svg>"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def apply_plotly_theme() -> None:
    """One look for every chart: Inter font, transparent background, soft grid."""
    tpl = go.layout.Template(pio.templates["plotly_white"])
    tpl.layout.font = {"family": "Inter, system-ui, sans-serif", "color": INK, "size": 13}
    tpl.layout.paper_bgcolor = "rgba(0,0,0,0)"
    tpl.layout.plot_bgcolor = "rgba(255,255,255,0.6)"
    tpl.layout.colorway = [ACCENT, NAVY, "#4f7fb0", HAZE, "#7a0177"]
    pio.templates["almaty"] = tpl
    pio.templates.default = "almaty"


def page_header(kicker: str, title: str, subtitle: str) -> None:
    ridge = ('<svg viewBox="0 0 800 46" preserveAspectRatio="none" aria-hidden="true">'
             '<path d="M0,46 L0,30 L70,14 L120,26 L190,6 L250,24 L320,10 L380,28 L450,4 L520,22 L590,12 L660,30 L730,16 L800,26 L800,46 Z" fill="#c9a27a" opacity="0.45"/>'
             '<path d="M0,46 L0,38 L90,26 L170,36 L260,22 L350,34 L440,24 L540,36 L640,26 L730,34 L800,30 L800,46 Z" fill="#4f6580" opacity="0.55"/></svg>')
    st.markdown(
        f'<div class="aq-header"><div class="aq-kicker">{html.escape(kicker)}</div>'
        f'<div class="aq-title">{html.escape(title)}</div><div class="aq-sub">{subtitle}</div>{ridge}</div>',
        unsafe_allow_html=True,
    )


def hero(kicker: str, title: str, text: str, pm25: float) -> None:
    st.markdown(
        f'<div class="aq-hero">{_skyline_svg(pm25, height=420, particles=40, uid="hero")}'
        f'<div class="aq-hero-text"><div class="aq-kicker">{html.escape(kicker)}</div><h1>{html.escape(title)}</h1>'
        f'<p>{text}</p></div></div>',
        unsafe_allow_html=True,
    )


def two_skies(summer: float, winter: float) -> None:
    """The same view with the summer and the winter average smog level."""
    def panel(value, label, uid):
        return (f'<div class="aq-sky">{_skyline_svg(value, height=300, particles=int(value / 2), uid=uid)}'
                f'<div class="cap">{label}<br><b>{value:g} µg/m³</b> · {who.band(value)[0]}</div></div>')
    st.markdown(f'<div class="aq-skies">{panel(summer, "Typical summer day", "s")}{panel(winter, "Typical winter day", "w")}</div>',
                unsafe_allow_html=True)


def kpi_cards(items: list[tuple[str, str, str]]) -> None:
    """items: (value, label, colour of the top bar)."""
    cards = "".join(f'<div class="aq-card"><div class="bar" style="background:{c}"></div>'
                    f'<div class="v">{html.escape(v)}</div><div class="l">{html.escape(l)}</div></div>' for v, l, c in items)
    st.markdown(f'<div class="aq-cards">{cards}</div>', unsafe_allow_html=True)


def aqi_legend() -> None:
    stops = ", ".join(f"{c} {p * 100:.0f}%" for p, c in who.COLORSCALE)
    who_pos = WHO_DAILY / who.SCALE_MAX * 100
    st.markdown(
        f'<div class="aq-legend"><div class="strip" style="background:linear-gradient(90deg, {stops})">'
        f'<div class="who" style="left:{who_pos:.1f}%" title="WHO 24-hour guideline"></div></div>'
        f'<div class="ticks"><span>0</span><span>15 WHO</span><span>35</span><span>55</span><span>100</span><span>150+ µg/m³</span></div></div>',
        unsafe_allow_html=True,
    )


def cigarettes_row(n: float, max_icons: int = 20) -> None:
    """A row of cigarettes; the last one is partly burnt to show fractions."""
    full, frac = int(min(n, max_icons)), (n - int(n)) if n < max_icons else 0
    def cig(fill):
        w = 46 * fill
        return ('<svg viewBox="0 0 64 14" aria-hidden="true"><rect x="0" y="3" width="14" height="8" rx="2" fill="#d9822b"/>'
                f'<rect x="14" y="3" width="{w:.1f}" height="8" fill="#fbfbf8" stroke="#c9c2b8" stroke-width="0.6"/>'
                f'<rect x="{14 + w:.1f}" y="3" width="4" height="8" fill="#7a3b12" opacity="{0.9 if fill > 0 else 0}"/></svg>')
    icons = "".join(cig(1.0) for _ in range(full)) + (cig(frac) if frac > 0.05 else "")
    more = f'<span style="align-self:center">+{n - max_icons:.0f} more</span>' if n > max_icons else ""
    st.markdown(f'<div class="aq-cigs" role="img" aria-label="{n:.1f} cigarettes">{icons}{more}</div>', unsafe_allow_html=True)


def footer() -> None:
    st.markdown('<div class="aq-footer">SDS 311 Final Project · Data: OpenAQ via Kaggle (MIT licence), Open-Meteo · '
                'Based on historical data, not medical advice.</div>', unsafe_allow_html=True)
