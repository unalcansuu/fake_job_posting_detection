"""4. ekran: Model Nerede Yanıldı?"""
import html
from collections import Counter

import streamlit as st

from jobshield.ortak import hatalar, ozet, sayi
from jobshield.proje_bilgisi import ALAN_ADLARI, YAZI_ADLARI

TURLER = {"Kaçırılan sahte ilan": "kacirilan", "Yanlış alarm": "yanlis_alarm"}
VARSAYILAN = {"kacirilan": "(Work from Home) $20/hr", "yanlis_alarm": "Data Entry ($18/hr)"}
ESIK = 0.30


def ozellik_adi(ad, alanlar):
    """LR özelliğini bu ilandaki değeriyle okunur hâle getirir."""
    if ad.endswith("_bos"):
        alan = ad[:-4]
        return f"{ALAN_ADLARI[alan]} {'boş' if not str(alanlar.get(alan, '')).strip() else 'dolu'}"
    if ad in ("has_company_logo", "telecommuting", "has_questions"):
        return f"{ALAN_ADLARI[ad]}: {'evet' if alanlar.get(ad) else 'hayır'}"
    return YAZI_ADLARI.get(ad, ad)


def kpi(col, baslik, deger, alt, renk):
    col.markdown(f'<div class="js-kart" style="text-align:center">'
                 f'<div style="font-weight:700;color:#0B3B2E">{baslik}</div>'
                 f'<div style="font-size:2.3rem;font-weight:800;color:{renk};line-height:1.2">{deger}</div>'
                 f'<p>{alt}</p></div>', unsafe_allow_html=True)


def ozet_bolumu(h):
    toplam, sahte = ozet()["veri"]["bolme"]["val"]
    gercek = toplam - sahte
    n_fn, n_fp = len(h["kacirilan"]), len(h["yanlis_alarm"])
    c = st.columns(3)
    kpi(c[0], "Yakalanan sahte ilan", f"{sahte - n_fn} / {sahte}", "sahte ilanların çoğunu yakaladık", "#0B3B2E")
    kpi(c[1], "Kaçırılan sahte ilan", str(n_fn), f"{sahte} sahteden {n_fn} tanesine \"gerçek\" dedik", "#B42318")
    kpi(c[2], "Yanlış alarm", str(n_fp), f"{gercek:,} gerçek ilandan {n_fp} tanesine \"sahte\" dedik".replace(",", "."),
        "#C2410C")


def bulgular(h):
    fn, fp = h["kacirilan"], h["yanlis_alarm"]
    en_sik, en_sik_n = Counter(r["kategori"] for r in fn).most_common(1)[0]
    ikisi_dusuk = sum(r["final"]["lr"] < 0.5 and r["final"]["bert"] < 0.5 for r in fn)
    profil_bos = sum(not r["alanlar"]["company_profile"].strip() for r in fp)
    logo_yok = sum(not r["alanlar"]["has_company_logo"] for r in fp)
    ayrisan = [r for r in fp if abs(r["final"]["lr"] - r["final"]["bert"]) > 0.5]

    st.markdown('<h2 class="js-bolum">Bu hatalardan ne öğrendik?</h2>', unsafe_allow_html=True)
    c = st.columns(3)
    kartlar = [
        ("1", "Kaçırılanlar profesyonel yazılmış",
         f"{len(fn)} kaçırılan ilandan <b>{en_sik_n}</b> tanesi \"{html.escape(en_sik.lower())}\". "
         f"{'<b>Hepsinde</b>' if ikisi_dusuk == len(fn) else f'<b>{ikisi_dusuk}</b> tanesinde'} hem LR hem BERT 0,5'in altında skor verdi: iki model de kurumsal dile kandı."),
        ("2", "Yanlış alarmlarda işveren bilgisi eksik",
         f"{len(fp)} yanlış alarmdan <b>{profil_bos}</b> tanesinde şirket profili boş, <b>{logo_yok}</b> tanesinde logo yok. "
         "Model eksik bilgiyi sahtelik işareti sayıyor."),
        ("3", "İki model anlaşamayınca alarm çıkıyor",
         f"{len(fp)} yanlış alarmdan <b>{len(ayrisan)}</b> tanesinde LR ile BERT'in skoru birbirinden 0,5'ten fazla farklı. "
         "Biri çok yüksek verince ortalama eşiği geçiyor."),
    ]
    for col, (no, baslik, metin) in zip(c, kartlar):
        col.markdown(f'<div class="js-kart"><h4><span class="js-no">{no}</span>{baslik}</h4><p>{metin}</p></div>',
                     unsafe_allow_html=True)


def skor_cubugu(ad, deger, renk):
    return (f'<div style="display:flex;align-items:center;gap:.6rem;margin:.35rem 0">'
            f'<span style="width:5.4rem;font-weight:700">{ad}</span>'
            f'<span style="flex:1;position:relative;background:#EEF3F0;border-radius:7px;height:16px">'
            f'<span style="position:absolute;left:0;top:0;bottom:0;width:{max(deger, 0.01) * 100:.0f}%;'
            f'background:{renk};border-radius:7px"></span>'
            f'<span style="position:absolute;left:calc({ESIK * 100:.0f}% - 1px);top:-4px;bottom:-4px;width:3px;background:#111"></span>'
            f'</span><span style="width:3rem;text-align:right">{sayi(deger)}</span></div>')


