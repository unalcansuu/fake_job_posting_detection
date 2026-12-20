"""JobShield AI — Sahte İş İlanı Analizi (Streamlit). Çalıştırma: streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="JobShield AI", page_icon="🛡️", layout="wide", initial_sidebar_state="expanded")

from jobshield.ortak import durum_baslat, kalici_alanlar, model_getir, stil_uygula  # noqa: E402
from jobshield.ekranlar import analiz, hatalar, proje, sonuclar  # noqa: E402

stil_uygula()
durum_baslat()
kalici_alanlar()

sayfalar = [
    st.Page(analiz.goster, title="Canlı İlan Analizi", icon=":material/search:", url_path="analiz", default=True),
    st.Page(proje.goster, title="Projeyi Nasıl Yaptık?", icon=":material/route:", url_path="proje"),
    st.Page(sonuclar.goster, title="Model Sonuçları", icon=":material/monitoring:", url_path="sonuclar"),
    st.Page(hatalar.goster, title="Model Nerede Yanıldı?", icon=":material/error:", url_path="hatalar"),
]
secili = st.navigation(sayfalar, position="hidden")

with st.sidebar:
    # Başlık menünün üstünde
    st.markdown('<div class="js-marka"><b>🛡️ JobShield AI</b><span>Sahte iş ilanı analizi</span></div>',
                unsafe_allow_html=True)
    for sayfa in sayfalar:
        st.page_link(sayfa)

model_getir()  # model açılışta arka planda yüklensin; ilk analiz beklemesin

secili.run()
