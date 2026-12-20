"""Notebook çıktılarından alınan, uygulamada gösterilen sabit sayılar.

Her değerin yanında kaynak hücre yazılıdır (proje.ipynb = ana notebook).
Hesaplanabilen sayılar (veri dağılımı, test metrikleri, karmaşıklık matrisi)
veri/ozet_hesaplanan.json'dan okunur; bu dosya araclar/veri_hazirla.py ile
projenin kendi dosyalarından yeniden üretilebilir.
"""
import json
from pathlib import Path

VERI = Path(__file__).resolve().parent.parent / "veri"


def yukle(ad):
    with open(VERI / ad, encoding="utf-8") as f:
        return json.load(f)


# Validation kümesi (2.410 ilan, 108 sahte) – model seçimi burada yapıldı.
# "Yeni ilanlar": train'deki en benzer ilana kosinüs benzerliği < 0,9 olan val ilanları.
# Kaynak: proje.ipynb hücre 19, 20, 25, 30, 32, 35, 36, 42, 44, 47, 49
VAL_KARSILASTIRMA = [
    # (model, ne kullanıyor, PR-AUC bütün val, PR-AUC yeni ilanlar)
    ("Hepsine 'gerçek' de", "Hiç model yok (taban çizgisi)", 0.045, 0.043),  # yeni: 71 sahte / 1.664 ilan
    ("Naive Bayes", "Kelimeler", 0.391, 0.334),
    ("Emb-1", "Hazır cümle embedding'i", 0.511, 0.422),
    ("Emb-2", "Embedding + form + yazı", 0.581, 0.502),
    ("Random Forest", "5.000 kelime + form + yazı", 0.811, 0.639),
    ("XGBoost", "5.000 kelime + form + yazı", 0.849, 0.724),
    ("LR-1", "Kelimeler", 0.853, 0.747),  # yeni: LR-1 yeniden eğitilerek hesaplandı (bütün val 0,853 ile doğrulandı)
    ("LR-3", "Kelimeler + form + yazı (ayarsız)", 0.877, 0.779),
    ("DistilBERT", "Metnin kendisi (ince ayar)", 0.876, 0.798),
    ("LR ayarlı (lr_son)", "Kelimeler + form + yazı (C=10)", 0.894, 0.801),
    ("SVM ayarlı", "Kelimeler + form + yazı (C=1)", 0.901, 0.814),
    ("LR + BERT", "İki skorun ortalaması", 0.919, 0.850),
]

# Test kümesi (2.410 ilan, 107 sahte; 81'i "yeni" sahte) – tek sefer, en sonda.
# Kaynak: proje.ipynb hücre 51
TEST_KARSILASTIRMA = [
    ("Naive Bayes", 0.353, 0.345),
    ("Emb-2", 0.517, 0.447),
    ("Random Forest", 0.778, 0.670),
    ("XGBoost", 0.831, 0.748),
    ("DistilBERT", 0.845, 0.779),
    ("LR ayarlı (lr_son)", 0.861, 0.809),
    ("SVM ayarlı", 0.865, 0.804),
    ("LR + BERT", 0.876, 0.830),
]

# LR + BERT eşik tablosu – validation (hücre 50)
VAL_ESIK_TABLOSU = [
    # eşik, P, R, F1, F2, yakalanan, kaçan, yanlış alarm
    (0.2, 0.693, 0.898, 0.782, 0.848, 97, 11, 43),
    (0.3, 0.764, 0.870, 0.814, 0.847, 94, 14, 29),
    (0.4, 0.845, 0.861, 0.853, 0.858, 93, 15, 17),
    (0.5, 0.910, 0.843, 0.875, 0.855, 91, 17, 9),
]

# LR ayarlı eşik tablosu – validation (hücre 45): eşik 0,3 burada seçildi (en yüksek F2)
LR_ESIK_F2 = {0.1: 0.738, 0.2: 0.813, 0.3: 0.854, 0.4: 0.839, 0.5: 0.798, 0.6: 0.784}

# Yakın tekrar analizi – validation, benzerlik eşiği 0,9 (hücre 43, 49)
YAKIN_TEKRAR = {"kopyali_sahte": 37, "toplam_sahte": 108, "svm_recall_kopyali": 1.000,
                "svm_recall_yeni": 0.634}

# Ek deneyler (final akışa girmedi) – hücre 60, 62, 67-78
LLM_300 = {"llm": 0.633, "lr_bert": 0.964}  # 300 ilanlık test alt kümesi, PR-AUC
HIBRIT = {"lr_bert": (89, 18, 33), "hibrit": (87, 20, 20)}  # yakalanan, kaçan, yanlış alarm
SALDIRI = {"lr": (50, 44), "bert": (49, 38), "lr_bert": (50, 44)}  # 50 sahte: önce → sonra yakalanan

YAZI_ADLARI = {
    "metin_uzunluk": "Toplam metin uzunluğu (karakter)",
    "aciklama_uzunluk": "Açıklama uzunluğu (karakter)",
    "buyuk_harf_orani": "Büyük harf oranı",
    "unlem_sayisi": "Ünlem sayısı",
    "email_var": "E-posta etiketi var mı",
    "url_var": "Bağlantı etiketi var mı",
    "telefon_var": "Telefon etiketi var mı",
    "supheli_ifade_sayisi": "Şüpheli ifade sayısı",
}

ALAN_ADLARI = {
    "title": "Başlık", "company_profile": "Şirket profili", "description": "İlan metni",
    "requirements": "Aranan nitelikler", "benefits": "Yan haklar", "salary_range": "Maaş aralığı",
    "location": "Konum", "employment_type": "Çalışma türü", "department": "Departman",
    "industry": "Sektör", "function": "İş fonksiyonu", "required_experience": "Deneyim düzeyi",
    "required_education": "Eğitim düzeyi", "has_company_logo": "Şirket logosu var",
    "telecommuting": "Uzaktan çalışma", "has_questions": "Başvuruda ek soru var",
}

EK_OZELLIK_ADLARI = {**{k + "_bos": f"{ALAN_ADLARI[k]} boş" for k in
                        ["company_profile", "salary_range", "benefits", "requirements", "department",
                         "employment_type", "required_experience", "required_education",
                         "industry", "function", "location"]},
                     "telecommuting": "Uzaktan çalışma", "has_company_logo": "Şirket logosu",
                     "has_questions": "Ek soru", **YAZI_ADLARI}