def neden_kutusu(r):
    f = r["final"]
    st.markdown('<div style="margin:.6rem 0 .3rem 0;color:#0B3B2E;font-size:1.2rem;font-weight:750">Model neden böyle düşündü?</div>', unsafe_allow_html=True)
    st.markdown(skor_cubugu("LR", f["lr"], "#157A4C") + skor_cubugu("BERT", f["bert"], "#5B8DEF")
                + skor_cubugu("Ortalama", f["skor"], "#0B3B2E")
                + '<div class="js-not" style="margin-top:.2rem">Siyah çizgi: karar eşiği 0,30</div>',
                unsafe_allow_html=True)
    fark = abs(f["lr"] - f["bert"])
    if fark > 0.5:
        yuksek = "LR" if f["lr"] > f["bert"] else "BERT"
        st.markdown(f"**İki model ayrıştı:** {yuksek} bu ilanı sahte buldu, diğeri bulmadı.")
    elif max(f["lr"], f["bert"]) < 0.5:
        st.markdown("**İki model de** bu ilana düşük skor verdi.")
    else:
        st.markdown("**İki model de** bu ilana yüksek skor verdi.")

    st.markdown("**LR'yi en çok etkileyen bilgiler**")
    satirlar = []
    for ad, k, kelime in r["lr_katki"][:5]:
        etiket = html.escape(ad) if kelime else html.escape(ozellik_adi(ad, r["alanlar"]))
        yon = ("▲ sahteye iter", "#B42318") if k > 0 else ("▼ gerçeğe iter", "#157A4C")
        yazi = f'<span style="font-family:monospace">{etiket}</span>' if kelime else etiket
        satirlar.append(f'<div style="display:flex;justify-content:space-between;gap:.5rem;margin:.15rem 0">'
                        f'<span>{yazi}</span><span style="color:{yon[1]};white-space:nowrap">{yon[0]}</span></div>')
    st.markdown("".join(satirlar), unsafe_allow_html=True)


def goster():
    h = hatalar()
    st.markdown('<h1 class="js-baslik">Model nerede yanıldı?</h1>', unsafe_allow_html=True)
    st.markdown('<p class="js-alt">Final modelin (LR + BERT, eşik 0,30) validation kümesinde yanıldığı ilanlar '
                've ekibimizin notları.</p>', unsafe_allow_html=True)

    ozet_bolumu(h)
    bulgular(h)

    st.markdown('<h2 class="js-bolum">Hataları tek tek inceleyin</h2>', unsafe_allow_html=True)
    tur_ad = st.segmented_control("Hata türü", list(TURLER), default="Kaçırılan sahte ilan",
                                  key="hata_turu", label_visibility="collapsed")
    tur = TURLER[tur_ad or "Kaçırılan sahte ilan"]
    kayitlar = h[tur]
    etiketler = [f"{r['title'].strip()}  ·  {r['kategori']}" for r in kayitlar]
    varsayilan = next(i for i, r in enumerate(kayitlar) if r["title"].strip() == VARSAYILAN[tur])
    secim = st.selectbox(f"{len(kayitlar)} kayıttan biri", range(len(kayitlar)), index=varsayilan,
                         format_func=lambda i: etiketler[i], key=f"secim_{tur}")
    r = kayitlar[secim]

    sol, sag = st.columns([1.45, 1])
    with sol:
        st.markdown(f"### {html.escape(r['title'].strip())}")
        kesit = r["kesit"].replace("\xa0", " ")
        tam = r.get("tam_metin", "").replace("\xa0", " ")
        st.markdown(f'<div class="js-metin" style="max-height:190px">{html.escape(kesit)}'
                    f'{"…" if len(tam) > len(kesit) else ""}</div>', unsafe_allow_html=True)
        if len(tam) > len(kesit):
            with st.expander("İlan metninin tamamını göster"):
                st.markdown(f'<div class="js-metin" style="max-height:320px">{html.escape(tam)}</div>',
                            unsafe_allow_html=True)
        st.write("")
        st.markdown(f'<div class="js-gozlem"><b>Ekibimizin gözlemi:</b> {html.escape(r["not"])}<br>'
                    f'<span class="js-not">Kategori: {html.escape(r["kategori"])}</span></div>', unsafe_allow_html=True)
    with sag:
        etiket = "SAHTE" if r["etiket"] == 1 else "GERÇEK"
        tahmin = "SAHTE" if r["final"]["skor"] >= ESIK else "GERÇEK"
        with st.container(border=True):
            st.markdown(f'<p style="font-size:1.1rem;margin:0"><b>Gerçek etiket:</b> {etiket} &nbsp;·&nbsp; '
                        f'<b>Model:</b> {tahmin}</p>', unsafe_allow_html=True)
            neden_kutusu(r)

    st.markdown('<h2 class="js-bolum">Bu türdeki hataların kategorileri</h2>', unsafe_allow_html=True)
    sayac = Counter(k["kategori"] for k in kayitlar)
    st.markdown(" ".join(f'<span class="js-cip">{html.escape(k)}: <b>{n}</b></span>' for k, n in sayac.most_common()),
                unsafe_allow_html=True)
