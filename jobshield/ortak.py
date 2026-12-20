"""Ekranların ortak parçaları: stil, model yükleme, oturum durumu, sonuç kartı."""
from __future__ import annotations

import html

import streamlit as st

from jobshield.model import JobShieldModel, TUM_ALANLAR, ONAY_ALANLARI
from jobshield.proje_bilgisi import yukle

YESIL = "#157A4C"
KOYU_YESIL = "#0B3B2E"
KIRMIZI = "#B42318"

CSS = """
<style>
html, body, [class*="css"] { font-size: 18px; }
.block-container { padding-top: 1.6rem !important; padding-bottom: 2rem; max-width: 1180px; }
header[data-testid="stHeader"] { height: 2.2rem; background: transparent; }
h1.js-baslik { font-size: 2.15rem; font-weight: 800; color: #0B3B2E; margin: 0 0 .15rem 0; line-height: 1.15; }
p.js-alt { color: #3F5A4E; margin: 0 0 .7rem 0; font-size: 1.02rem; }
h2.js-bolum { font-size: 1.45rem; font-weight: 750; color: #0B3B2E; margin: 1.2rem 0 .5rem 0; }
div.stButton > button { font-size: 1.05rem; font-weight: 650; min-height: 2.9rem; border-radius: 10px; }
div.stButton > button p { font-size: 1.05rem; font-weight: 650; }
div.stButton > button[kind="primary"] { min-height: 3.3rem; }
div.stButton > button[kind="primary"] p { font-size: 1.3rem; font-weight: 750; }
[data-testid="stExpander"] summary p { font-size: 1.02rem; }
textarea, input { font-size: 1.02rem !important; }
[data-testid="stSidebar"] .js-marka { color: #EAF5EF; padding: 0 0 1rem 0; margin-bottom: .6rem;
    border-bottom: 1px solid rgba(234,245,239,.25); }
[data-testid="stSidebar"] .js-marka b { font-size: 1.6rem; letter-spacing: .3px; display:block; }
[data-testid="stSidebar"] .js-marka span { display:block; font-size: 1rem; opacity: .85; margin-top: .15rem; }
[data-testid="stSidebarUserContent"] { padding-top: .5rem; }
[data-testid="stSidebar"] [data-testid="stPageLink"] a { padding: .45rem .6rem; border-radius: 8px; }
[data-testid="stSidebar"] [data-testid="stPageLink"] a span, [data-testid="stSidebar"] [data-testid="stPageLink"] p { font-size: 1.08rem !important; }
[data-testid="stSidebarNav"] a span { font-size: 1.05rem !important; }
/* Sol panel: daraltılsa bile yazılar sığsın */
section[data-testid="stSidebar"][data-collapsed="false"] { min-width: 300px !important; width: 300px !important; }
[data-testid="stSidebar"] .js-marka b { white-space: nowrap; }
[data-testid="stSidebar"] [data-testid="stPageLink"] p, [data-testid="stSidebar"] [data-testid="stPageLink"] span { white-space: nowrap; }
.js-kart { background: #fff; border: 1px solid #D6E2DB; border-radius: 14px; padding: 1rem 1.1rem; height: 100%; }
.js-kart h4 { margin: 0 0 .35rem 0; font-size: 1.05rem; color: #0B3B2E; }
.js-kart p { margin: 0; font-size: .95rem; color: #33493F; }
.js-no { display:inline-block; background:#157A4C; color:#fff; border-radius:999px; width:1.6rem; height:1.6rem;
         text-align:center; line-height:1.6rem; font-weight:700; font-size:.9rem; margin-right:.4rem; }
.js-sonuc { border-radius: 16px; padding: 1.1rem 1.3rem; color: #fff; margin: .4rem 0 .6rem 0; }
.js-sonuc .durum { font-size: 1.9rem; font-weight: 800; letter-spacing: .3px; }
.js-sonuc .detay { font-size: 1.08rem; margin-top: .3rem; opacity: .95; }
.js-cubuk { position: relative; height: 22px; background: rgba(255,255,255,.28); border-radius: 11px; margin: .9rem 0 .25rem 0; }
.js-cubuk .dolgu { position:absolute; left:0; top:0; bottom:0; background:#fff; border-radius: 11px; opacity:.9; }
.js-cubuk .esik { position:absolute; top:-6px; bottom:-6px; width:4px; background:#111; }
.js-olcek { display:flex; justify-content:space-between; font-size:.9rem; opacity:.95; }
.js-etiket { border-radius: 12px; padding: .8rem 1rem; font-size: 1.15rem; font-weight: 700; border: 3px solid; background:#fff; }
.js-cip { display:inline-block; padding: .18rem .6rem; border-radius: 999px; margin: .15rem .2rem .15rem 0;
          font-size: .92rem; border: 1px solid #CFDCD5; background: #F1F6F3; }
.js-cip.kirmizi { background:#FDECEA; border-color:#F3B8B1; color:#7A1A12; }
.js-cip.yesil { background:#E5F4EC; border-color:#A9D8BF; color:#0E5434; }
.js-metin { line-height: 1.9; font-size: .98rem; background:#fff; border:1px solid #D6E2DB; border-radius:10px;
            padding:.8rem 1rem; max-height: 300px; overflow-y: auto; }
.js-gozlem { background:#FFF8E6; border-left: 6px solid #D9A400; border-radius: 10px; padding: .8rem 1rem; font-size:1.05rem; }
.js-not { font-size: .9rem; color: #4A6157; }
</style>
"""


