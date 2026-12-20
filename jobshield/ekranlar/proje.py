"""2. ekran: Projeyi Nasıl Yaptık?"""
import altair as alt
import pandas as pd
import streamlit as st

from jobshield.ortak import kart, ozet, sayi


def bn(n):
    return f"{n:,}".replace(",", ".")
from jobshield import proje_bilgisi as pb


def goster():
    o = ozet()["veri"]
    st.markdown('<h1 class="js-baslik">Projeyi nasıl yaptık?</h1>'
                '<p class="js-alt">Veri → Temizlik → Bölme → Bilgi grupları → Denemeler → Seçim → Test</p>',
                unsafe_allow_html=True)

    # ---- 1. Veri seti
    st.markdown('<h2 class="js-bolum">1 · Veri seti ve temizlik</h2>', unsafe_allow_html=True)
    c1, c2 = st.columns([1.25, 1])
    with c1:
        dagilim_grafigi(o)
    with c2:
        ham, tem = o["ham"], o["temiz"]
        kart(None, "EMSCAD (Kaggle)", f"{bn(ham['toplam'])} ilan, 18 sütun. Sahte: <b>{ham['sahte']}</b> "
             f"(%{sayi(100 * ham['sahte'] / ham['toplam'], 1)}).")
        st.write("")
        kart(None, "Temizlik: tekrar ilanlar silindi",
             f"Başlık, şirket profili, açıklama, nitelikler ve yan hakları birebir aynı olan "
             f"<b>{bn(o['silinen_tekrar'])}</b> ilan çıkarıldı (ilki tutuldu). Aynı metne farklı etiket "
             f"verilmiş ilan yoktu. Kalan: <b>{bn(tem['toplam'])}</b> ilan, <b>{tem['sahte']}</b> sahte.")
        st.write("")
        kart(None, "Sahte ilan sayısı neden önemli?",
             "Sahte ilanlar verinin yalnızca ~%5'i. Model her ilana \"gerçek\" dese bile %95 doğruluk alır; "
             "bu yüzden doğruluk (accuracy) yerine sahte sınıfına bakan ölçüler kullandık.")

    # ---- 2. Bölme
    st.markdown('<h2 class="js-bolum">2 · Eğitim / doğrulama / test ayrımı</h2>', unsafe_allow_html=True)
    b = o["bolme"]
    c = st.columns(3)
    for col, (ad, anahtar, maddeler) in zip(c, [
            ("Eğitim (train) %70", "train", [
                "Modelin <b>öğrendiği</b> kısım: ilanları etiketleriyle birlikte gördü.",
                "En büyük payı buraya verdik: model örneklerden öğreniyor, sahte ilan zaten az."]),
            ("Doğrulama (validation) %15", "val", [
                "<b>Karar verdiğimiz</b> kısım: denediğimiz modelleri burada karşılaştırdık.",
                "Final modeli (LR + BERT) ve eşik <b>0,30</b>'u burada seçtik."]),
            ("Test %15", "test", [
                "<b>Son ölçüm</b> için ayırdığımız kısım: en sonda bir kez kullandık.",
                "Modeli ve eşiği seçerken bu veriye hiç bakmadık."])]):
        with col:
            liste = "".join(f'<li style="margin:.25rem 0">{m}</li>' for m in maddeler)
            st.markdown(f'<div class="js-kart" style="min-height:19rem"><h4>{ad}</h4>'
                        f'<p><b>{bn(b[anahtar][0])}</b> ilan, <b>{b[anahtar][1]}</b> sahte</p>'
                        f'<ul style="margin:.5rem 0 0 1.1rem;padding:0;font-size:.95rem;color:#33493F">{liste}</ul></div>',
                        unsafe_allow_html=True)

    # ---- 3. Bilgi grupları
    st.markdown('<h2 class="js-bolum">3 · Modele verdiğimiz bilgi grupları</h2>', unsafe_allow_html=True)
    st.markdown("Model yazıyı doğrudan değil, sayılar üzerinden değerlendiriyor. Bu yüzden her ilandan "
                "**üç grup bilgi** çıkarıp sayıya dönüştürdük.")
    c = st.columns(3)
    for col, (ad, ozet_satir, maddeler) in zip(c, [
            ("Kelimeler (TF-IDF)", "İlanda <b>ne yazdığı</b>", [
                "<b>50.000</b> kelime ve kelime ikilisine puan verdik.",
                "\"work\" gibi her ilanda geçen kelimeler düşük, \"data entry\" gibi seyrek ifadeler yüksek puan alır.",
                "\"the\", \"and\" gibi İngilizce bağlaçlar hiç sayılmadı."]),
            ("Form bilgileri (14)", "İlanın ne kadar <b>eksiksiz doldurulduğu</b>", [
                "Şirket profili, maaş, aranan nitelikler gibi <b>11 alan boş mu</b>?",
                "Ayrıca logo, uzaktan çalışma ve başvuruda ek soru var mı?",
                "En güçlü işaretlerden biri: <b>şirket profilinin boş</b> olması."]),
            ("Yazı özellikleri (8)", "İlanın <b>nasıl yazıldığı</b>", [
                "Metin uzunluğu, büyük harf oranı, ünlem sayısı.",
                "E-posta, telefon ya da bağlantı var mı?",
                "\"work from home\", \"no experience\" gibi <b>şüpheli ifadelerin</b> sayısı."])]):
        with col:
            liste = "".join(f'<li style="margin:.25rem 0">{m}</li>' for m in maddeler)
            st.markdown(f'<div class="js-kart" style="min-height:20rem"><h4>{ad}</h4><p>{ozet_satir}</p>'
                        f'<ul style="margin:.5rem 0 0 1.1rem;padding:0;font-size:.95rem;color:#33493F">{liste}</ul></div>',
                        unsafe_allow_html=True)

    # ---- 4. Model denemeleri (validation)
    st.markdown('<h2 class="js-bolum">4 · Model denemeleri (aynı validation kümesi)</h2>', unsafe_allow_html=True)
    st.markdown("Bütün modeller aynı eğitim verisiyle eğitildi ve **aynı 2.410 validation ilanında** ölçüldü. "
                "**PR-AUC** = sahte ilanları skor sırasında ne kadar üste koyabildiğimizin özeti (1 en iyi; "
                "sahte oranı ~%4,5 olduğu için rastgele bir model ~0,045 alır).")
    karsilastirma_grafigi()
    st.markdown(
        f"**\"Yeni ilan\" sütunu neden var?** Validation'daki {pb.YAKIN_TEKRAR['toplam_sahte']} sahtenin "
        f"{pb.YAKIN_TEKRAR['kopyali_sahte']}'sinin eğitim verisinde neredeyse aynısı vardı (benzerlik ≥ 0,9). "
        f"SVM bunların hepsini yakaladı ama hiç görmediği sahtelerde recall {sayi(pb.YAKIN_TEKRAR['svm_recall_yeni'], 3)}'e düştü. "
        "Bu yüzden modelleri bir de yalnızca \"yeni\" ilanlarda karşılaştırdık.")

    # ---- 5. Final seçim
    st.markdown('<h2 class="js-bolum">5 · Final model: LR + BERT, eşik 0,30</h2>', unsafe_allow_html=True)
    c = st.columns(3)
    with c[0]:
        kart(None, "Neden LR + BERT?", "Validation'da hem bütün ilanlarda (0,919) hem yeni ilanlarda (0,850) en yüksek "
             "PR-AUC.")
    with c[1]:
        kart(None, "Neden SVM değil de LR?", "LR 0–1 arası skor (predict_proba) verir; BERT de 0–1 arası olasılık "
             "verir. İkisinin ortalaması doğrudan alınabilir. SVM'in skoru bu aralıkta değildir.")
    with c[2]:
        kart(None, "Neden eşik 0,30?", "Sahte ilanı kaçırmayı daha maliyetli saydık. Eşiği recall'a ağırlık veren "
             f"F2 ölçüsüyle seçtik: LR'de en iyi F2 eşik 0,3'te ({sayi(pb.LR_ESIK_F2[0.3], 3)}). "
             "LR + BERT'te 0,3 ile 0,4'ün F2 farkı çok küçük (0,847 / 0,858); 0,3'ü koruduk.")
    with st.expander("LR + BERT eşik tablosu (validation)"):
        st.dataframe(pd.DataFrame(pb.VAL_ESIK_TABLOSU, columns=["Eşik", "Precision", "Recall", "F1", "F2",
                                                               "Yakalanan", "Kaçan", "Yanlış alarm"]),
                     hide_index=True, width="stretch")

    # ---- 6. Test
    st.markdown('<h2 class="js-bolum">6 · Test kümesinde tek seferlik ölçüm</h2>', unsafe_allow_html=True)
    t = pd.DataFrame(pb.TEST_KARSILASTIRMA, columns=["Model", "PR-AUC (bütün test)", "PR-AUC (yeni ilanlar)"])
    st.dataframe(t.style.format({"PR-AUC (bütün test)": "{:.3f}", "PR-AUC (yeni ilanlar)": "{:.3f}"})
                 .apply(lambda r: ["font-weight:700;background:#E5F4EC" if r["Model"] == "LR + BERT" else "" for _ in r], axis=1),
                 hide_index=True, width="stretch")
    st.caption("Test kümesine (2.410 ilan, 107 sahte) yalnızca en sonda bir kez baktık. Burada da en iyi sonucu "
               "LR + BERT verdi. BERT'i yeniden eğittiğimizde skoru biraz değişti (0,818 → 0,845).")

    # ---- 7. Ek deneyler
    st.markdown('<h2 class="js-bolum">7 · Ek deneyler</h2>', unsafe_allow_html=True)
    c = st.columns(3)
    with c[0]:
        kart(None, "LLM ile sınıflandırma", f"Gemini Flash-Lite'a 300 test ilanını sorduk: PR-AUC "
             f"{sayi(pb.LLM_300['llm'], 3)}. Aynı ilanlarda LR + BERT: {sayi(pb.LLM_300['lr_bert'], 3)}.")
    with c[1]:
        kart(None, "Hibrit (LR + BERT + LLM)", "Şüpheli banttaki (0,3–0,6) ilanları LLM'e sorduk: yanlış alarm 33 → 20, "
             "ama yakalanan 89 → 87. Deney olarak kaldı.")
    with c[2]:
        kart(None, "Saldırı ve savunma", "50 sahte ilanı LLM ile daha profesyonel yeniden yazdırdık: LR'nin "
             "yakaladığı 50 → 44. Veri artırma savunmaları denendi; öneri/ileriki çalışma olarak raporlandı.")


