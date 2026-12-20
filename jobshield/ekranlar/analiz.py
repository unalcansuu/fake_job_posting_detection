"""1. ekran: Canlı İlan Analizi."""
from __future__ import annotations

import html
import re

import pandas as pd
import streamlit as st

from jobshield.model import ModelHatasi, ingilizce_mi, KISA_ALANLAR, ONAY_ALANLARI, METIN_ALANLARI
from jobshield.ortak import (alan_anahtari, kart, mevcut_alanlar, model_getir, ornekler, sayi,
                             sonuc_karti_html)
from jobshield.proje_bilgisi import ALAN_ADLARI, EK_OZELLIK_ADLARI, YAZI_ADLARI

ADIMLAR = ["① Alanlar birleşir", "② Form bilgileri", "③ Yazı özellikleri", "④ Kelimeler + LR",
           "⑤ DistilBERT", "⑥ Ortalama ve eşik"]


# ---------------------------------------------------------------- durum işlemleri
def ornek_yukle(i):
    o = ornekler()[i]
    for a, v in o["alanlar"].items():
        st.session_state[alan_anahtari(a)] = v
    st.session_state.kaynak = i
    st.session_state.orijinal = dict(o["alanlar"])
    st.session_state.sonuc = None
    st.session_state.etiket_acik = False
    st.session_state.adim = ADIMLAR[0]


def temizle():
    for a in METIN_ALANLARI + KISA_ALANLAR:
        st.session_state[alan_anahtari(a)] = ""
    for a in ONAY_ALANLARI:
        st.session_state[alan_anahtari(a)] = False
    st.session_state.kaynak = None
    st.session_state.orijinal = None
    st.session_state.sonuc = None
    st.session_state.etiket_acik = False


def duzenlendi_mi(alanlar):
    o = st.session_state.orijinal
    return o is not None and any(alanlar[a] != o[a] for a in alanlar)


def analizi_calistir():
    alanlar = mevcut_alanlar()
    st.session_state.etiket_acik = False
    if not alanlar["title"].strip() and not alanlar["description"].strip():
        st.session_state.sonuc = {"tur": "uyari", "mesaj": "Lütfen en az ilan başlığını veya ilan metnini girin."}
        return
    kaynak = st.session_state.kaynak
    veri_seti_ornegi = kaynak is not None and not duzenlendi_mi(alanlar)
    model = model_getir()
    try:
        # Veri setindeki ilanlar zaten #EMAIL_/#URL_/#PHONE_ etiketli → yeniden anonimleştirme yok
        s = model.analiz_et(alanlar, anonim=not veri_seti_ornegi)
        st.session_state.sonuc = {"tur": "canli", "s": s, "girdi": alanlar, "kaynak": kaynak,
                                  "veri_seti_ornegi": veri_seti_ornegi}
    except ModelHatasi:
        st.session_state.sonuc = {"tur": "hata", "girdi": alanlar, "kaynak": kaynak,
                                  "veri_seti_ornegi": veri_seti_ornegi}
    st.session_state.adim = ADIMLAR[0]


def kayitli_goster():
    o = ornekler()[st.session_state.kaynak]
    st.session_state.sonuc = {"tur": "kayitli", "k": o["kayitli"], "girdi": mevcut_alanlar(),
                              "kaynak": st.session_state.kaynak, "veri_seti_ornegi": True}


