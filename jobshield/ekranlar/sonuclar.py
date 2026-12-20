"""3. ekran: Model Sonuçları."""
import streamlit as st

from jobshield.ortak import ozet, sayi


def metrik(col, ad, deger, aciklama):
    col.markdown(f'<div class="js-kart" style="text-align:center"><div style="font-size:1.05rem;font-weight:700;color:#0B3B2E">{ad}</div>'
                 f'<div style="font-size:2.6rem;font-weight:800;color:#157A4C;line-height:1.2">{sayi(deger, 3)}</div>'
                 f'<p>{aciklama}</p></div>', unsafe_allow_html=True)


def hucre(baslik, sayi_, renk, alt):
    return (f'<div style="background:{renk};border-radius:14px;padding:1rem;text-align:center;color:#fff;height:100%">'
            f'<div style="font-size:1.15rem;font-weight:700">{baslik}</div>'
            f'<div style="font-size:2.7rem;font-weight:800;line-height:1.15">{f"{sayi_:,}".replace(",", ".")}</div>'
            f'<div style="font-size:.92rem;opacity:.95">{alt}</div></div>')


def goster():
    t = ozet()["test"]
    st.markdown('<h1 class="js-baslik">Model sonuçları</h1>'
                f'<p class="js-alt">Final model <b>LR + BERT</b> · <b>test kümesi</b> (2.410 ilan, 107 sahte) · karar eşiği '
                f'<b>{sayi(t["esik"])}</b> · ölçümler <b>sahte ilan sınıfı</b> için.</p>', unsafe_allow_html=True)

    c = st.columns(3)
    metrik(c[0], "Recall", t["recall"], "Gerçekte sahte olan ilanların ne kadarını yakaladık?")
    metrik(c[1], "Precision", t["precision"], "\"Sahte\" dediğimiz ilanların ne kadarı gerçekten sahteydi?")
    metrik(c[2], "F1", t["f1"], "Recall ile precision'ın dengeli ortalaması.")

    st.markdown('<h2 class="js-bolum">Karmaşıklık matrisi (test, eşik 0,30)</h2>', unsafe_allow_html=True)
    sol, sag = st.columns([1.35, 1])
    with sol:
        b = st.columns([1.05, 2, 2])
        b[1].markdown("<div style='text-align:center;font-weight:700'>Model: GERÇEK dedi</div>", unsafe_allow_html=True)
        b[2].markdown("<div style='text-align:center;font-weight:700'>Model: SAHTE dedi</div>", unsafe_allow_html=True)
        r = st.columns([1.05, 2, 2])
        r[0].markdown("<div style='font-weight:700;padding-top:1.6rem;font-size:.95rem;text-align:right'>Gerçekte<br>GERÇEK</div>", unsafe_allow_html=True)
        r[1].markdown(hucre("Doğru tanınan gerçek ilan", t["tn"], "#157A4C", "doğru"), unsafe_allow_html=True)
        r[2].markdown(hucre("Yanlış alarm", t["fp"], "#C2410C", "gerçek ilana \"sahte\" dendi"), unsafe_allow_html=True)
        st.write("")
        r = st.columns([1.05, 2, 2])
        r[0].markdown("<div style='font-weight:700;padding-top:1.6rem;font-size:.95rem;text-align:right'>Gerçekte<br>SAHTE</div>", unsafe_allow_html=True)
        r[1].markdown(hucre("Kaçırılan sahte ilan", t["fn"], "#B42318", "sahte ilana \"gerçek\" dendi"), unsafe_allow_html=True)
        r[2].markdown(hucre("Yakalanan sahte ilan", t["tp"], "#0B3B2E", "doğru"), unsafe_allow_html=True)
    with sag:
        st.markdown(f"""
- **107 sahte ilanın {t['tp']}'unu yakaladık**, {t['fn']}'ini kaçırdık → recall {sayi(t['recall'], 3)}.
- **{t['tp'] + t['fp']} ilana "sahte" dedik**, bunların {t['fp']}'ü aslında gerçekti → precision {sayi(t['precision'], 3)}.
- **PR-AUC {sayi(t['pr_auc'], 3)}** (eşikten bağımsız sıralama başarısı; LR tek başına {sayi(t['pr_auc_lr'], 3)}, BERT tek başına {sayi(t['pr_auc_bert'], 3)}).
- Doğruluk (accuracy) {sayi(t['accuracy'], 3)} ama yanıltıcı: hepsine "gerçek" demek bile ~0,955 verir.
""")