def dagilim_grafigi(o):
    satirlar = []
    for ad, k in [("Ham veri", "ham"), ("Temizlenmiş veri", "temiz")]:
        top, sahte = o[k]["toplam"], o[k]["sahte"]
        satirlar += [{"Veri": ad, "Sınıf": "Gerçek ilan", "Sayı": top - sahte},
                     {"Veri": ad, "Sınıf": "Sahte ilan", "Sayı": sahte}]
    df = pd.DataFrame(satirlar)
    df["Etiket"] = df["Sayı"].map(lambda x: f"{x:,}".replace(",", "."))
    renk = alt.Scale(domain=["Gerçek ilan", "Sahte ilan"], range=["#157A4C", "#B42318"])
    taban = alt.Chart(df).encode(
        x=alt.X("Sınıf:N", title=None, axis=alt.Axis(labelFontSize=15, labelAngle=0)),
        y=alt.Y("Sayı:Q", title="İlan sayısı", axis=alt.Axis(labelFontSize=13, titleFontSize=14)),
        color=alt.Color("Sınıf:N", scale=renk, legend=None))
    grafik = (taban.mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=58)
              + taban.mark_text(dy=-10, fontSize=16, fontWeight="bold", color="#10231B").encode(text="Etiket:N"))
    grafik = grafik.properties(width=170, height=290).facet(
        column=alt.Column("Veri:N", title=None, sort=["Ham veri", "Temizlenmiş veri"],
                          header=alt.Header(labelFontSize=16, labelFontWeight="bold")))
    st.altair_chart(grafik.configure_view(stroke=None), width="content")