# ---------------------------------------------------------------- ana ekran
def goster():
    st.markdown('<h1 class="js-baslik">Bu iş ilanı şüpheli mi?</h1>'
                '<p class="js-alt">Hazır bir örnek seçin ya da kendi ilanınızı (İngilizce) yapıştırın.</p>',
                unsafe_allow_html=True)

    ornek_listesi = ornekler()
    sutunlar = st.columns(len(ornek_listesi) + 1)
    for i, o in enumerate(ornek_listesi):
        secili = st.session_state.kaynak == i
        sutunlar[i].button(("● " if secili else "") + o["ad"], key=f"ornek_{i}", on_click=ornek_yukle,
                           args=(i,), width="stretch")
    sutunlar[-1].button("Temizle", on_click=temizle, width="stretch")

    st.text_input("İlan başlığı", key=alan_anahtari("title"), placeholder="ör. Data Entry Clerk")
    st.text_area("İlan metni (iş tanımı)", key=alan_anahtari("description"), height=130,
                 placeholder="İlan açıklamasını buraya yapıştırın…")
    ayrintilar()

    st.button("İlanı analiz et", type="primary", on_click=analizi_calistir, width="stretch")

    karisik_ilan_uyarisi()

    sonuc = st.session_state.sonuc
    if sonuc is None:
        nasil_calisir()
        return
    if sonuc["tur"] == "uyari":
        st.warning(sonuc["mesaj"])
        return

    guncel = mevcut_alanlar() == sonuc["girdi"]
    if not guncel:
        # Eski ilanın sonucu yeni metnin sonucuymuş gibi görünmesin: kartı hiç gösterme
        st.info("İlan değişti. Sonucu görmek için **İlanı analiz et** düğmesine basın.")
        nasil_calisir()
        return

    if sonuc["tur"] == "hata":
        model_hata_mesaji(sonuc)
        return
    if sonuc["tur"] == "kayitli":
        k = sonuc["k"]
        st.markdown(sonuc_karti_html(k["skor"], k["esik"], k["lr"], k["bert"],
                                     " &nbsp;·&nbsp; <b>Kayıtlı demo sonucu</b>"), unsafe_allow_html=True)
        st.caption("Kayıtlı demo sonucu: model bu bilgisayarda çalıştırılamadığı için, aynı ilanın "
                   "notebook'ta hesaplanmış skoru gösteriliyor (LR: lr_son, BERT: bert_test_skor.npy).")
        etiket_bolumu(sonuc, guncel)
        return

    s = sonuc["s"]
    st.markdown(sonuc_karti_html(s.skor, s.esik, s.lr, s.bert), unsafe_allow_html=True)
    st.caption("Karar, skorun eşik 0,30'un üstünde olup olmadığına göre verilir.")
    if not ingilizce_mi(s.birlesik_metin):
        st.warning("Metin İngilizce görünmüyor. Model yalnızca İngilizce ilanlarla eğitildi; bu sonuç güvenilir olmayabilir.")
    etiket_bolumu(sonuc, guncel)
    analiz_adimlari(s, sonuc["girdi"])


def karisik_ilan_uyarisi():
    """Örnek yüklüyken başlık ve metin tamamen değiştirildiyse, gizli ayrıntılar hâlâ örneğe aittir."""
    o, k = st.session_state.orijinal, st.session_state.kaynak
    if o is None or k is None:
        return
    a = mevcut_alanlar()
    if a["title"] != o["title"] and a["description"] != o["description"]:
        ad = ornekler()[k]["ad"]
        st.warning(f"Başlık ve metin değişti, ama **İlan ayrıntıları** (şirket profili, logo, yan haklar…) hâlâ "
                   f"**{ad}** örneğinden geliyor. Kendi ilanınızı denemek için önce **Temizle**'ye basıp sonra yapıştırın.")


def ayrintilar():
    a = mevcut_alanlar()
    dolu = sum(1 for k in METIN_ALANLARI + KISA_ALANLAR if a[k].strip())
    ozet = (f"İlan ayrıntıları  ·  dolu alan {dolu}/13  ·  logo {'var' if a['has_company_logo'] else 'yok'}"
            f"  ·  uzaktan {'evet' if a['telecommuting'] else 'hayır'}")
    with st.expander(ozet):
        c1, c2 = st.columns(2)
        c1.text_area("Şirket profili", key=alan_anahtari("company_profile"), height=90)
        c2.text_area("Aranan nitelikler", key=alan_anahtari("requirements"), height=90)
        st.text_area("Yan haklar", key=alan_anahtari("benefits"), height=68)
        c = st.columns(4)
        for j, k in enumerate(KISA_ALANLAR):
            c[j % 4].text_input(ALAN_ADLARI[k], key=alan_anahtari(k))
        c = st.columns(3)
        for j, k in enumerate(ONAY_ALANLARI):
            c[j].checkbox(ALAN_ADLARI[k], key=alan_anahtari(k))


