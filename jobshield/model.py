"""JobShield AI – final modelin (LR + DistilBERT, eşik 0,3) yerel çalıştırılması.

Özellik fonksiyonları ana notebook'taki (proje.ipynb) ve 03_arayuz.ipynb'deki
fonksiyonların birebir kopyasıdır. Değiştirmeyin: değişirse skorlar notebook'la
aynı çıkmaz.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, hstack

KOK = Path(__file__).resolve().parent.parent
MODEL_KLASORU = KOK / "modeller" / "model_dosyalari"
BERT_KLASORU = KOK / "modeller" / "bert_model"

# ---------------------------------------------------------------------------
# Notebook'taki özellik fonksiyonları (proje.ipynb hücre 17, 21, 27, 29)
# ---------------------------------------------------------------------------
metin_sutunlari = ["title", "company_profile", "description", "requirements", "benefits"]


def metni_birlestir(df):
    return df[metin_sutunlari].fillna("").agg(" ".join, axis=1)


bos_kontrol = ["company_profile", "salary_range", "benefits", "requirements", "department",
               "employment_type", "required_experience", "required_education",
               "industry", "function", "location"]


def meta_ozellikler(df):
    m = pd.DataFrame(index=df.index)
    for s in bos_kontrol:
        m[s + "_bos"] = df[s].isnull().astype(int)
    m["telecommuting"] = df["telecommuting"]
    m["has_company_logo"] = df["has_company_logo"]
    m["has_questions"] = df["has_questions"]
    return m


supheli_ifadeler = ["work from home", "home based", "no experience", "data entry",
                    "earn", "per week", "weekly pay", "cash", "immediate start",
                    "apply now", "easy money", "bank account", "paypal", "wire transfer",
                    "investment", "unlimited income", "limited positions"]


def metin_istatistikleri(df):
    metin = metni_birlestir(df)
    kucuk = metin.str.lower()
    s = pd.DataFrame(index=df.index)
    s["metin_uzunluk"] = metin.str.len()
    s["aciklama_uzunluk"] = df["description"].fillna("").str.len()
    s["buyuk_harf_orani"] = metin.str.count(r"[A-Z]") / (metin.str.len() + 1)
    s["unlem_sayisi"] = metin.str.count("!")
    s["email_var"] = metin.str.contains("#EMAIL_", regex=False).astype(int)
    s["url_var"] = metin.str.contains("#URL_", regex=False).astype(int)
    s["telefon_var"] = metin.str.contains("#PHONE_", regex=False).astype(int)
    s["supheli_ifade_sayisi"] = sum(kucuk.str.count(r"\b" + re.escape(k) + r"\b") for k in supheli_ifadeler)
    return s


def istatistik_hazirla(S):
    S = S.copy()
    for k in ["metin_uzunluk", "aciklama_uzunluk", "unlem_sayisi", "supheli_ifade_sayisi"]:
        S[k] = np.log1p(S[k])
    return S


# ---------------------------------------------------------------------------
# Kullanıcı girdisi (03_arayuz.ipynb hücre 2: anonimlestir + ilan_olustur)
# ---------------------------------------------------------------------------
def anonimlestir(metin):
    metin = re.sub(r"[\w\.\-+]+@[\w\-]+\.[\w\.\-]+", "#EMAIL_kullanici#", metin)
    metin = re.sub(r"(https?://\S+|www\.\S+)", "#URL_baglanti#", metin)
    metin = re.sub(r"(?:\+?\d{1,3}[\s\-.]?)?\(?\d{3}\)?[\s\-.]?\d{3}[\s\-.]?\d{4}\b", "#PHONE_numara#", metin)
    metin = re.sub(r"\b0?5\d{2}[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}\b", "#PHONE_numara#", metin)
    return metin


METIN_ALANLARI = ["title", "company_profile", "description", "requirements", "benefits"]
KISA_ALANLAR = ["salary_range", "location", "employment_type", "department", "industry",
                "function", "required_experience", "required_education"]
ONAY_ALANLARI = ["has_company_logo", "telecommuting", "has_questions"]
TUM_ALANLAR = METIN_ALANLARI + KISA_ALANLAR + ONAY_ALANLARI


def ilan_olustur(alanlar: dict, anonim: bool = True) -> pd.DataFrame:
    """Boş metin → NaN (notebook'taki 'boş alan' kuralı); onay kutuları → 0/1.

    anonim=True: metin alanlarındaki e-posta/telefon/bağlantılar, veri setindeki
    gibi #EMAIL_/#PHONE_/#URL_ etiketlerine çevrilir (03_arayuz ile aynı).
    Veri setinden düzenlenmeden gelen örneklerde zaten etiketli olduğu için
    anonim=False kullanılır; böylece skor notebook'la birebir aynı kalır.
    """
    def temiz(x, anonimlestirilsin):
        x = "" if x is None else str(x)
        if x.strip() == "":
            return np.nan
        if not anonim:          # veri setinden gelen ilan: metne dokunma (notebook'la birebir)
            return x
        x = x.strip()           # kullanıcı girdisi: 03_arayuz'daki gibi kırp
        return anonimlestir(x) if anonimlestirilsin else x

    satir = {}
    for a in METIN_ALANLARI:
        satir[a] = temiz(alanlar.get(a), anonim)
    for a in KISA_ALANLAR:
        satir[a] = temiz(alanlar.get(a), False)
    for a in ONAY_ALANLARI:
        satir[a] = int(bool(alanlar.get(a)))
    return pd.DataFrame([satir])


# ---------------------------------------------------------------------------
# Model paketi
# ---------------------------------------------------------------------------
class ModelHatasi(Exception):
    pass


@dataclass
class AnalizSonucu:
    lr: float
    bert: float
    skor: float
    esik: float
    bantlar: tuple
    karar_sahte: bool
    birlesik_metin: str
    bos_alanlar: list
    form: dict
    yazi_ham: dict
    yazi_islenmis: dict
    token_sayisi: int
    token_kesildi: bool
    lr_kesisim: float
    lr_logit: float
    kelime_katkilari: list = field(default_factory=list)   # (terim, katkı)
    ek_katkilar: list = field(default_factory=list)        # (özellik adı, katkı)
    anonim_degisim: int = 0

    @property
    def bant(self):
        a, b = self.bantlar
        return "DÜŞÜK" if self.skor < a else ("ŞÜPHELİ" if self.skor < b else "YÜKSEK")


class JobShieldModel:
    """LR (lr_son) + DistilBERT v2 ortalaması, eşik 0,3."""

    def __init__(self, model_klasoru: Path = MODEL_KLASORU, bert_klasoru: Path = BERT_KLASORU,
                 bert_yukle: bool = True):
        self.lr_hazir = False
        self.bert_hazir = False
        self.lr_hata = None
        self.bert_hata = None
        try:
            self.tfidf = joblib.load(model_klasoru / "tfidf.joblib")
            self.olcekleyici = joblib.load(model_klasoru / "olcekleyici.joblib")
            self.lr_son = joblib.load(model_klasoru / "lr_son.joblib")
            self.ek = joblib.load(model_klasoru / "ek_bilgiler.joblib")
            self.katsayi = self.lr_son.coef_[0]
            self.kesisim = float(self.lr_son.intercept_[0])
            self.isimler = list(self.ek["isimler_lr"])
            self.n_kelime = len(self.tfidf.vocabulary_)
            self.esik = float(self.ek["esik"])
            self.bantlar = tuple(self.ek["bantlar"])
            self.lr_hazir = True
        except Exception as h:  # dosya yok / sürüm uyuşmazlığı
            self.lr_hata = f"{type(h).__name__}: {h}"
        if bert_yukle:
            try:
                import torch  # noqa: F401
                from transformers import AutoModelForSequenceClassification, AutoTokenizer
                if (bert_klasoru / "model.safetensors").exists():
                    model_source = str(bert_klasoru)
                else:
                    model_source = "ccansunl/jobshield-distilbert"

                self.bert_tok = AutoTokenizer.from_pretrained(model_source)
                self.bert = AutoModelForSequenceClassification.from_pretrained(model_source).eval()
                self.bert_hazir = True
            except Exception as h:
                self.bert_hata = f"{type(h).__name__}: {h}"

    @property
    def hazir(self):
        return self.lr_hazir and self.bert_hazir

    # --- notebook'taki puanlama (03_arayuz hücre 1) ---
    def ozellik_tablosu(self, df):
        metin = metni_birlestir(df)
        blok = pd.concat([meta_ozellikler(df), istatistik_hazirla(metin_istatistikleri(df))], axis=1)
        return hstack([self.tfidf.transform(metin),
                       csr_matrix(self.olcekleyici.transform(blok) * self.ek["carpan"])]).tocsr()

    def lr_olasilik(self, df):
        return self.lr_son.predict_proba(self.ozellik_tablosu(df))[:, 1]

    def bert_olasilik(self, df):
        import torch
        kod = self.bert_tok(metni_birlestir(df).tolist(), truncation=True, max_length=256,
                            padding=True, return_tensors="pt")
        with torch.no_grad():
            return torch.softmax(self.bert(**kod).logits, dim=1)[:, 1].numpy()

    def lr_katkilari(self, alanlar: dict, anonim: bool = False):
        """Yalnızca LR ile: (terim/özellik adı, katkı) listesi. katkı = katsayı × değer."""
        df = ilan_olustur(alanlar, anonim=anonim)
        satir = self.ozellik_tablosu(df).tocsr()
        return [(self.isimler[j], float(self.katsayi[j] * x), bool(j < self.n_kelime))
                for j, x in zip(satir.indices, satir.data)]

    # --- tek ilan analizi + aşama çıktıları ---
    def analiz_et(self, alanlar: dict, anonim: bool = True) -> AnalizSonucu:
        if not self.hazir:
            raise ModelHatasi(self.lr_hata or self.bert_hata or "Model yüklenemedi")
        df = ilan_olustur(alanlar, anonim=anonim)
        anonim_degisim = 0
        if anonim:
            for a in METIN_ALANLARI:
                ham = ("" if alanlar.get(a) is None else str(alanlar.get(a))).strip()
                yeni = df.at[0, a]
                if ham and isinstance(yeni, str):
                    anonim_degisim += sum(yeni.count(t) for t in ("#EMAIL_kullanici#", "#URL_baglanti#", "#PHONE_numara#"))
        X = self.ozellik_tablosu(df)
        lr = float(self.lr_son.predict_proba(X)[:, 1][0])
        br = float(self.bert_olasilik(df)[0])
        skor = (lr + br) / 2

        birlesik = metni_birlestir(df).iloc[0]
        meta = meta_ozellikler(df).iloc[0]
        yazi = metin_istatistikleri(df).iloc[0]
        yazi_i = istatistik_hazirla(metin_istatistikleri(df)).iloc[0]
        tum_token = len(self.bert_tok(birlesik, truncation=False)["input_ids"])

        # LR katkıları: logit = kesişim + Σ katsayı × değer (doğrusal modelde kesin ayrışım)
        satir = X.tocsr()
        katkilar = {}
        for j, x in zip(satir.indices, satir.data):
            katkilar[j] = self.katsayi[j] * x
        kelime = [(self.isimler[j], float(k)) for j, k in katkilar.items() if j < self.n_kelime]
        ek = [(self.isimler[j], float(k)) for j, k in katkilar.items() if j >= self.n_kelime]
        logit = self.kesisim + sum(katkilar.values())

        return AnalizSonucu(
            lr=lr, bert=br, skor=skor, esik=self.esik, bantlar=self.bantlar,
            karar_sahte=skor >= self.esik, birlesik_metin=birlesik,
            bos_alanlar=[s for s in bos_kontrol if meta[s + "_bos"] == 1],
            form={k: int(v) for k, v in meta.items()},
            yazi_ham={k: float(v) for k, v in yazi.items()},
            yazi_islenmis={k: float(v) for k, v in yazi_i.items()},
            token_sayisi=tum_token, token_kesildi=tum_token > 256,
            lr_kesisim=self.kesisim, lr_logit=float(logit),
            kelime_katkilari=sorted(kelime, key=lambda t: -t[1]),
            ek_katkilar=sorted(ek, key=lambda t: -t[1]),
            anonim_degisim=anonim_degisim,
        )


# ---------------------------------------------------------------------------
# Yardımcılar
# ---------------------------------------------------------------------------
_EN_KELIMELER = {"the", "and", "to", "of", "a", "in", "for", "with", "you", "is", "our", "we", "are",
                 "on", "be", "will", "your", "as", "an", "or", "at", "this", "work", "experience"}


def ingilizce_mi(metin: str) -> bool:
    """Kaba kontrol: sık İngilizce kelimelerin oranı. Model yalnızca İngilizce ilanlarla eğitildi."""
    kelimeler = re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü]+", metin.lower())
    if len(kelimeler) < 15:
        return True
    oran = sum(k in _EN_KELIMELER for k in kelimeler) / len(kelimeler)
    turkce_harf = len(re.findall(r"[çğıöşü]", metin.lower()))
    return oran >= 0.06 and turkce_harf < 5
