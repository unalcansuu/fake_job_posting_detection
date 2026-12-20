"""Uygulamanın modeli notebook'la aynı sonucu veriyor mu? (python araclar\\kontrol.py)

1) Hazır 3 örneği canlı puanlar, notebook'taki kayıtlı skorlarla karşılaştırır.
2) 03_arayuz.ipynb'nin kontrol hücresindeki iki val ilanını (1029, 1336) aynı alanlarla
   puanlar. Notebook çıktısı: 1029 → LR 1.000 BERT 1.000 Topluluk 1.000 | 1336 → LR 0.977 BERT 0.002 Topluluk 0.490
"""
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))
from jobshield.model import JobShieldModel  # noqa: E402

m = JobShieldModel()
if not m.hazir:
    sys.exit(f"Model hazır değil.\nLR: {m.lr_hata}\nBERT: {m.bert_hata}")

ornekler = json.load(open(KOK / "veri" / "ornekler.json", encoding="utf-8"))
hatalar = json.load(open(KOK / "veri" / "hatalar.json", encoding="utf-8"))
sorun = 0
print("Hazır örnekler (canlı ↔ notebook):")
for o in ornekler:
    s = m.analiz_et(o["alanlar"], anonim=False)
    k = o["kayitli"]
    fark = max(abs(s.lr - k["lr"]), abs(s.bert - k["bert"]))
    tamam = fark < 0.005 and s.karar_sahte == (k["skor"] >= k["esik"])
    sorun += not tamam
    print(f"  {o['ad']}: LR {s.lr:.3f}/{k['lr']:.3f}  BERT {s.bert:.3f}/{k['bert']:.3f}  "
          f"skor {s.skor:.3f}/{k['skor']:.3f}  etiket={'SAHTE' if o['etiket'] else 'gerçek'}  {'✓' if tamam else '✗'}")

beklenen = {1336: (0.977, 0.002, 0.490)}
for r in hatalar["yanlis_alarm"]:
    if r["sira"] in beklenen:
        s = m.analiz_et(r["alanlar"], anonim=False)
        lr, br, top = beklenen[r["sira"]]
        tamam = abs(s.lr - lr) < 0.001 and abs(s.bert - br) < 0.001 and abs(s.skor - top) < 0.001
        sorun += not tamam
        print(f"Val 1336 (03_arayuz çıktısı): LR {s.lr:.3f}/{lr}  BERT {s.bert:.3f}/{br}  "
              f"Topluluk {s.skor:.3f}/{top}  {'✓' if tamam else '✗'}")
print("\nSONUÇ:", "Hepsi notebook'la uyumlu ✓" if sorun == 0 else f"{sorun} uyumsuzluk ✗")