def nasil_calisir():
    st.markdown('<h2 class="js-bolum">Nasıl çalışır?</h2>', unsafe_allow_html=True)
    c = st.columns(4)
    with c[0]:
        kart(1, "İlan girilir", "Başlık, metin ve ilan ayrıntıları tek bir kayıt olur.")
    with c[1]:
        kart(2, "Bilgiler çıkarılır", "Kelimeler (TF-IDF), 14 form bilgisi ve 8 yazı özelliği.")
    with c[2]:
        kart(3, "İki model puanlar", "Lojistik regresyon ve DistilBERT 0–1 arası skor üretir.")
    with c[3]:
        kart(4, "Eşikle karar", "İki skorun ortalaması 0,30 veya üstüyse: sahte ilan şüphesi.")


def model_hata_mesaji(sonuc):
    m = model_getir()
    eksik = []
    if not m.lr_hazir:
        eksik.append(f"**LR dosyaları** (`modeller/model_dosyalari/`): {m.lr_hata}")
    if not m.bert_hazir:
        eksik.append(f"**BERT modeli** (`modeller/bert_model/`): {m.bert_hata}")
    st.error("Canlı tahmin şu anda yapılamıyor. Final model iki parçadan oluştuğu için ikisi de gerekli.\n\n"
             + "\n\n".join("- " + e for e in eksik)
             + "\n\nKurulum adımları README.md dosyasında.")
    if sonuc["veri_seti_ornegi"]:
        st.button("Kayıtlı demo sonucunu göster", on_click=kayitli_goster)
    else:
        st.caption("Yeni girilen ilanlar için kayıtlı sonuç yoktur; tahmin uydurulmaz.")


def etiket_bolumu(sonuc, guncel):
    if sonuc.get("kaynak") is None:
        return
    if not sonuc["veri_seti_ornegi"]:
        st.caption("Bu örnek düzenlendiği için veri setindeki etiket bu girişe ait değil; gerçek etiket gösterilmiyor.")
        return
    if not guncel:
        return
    o = ornekler()[sonuc["kaynak"]]
    if not st.session_state.etiket_acik:
        st.button("Gerçek etiketi göster", on_click=lambda: st.session_state.update(etiket_acik=True))
        return
    sahte = o["etiket"] == 1
    tahmin_sahte = (sonuc["s"].karar_sahte if sonuc["tur"] == "canli" else o["kayitli"]["skor"] >= o["kayitli"]["esik"])
    dogru = sahte == tahmin_sahte
    renk = "#B42318" if sahte else "#157A4C"
    yorum = {(True, True): "Model doğru bildi: sahte ilan yakalandı.",
             (False, False): "Model doğru bildi: gerçek ilan doğru tanındı.",
             (True, False): "Model yanıldı: bu sahte ilanı kaçırdı.",
             (False, True): "Model yanıldı: gerçek ilana yanlış alarm verdi."}[(sahte, tahmin_sahte)]
    st.markdown(f'<div class="js-etiket" style="border-color:{renk};color:{renk}">'
                f'Veri setindeki etiket: {"SAHTE" if sahte else "GERÇEK"} ilan '
                f'<span style="color:#10231B;font-weight:600"> — {"✓" if dogru else "✗"} {yorum}</span></div>',
                unsafe_allow_html=True)
    st.caption(f"Kaynak: test kümesi, satır {o['sira']} — bu satır eğitimde kullanılmadı.")


# ---------------------------------------------------------------- analiz adımları
def analiz_adimlari(s, girdi):
    st.markdown('<h2 class="js-bolum">Bu ilan nasıl analiz edildi?</h2>', unsafe_allow_html=True)
    st.session_state.setdefault("adim", ADIMLAR[0])
    secim = st.segmented_control("Aşama", ADIMLAR, key="adim", label_visibility="collapsed")
    with st.container(border=True):
        if secim == ADIMLAR[0]:
            adim_birlestir(s, girdi)
        elif secim == ADIMLAR[1]:
            adim_form(s)
        elif secim == ADIMLAR[2]:
            adim_yazi(s)
        elif secim == ADIMLAR[3]:
            adim_lr(s)
        elif secim == ADIMLAR[4]:
            adim_bert(s)
        elif secim == ADIMLAR[5]:
            adim_esik(s)
        else:
            st.write("Ayrıntısını görmek istediğiniz aşamaya tıklayın.")


