"""Sunum verilerini (veri/*.json) projenin kendi dosyalarından üretir.

Kullanım (Windows, JobShield klasöründe):
    python araclar\\veri_hazirla.py "C:\\...\\proje"

proje klasöründe şunlar olmalı: fake_job_postings.csv, val.csv, test.csv,
bert_val_skor.npy, bert_test_skor.npy, hata_analizi\\*.xlsx
Not: Uygulama, teslim edilen veri/*.json dosyalarıyla çalışır; bu betiği yalnızca
sayıları yeniden üretmek/kontrol etmek isterseniz çalıştırın.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (average_precision_score, confusion_matrix, f1_score,
                             precision_score, recall_score)

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))
sys.path.insert(0, str(KOK / "araclar"))
from jobshield.model import JobShieldModel, TUM_ALANLAR, metin_sutunlari  # noqa: E402

proje = Path(sys.argv[1])
veri = KOK / "veri"
veri.mkdir(exist_ok=True)

m = JobShieldModel(bert_yukle=False)
assert m.lr_hazir, m.lr_hata

ham = pd.read_csv(proje / "fake_job_postings.csv")
val = pd.read_csv(proje / "val.csv")
test = pd.read_csv(proje / "test.csv")
lr_val = m.lr_olasilik(val)
lr_test = m.lr_olasilik(test)
bert_val = np.load(proje / "bert_val_skor.npy")
bert_test = np.load(proje / "bert_test_skor.npy")
ens_val = (lr_val + bert_val) / 2
ens_test = (lr_test + bert_test) / 2
ESIK = m.esik


def alanlar(r):
    d = {}
    for a in TUM_ALANLAR:
        v = r[a]
        if a in ("has_company_logo", "telecommuting", "has_questions"):
            d[a] = bool(int(v))
        else:
            d[a] = "" if pd.isna(v) else str(v)
    return d


# ---------- 1) Hazır örnekler (test kümesi, eşik 0,3) ----------
# Örnek 1: yakalanan sahte · Örnek 2: doğru tanınan gerçek · Örnek 3: kaçırılan sahte
secim = [("Örnek ilan 1", 1248, "Yakalanan sahte ilan"),
         ("Örnek ilan 2", 497, "Doğru tanınan gerçek ilan"),
         ("Örnek ilan 3", 2211, "Kaçırılan sahte ilan")]
ornekler = []
for ad, i, durum in secim:
    r = test.loc[i]
    tahmin = bool(ens_test[i] >= ESIK)
    etiket = int(r["fraudulent"])
    assert durum.startswith("Yakalanan") == (etiket == 1 and tahmin) or durum.startswith("Doğru") == (etiket == 0 and not tahmin) or durum.startswith("Kaçırılan") == (etiket == 1 and not tahmin)
    ornekler.append({"ad": ad, "kume": "test", "sira": int(i), "durum": durum, "etiket": etiket,
                     "alanlar": alanlar(r),
                     "kayitli": {"lr": float(lr_test[i]), "bert": float(bert_test[i]),
                                 "skor": float(ens_test[i]), "esik": ESIK,
                                 "kaynak": "lr_son (model_dosyalari) + bert_test_skor.npy"}})
json.dump(ornekler, open(veri / "ornekler.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- 2) Final modelin hataları (validation, eşik 0,3) + ekip notları ----------
# Notlar: hata_analizi/*.xlsx (LR-3 hata analizinde yazıldı) + araclar/ek_notlar.py (kalan ilanlar)
from ek_notlar import EK_NOTLAR  # noqa: E402


def norm(s):
    return re.sub(r"\s+", "", str(s))[:60]


excel_not = {}
for dosya in ["hata_kacirilan_notlu.xlsx", "hata_yanlis_alarm_notlu.xlsx"]:
    e = pd.read_excel(proje / "hata_analizi" / dosya)
    kullanilan = set()
    for _, r in e.iterrows():
        aday = val[val["title"].map(norm) == norm(r["title"])]
        if len(aday) > 1:
            aday = aday[aday["description"].map(norm) == norm(r["description"])]
        aday = [i for i in aday.index if i not in kullanilan]
        # Aynı metinli iki "Retail Associate" ilanı: LR-3 skoruyla doğrulandı (0,656 → 2308, 0,631 → 1878)
        elle = {("Retail Associate", 0.656): 2308, ("Retail Associate", 0.631): 1878}
        i = elle.get((str(r["title"]).strip(), round(float(r["skor"]), 3)), aday[0])
        kullanilan.add(i)
        excel_not[i] = (str(r["Kategori"]), str(r["Neden yanıldı?"]))

y_val = val["fraudulent"].values
hatalar = {}
for tur, maske in [("kacirilan", (y_val == 1) & (ens_val < ESIK)),
                   ("yanlis_alarm", (y_val == 0) & (ens_val >= ESIK))]:
    kayitlar = []
    for i in np.where(maske)[0]:
        kategori, notu = excel_not.get(i) or EK_NOTLAR[i]
        v = val.loc[i]
        kayitlar.append({
            "sira": int(i), "title": str(v["title"]),
            "kesit": str(v["description"])[:420] if not pd.isna(v["description"]) else "",
            "tam_metin": str(v["description"]) if not pd.isna(v["description"]) else "",
            "etiket": int(v["fraudulent"]), "not": notu, "kategori": kategori,
            "lr_katki": [(ad, k, kelime) for ad, k, kelime in
                         sorted(m.lr_katkilari(alanlar(v)), key=lambda t: -abs(t[1]))[:6]],
            "final": {"lr": float(lr_val[i]), "bert": float(bert_val[i]), "skor": float(ens_val[i])},
            "alanlar": alanlar(v)})
    # kaçırılan: en düşük skordan; yanlış alarm: en yüksek skordan başla
    kayitlar.sort(key=lambda k: k["final"]["skor"], reverse=(tur == "yanlis_alarm"))
    hatalar[tur] = kayitlar
json.dump(hatalar, open(veri / "hatalar.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Hatalar:", {k: len(v) for k, v in hatalar.items()},
      "| Excel notu kullanılan:", sum(k["sira"] in excel_not for t in hatalar.values() for k in t))

# ---------- 3) Özet sayılar ----------
temiz = ham.drop_duplicates(subset=metin_sutunlari, keep="first")
y = test["fraudulent"].values
t = (ens_test >= ESIK).astype(int)
tn, fp, fn, tp = confusion_matrix(y, t).ravel()
ozet = {
    "veri": {"ham": {"toplam": len(ham), "sahte": int(ham.fraudulent.sum())},
             "temiz": {"toplam": len(temiz), "sahte": int(temiz.fraudulent.sum())},
             "silinen_tekrar": len(ham) - len(temiz),
             "bolme": {"train": [11246, 503], "val": [len(val), int(val.fraudulent.sum())],
                       "test": [len(test), int(test.fraudulent.sum())]}},
    "test": {"esik": ESIK, "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
             "precision": precision_score(y, t), "recall": recall_score(y, t), "f1": f1_score(y, t),
             "accuracy": float((t == y).mean()),
             "pr_auc": average_precision_score(y, ens_test),
             "pr_auc_lr": average_precision_score(y, lr_test), "pr_auc_bert": average_precision_score(y, bert_test)},
    "val": {"pr_auc": average_precision_score(val.fraudulent, ens_val)},
}
json.dump(ozet, open(veri / "ozet_hesaplanan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
print(json.dumps(ozet, ensure_ascii=False, indent=1, default=float))