def stil_uygula():
    st.markdown(CSS, unsafe_allow_html=True)


@st.cache_resource(show_spinner="Model yükleniyor (ilk açılışta 10–30 sn sürebilir)…")
def model_getir():
    return JobShieldModel()


@st.cache_data
def ornekler():
    return yukle("ornekler.json")


@st.cache_data
def hatalar():
    return yukle("hatalar.json")


@st.cache_data
def ozet():
    return yukle("ozet_hesaplanan.json")


def alan_anahtari(a):
    return "f_" + a


def mevcut_alanlar() -> dict:
    d = {}
    for a in TUM_ALANLAR:
        v = st.session_state.get(alan_anahtari(a), False if a in ONAY_ALANLARI else "")
        d[a] = bool(v) if a in ONAY_ALANLARI else (v or "")
    return d


def durum_baslat():
    s = st.session_state
    s.setdefault("kaynak", None)      # seçili hazır örneğin indeksi
    s.setdefault("orijinal", None)    # örneğin yüklenen alanları (düzenleme kontrolü için)
    s.setdefault("sonuc", None)       # {"tur": "canli"/"kayitli", ...}
    s.setdefault("etiket_acik", False)
    for a in TUM_ALANLAR:
        s.setdefault(alan_anahtari(a), False if a in ONAY_ALANLARI else "")


def kalici_alanlar():
    """Sayfa değişince Streamlit widget değerlerini siler; bu satır onları korur."""
    for a in TUM_ALANLAR:
        k = alan_anahtari(a)
        if k in st.session_state:
            st.session_state[k] = st.session_state[k]


def sayi(x, n=2):
    return f"{x:.{n}f}".replace(".", ",")


def sonuc_karti_html(skor, esik, lr, bert, baslik_ek=""):
    sahte = skor >= esik
    renk = KIRMIZI if sahte else YESIL
    durum = "⚠ SAHTE İLAN ŞÜPHESİ" if sahte else "✓ DÜŞÜK SAHTE İLAN ŞÜPHESİ"
    karsilastirma = "≥" if sahte else "<"
    return f"""
<div class="js-sonuc" style="background:{renk}">
  <div class="durum">{durum}</div>
  <div class="detay">Skor <b>{sayi(skor)}</b> {karsilastirma} karar eşiği <b>{sayi(esik)}</b>
     &nbsp;·&nbsp; LR: {sayi(lr)} &nbsp;·&nbsp; BERT: {sayi(bert)}{baslik_ek}</div>
  <div class="js-cubuk"><div class="dolgu" style="width:{max(skor, 0.01) * 100:.1f}%"></div>
     <div class="esik" style="left:calc({esik * 100:.1f}% - 2px)"></div></div>
  <div class="js-olcek"><span>0</span><span>eşik {sayi(esik)}</span><span>1</span></div>
</div>"""


def kart(no, baslik, metin):
    no_html = f'<span class="js-no">{no}</span>' if no else ""
    st.markdown(f'<div class="js-kart"><h4>{no_html}{html.escape(baslik)}</h4><p>{metin}</p></div>',
                unsafe_allow_html=True)