def adim_birlestir(s, girdi):
    st.markdown("**Ne oldu?** Başlık, şirket profili, ilan metni, aranan nitelikler ve yan haklar aralarına "
                "boşluk konarak tek bir metin yapıldı. Hem LR hem BERT bu birleşik metni kullanır.")
    cipler = []
    for a in METIN_ALANLARI:
        n = len(girdi[a].strip())
        cipler.append(f'<span class="js-cip {"" if n else "kirmizi"}">{ALAN_ADLARI[a]}: '
                      f'{f"{n} karakter" if n else "boş"}</span>')
    st.markdown(" ".join(cipler), unsafe_allow_html=True)
    st.markdown(f"Birleşik metin: **{len(s.birlesik_metin):,} karakter**".replace(",", "."))
    if s.anonim_degisim:
        st.markdown(f"Gizlilik için {s.anonim_degisim} e-posta/telefon/bağlantı, veri setindeki gibi "
                    "`#EMAIL_` / `#PHONE_` / `#URL_` etiketlerine çevrildi.")


def adim_form(s):
    st.markdown("**Ne oldu?** 11 alanın boş olup olmadığı ile logo, uzaktan çalışma ve ek soru bilgisi "
                "14 sayıya çevrildi.")
    bos = [f'<span class="js-cip kirmizi">{ALAN_ADLARI[a]} boş</span>' for a in s.bos_alanlar]
    dolu = [f'<span class="js-cip">{ALAN_ADLARI[a[:-4]]} dolu</span>' for a in s.form
            if a.endswith("_bos") and s.form[a] == 0]
    st.markdown(" ".join(bos + dolu), unsafe_allow_html=True)
    st.markdown(" ".join(
        f'<span class="js-cip {"yesil" if s.form[k] else ""}">{ALAN_ADLARI[k]}: {"evet" if s.form[k] else "hayır"}</span>'
        for k in ["has_company_logo", "telecommuting", "has_questions"]), unsafe_allow_html=True)


def adim_yazi(s):
    st.markdown("**Ne oldu?** Metnin biçimiyle ilgili 8 ölçüm hesaplandı. Uzunluk ve sayı içeren dördüne "
                "log dönüşümü uygulandı, sonra hepsi eğitim verisine göre ölçeklenip 0,02 ile çarpıldı.")
    satirlar = []
    for k, ad in YAZI_ADLARI.items():
        v = s.yazi_ham[k]
        satirlar.append({"Özellik": ad, "Bu ilanda": (sayi(v, 3) if k == "buyuk_harf_orani" else str(int(v)))})
    st.dataframe(pd.DataFrame(satirlar), hide_index=True, width="stretch")


def adim_lr(s):
    st.markdown("**Ne oldu?** Metin TF-IDF ile 50.000 kelime ve kelime ikilisinden oluşan sayılara çevrildi.")
    st.markdown(f"**LR skoru: {sayi(s.lr, 3)}**")
    artiran = [t for t in s.kelime_katkilari if t[1] > 0][:8]
    azaltan = sorted([t for t in s.kelime_katkilari if t[1] < 0], key=lambda t: t[1])[:6]
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**LR skorunu artıran terimler**")
        katki_listesi(artiran, "#B42318")
    with c2:
        st.markdown("**LR skorunu azaltan terimler**")
        katki_listesi(azaltan, "#157A4C")
    ek = sorted(s.ek_katkilar, key=lambda t: -abs(t[1]))[:4]
    st.markdown("**En etkili form/yazı bilgileri:** " + " ".join(
        f'<span class="js-cip {"kirmizi" if k > 0 else "yesil"}">{ek_ad(a, s.form)} '
        f'({"+" if k > 0 else "−"}{sayi(abs(k))})</span>' for a, k in ek), unsafe_allow_html=True)
    with st.expander("Metinde göster (kırmızı = LR'yi artırır, yeşil = azaltır)"):
        st.markdown(vurgulu_metin(s), unsafe_allow_html=True)
        st.caption("Model metni bu hâliyle görür (veri setindeki &amp; gibi kodlar dahil). Kelime ikilileri vurgulanmaz.")