def karsilastirma_grafigi():
    df = pd.DataFrame(pb.VAL_KARSILASTIRMA, columns=["Model", "Ne kullanıyor", "Bütün val", "Yeni ilanlar"])
    df["Final"] = df["Model"].eq("LR + BERT")
    uzun = df.melt(id_vars=["Model", "Ne kullanıyor", "Final"], value_vars=["Bütün val", "Yeni ilanlar"],
                   var_name="Küme", value_name="PR-AUC").dropna()
    uzun["Etiket"] = uzun["PR-AUC"].map(lambda x: sayi(x, 3))
    sira = list(df["Model"])
    taban = alt.Chart(uzun).encode(
        y=alt.Y("Model:N", sort=sira, title=None, axis=alt.Axis(labelFontSize=14, labelLimit=220)),
        yOffset=alt.YOffset("Küme:N", sort=["Bütün val", "Yeni ilanlar"]),
        x=alt.X("PR-AUC:Q", scale=alt.Scale(domain=[0, 1]), title="PR-AUC (validation)",
                axis=alt.Axis(labelFontSize=13, titleFontSize=14)),
        color=alt.Color("Küme:N", scale=alt.Scale(domain=["Bütün val", "Yeni ilanlar"], range=["#157A4C", "#8BC3A6"]),
                        legend=alt.Legend(orient="bottom", title=None, labelFontSize=14)),
        tooltip=["Model", "Ne kullanıyor", "Küme", "Etiket"])
    grafik = (taban.mark_bar(height=11)
              + taban.mark_text(align="left", dx=4, fontSize=12, color="#10231B").encode(text="Etiket:N"))
    st.altair_chart(grafik.properties(height=520), width="stretch")