def ek_ad(a, form):
    """Form bilgisini bu ilandaki değeriyle adlandırır (ör. 'Şirket logosu yok')."""
    if a.endswith("_bos"):
        return ALAN_ADLARI[a[:-4]] + (" boş" if form.get(a) else " dolu")
    if a in ("has_company_logo", "telecommuting", "has_questions"):
        return ALAN_ADLARI[a] + (": evet" if form.get(a) else ": hayır")
    return EK_OZELLIK_ADLARI.get(a, a)


def katki_listesi(liste, renk):
    if not liste:
        st.caption("Yok.")
        return
    enbuyuk = max(abs(k) for _, k in liste) or 1
    for ad, k in liste:
        g = abs(k) / enbuyuk * 100
        st.markdown(f'<div style="display:flex;align-items:center;gap:.5rem;margin:.12rem 0">'
                    f'<span style="width:9.5rem;font-family:monospace;font-size:.95rem">{html.escape(ad)}</span>'
                    f'<span style="flex:1;background:#EEF3F0;border-radius:6px;height:14px">'
                    f'<span style="display:block;width:{g:.0f}%;height:14px;background:{renk};border-radius:6px"></span></span>'
                    f'<span style="width:3.2rem;text-align:right;font-size:.9rem">{sayi(abs(k))}</span></div>',
                    unsafe_allow_html=True)


def vurgulu_metin(s, en_fazla=350):
    katki = {ad: k for ad, k in s.kelime_katkilari if " " not in ad}
    enbuyuk = max([abs(k) for k in katki.values()] + [0.01])
    parcalar, son, sayac = [], 0, 0
    for m in re.finditer(r"(?u)\b\w\w+\b", s.birlesik_metin):
        if sayac >= en_fazla:
            break
        parcalar.append(html.escape(s.birlesik_metin[son:m.start()]))
        kelime = m.group(0)
        k = katki.get(kelime.lower(), 0.0)
        gorunen = html.escape(kelime)
        if re.match(r"(?i)(url|email|phone)_", kelime):
            gorunen = {"u": "[bağlantı]", "e": "[e-posta]", "p": "[telefon]"}[kelime[0].lower()]
        if abs(k) > 1e-9:
            a = min(abs(k) / enbuyuk, 1) * 0.75 + 0.1
            r = f"rgba(180,35,24,{a:.2f})" if k > 0 else f"rgba(21,122,76,{a:.2f})"
            parcalar.append(f'<span style="background:{r};border-radius:3px;padding:0 2px">{gorunen}</span>')
        else:
            parcalar.append(gorunen)
        son = m.end()
        sayac += 1
    if sayac < en_fazla:
        parcalar.append(html.escape(s.birlesik_metin[son:]))
    else:
        parcalar.append(" …")
    return '<div class="js-metin">' + "".join(parcalar) + "</div>"


def adim_bert(s):
    st.markdown("**Ne oldu?** Aynı birleşik metin, kendi verimizle ince ayar yaptığımız DistilBERT modeline "
                "verildi. BERT kelimeleri tek tek saymaz, cümle içindeki anlamlarına bakar.")
    st.markdown(f"**BERT skoru: {sayi(s.bert, 3)}**")
    if s.token_kesildi:
        st.markdown(f"Metin {s.token_sayisi} token uzunluğunda; eğitimdeki gibi **ilk 256 token** kullanıldı, gerisi kesildi.")
    else:
        st.markdown(f"Metin {s.token_sayisi} token uzunluğunda; 256 token sınırının altında olduğu için tamamı kullanıldı.")


def adim_esik(s):
    st.markdown("**Ne oldu?** İki skorun ortalaması alındı ve karar eşiğiyle karşılaştırıldı.")
    st.markdown(f"### ( LR {sayi(s.lr)} + BERT {sayi(s.bert)} ) / 2 = **{sayi(s.skor)}** "
                f"{'≥' if s.karar_sahte else '<'} {sayi(s.esik)}")
    st.markdown(f"→ **{'Sahte ilan şüphesi' if s.karar_sahte else 'Düşük sahte ilan şüphesi'}**")
    st.caption("Neden 0,30? Sahte ilanı kaçırmayı yanlış alarmdan daha maliyetli saydık ve eşiği, recall'a daha çok "
               "ağırlık veren F2 ölçüsüyle validation kümesinde seçtik.")
