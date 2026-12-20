# JobShield AI — Sahte İş İlanı Analizi

Yapay Zekâ dersi dönem projemizin sunum uygulaması. Bilgisayarda `localhost` üzerinde çalışan bir Streamlit uygulamasıdır.

**Final model:** LR (`lr_son`: TF-IDF kelimeleri + 14 form bilgisi + 8 yazı özelliği) ile DistilBERT v2 skorlarının ortalaması alınır. **Karar eşiği 0,30'dur.**
Uygulamada Gemini kullanılmıyor. Hibrit model ve savunma modelleri deney olarak kaldı; uygulamanın tahmin akışında yer almıyorlar.

| Ekran | İçerik |
|---|---|
| Canlı İlan Analizi | 3 hazır örnek, ilan formu, sonuç kartı, gerçek etiketi açma, 6 adımlı "Bu ilan nasıl analiz edildi?" |
| Projeyi Nasıl Yaptık? | Veri dağılımı (ham / temiz), bölme, bilgi grupları, validation karşılaştırması, final seçim, test, ek deneyler |
| Model Sonuçları | Test seti, eşik 0,30: precision, recall, F1 ve karmaşıklık matrisi |
| Model Nerede Yanıldı? | Final modelin validation kümesindeki hataları (14 kaçırılan, 29 yanlış alarm) ve ekip notları |

---

## Kurulum (Windows + VS Code)

### 1) Python 3.12'yi kurun
python.org → Downloads → Python 3.12.x. Kurulum ekranında **"Add python.exe to PATH"** kutusunu işaretleyin.
> scikit-learn **1.6.1** gerekiyor; modeller bu sürümle kaydedildi. Python 3.12 bu sürümle sorunsuz çalışır.

### 2) Klasörü yerleştirin
`JobShield.zip` dosyasını açın ve klasörü `C:\JobShield` olarak kaydedin.

### 3) BERT modelini kopyalayın (yaklaşık 270 MB, zip'te yok)
Drive'dan indirdiğiniz `bert_model` klasörünü **olduğu gibi** şu konuma kopyalayın:
```
C:\JobShield\modeller\bert_model\
    config.json
    model.safetensors
    tokenizer.json
    tokenizer_config.json
    training_args.bin
```
`modeller\model_dosyalari\` klasöründeki 4 joblib dosyası (tfidf, olcekleyici, lr_son, ek_bilgiler) zip'in içinde zaten var.

### 4) VS Code'da terminali açın
VS Code → **File > Open Folder…** → `C:\JobShield` → **Terminal > New Terminal**. Aşağıdaki komutları sırayla çalıştırın:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```
> "running scripts is disabled" hatası çıkarsa önce şunu çalıştırın, ardından aktivasyon komutunu tekrarlayın:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

Satırın başında `(.venv)` görünüyorsa devam edin:

```powershell
python -m pip install --upgrade pip
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```
Torch'u ayrı kurmanızın nedeni: normal kurulum GPU sürümünü indirir (birkaç GB). CPU sürümü sunum için yeterlidir.

### 5) Modeli notebook'la karşılaştırın
```powershell
python araclar\kontrol.py
```
Son satırda `Hepsi notebook'la uyumlu ✓` görmelisiniz. Bu betik 3 hazır örneği ve 03_arayuz'daki val 1336 ilanını puanlar, sonuçları notebook skorlarıyla karşılaştırır.

### 6) Uygulamayı başlatın
```powershell
streamlit run app.py
```
Tarayıcı kendiliğinden açılır. Açılmazsa adres çubuğuna `http://localhost:8501` yazın. Durdurmak için terminalde **Ctrl + C** tuşlarına basın.
Bir sonraki açılışta yalnızca `.venv\Scripts\Activate.ps1` ve `streamlit run app.py` komutlarını çalıştırmanız yeterli.

### Sorun çıkarsa
- **Sol menüde 🔴 DistilBERT modeli** görünüyorsa 3. adımdaki klasör yolunu kontrol edin. Model yüklenemezse bile hazır örnekler için **"Kayıtlı demo sonucunu göster"** düğmesi çalışır. Yeni girilen ilanlar için tahmin uydurulmaz.
- **`InconsistentVersionWarning` / joblib hatası** alırsanız scikit-learn sürümü 1.6.1 değildir. `pip install scikit-learn==1.6.1` komutuyla düzeltebilirsiniz.
- İlk açılışta model 10–30 saniyede yüklenir. Sunumdan önce uygulamayı bir kez açıp bir örnek analiz edin.

---

## 3 dakikalık sunum akışı

| # | Süre | Ekran / tıklama | Söyleyeceğimiz |
|---|---|---|---|
| 1 | 0:00–0:30 | **Projeyi Nasıl Yaptık?** → 1. bölümdeki grafik | "17.880 ilanın yalnızca 866'sı sahte. Metni aynı olan 1.814 ilanı sildik. Sahteler o kadar az ki her şeye 'gerçek' diyen bir model bile %95 doğruluk alır; bu yüzden sahte sınıfına bakan ölçüler kullandık." |
| 2 | 0:30–1:05 | **Canlı İlan Analizi** → **Örnek ilan 1** → *önce sınıfa sorun:* "Sizce sahte mi?" → **İlanı analiz et** | "Final modelimiz lojistik regresyon ile DistilBERT'in ortalaması. Skor 0,85, eşiğimiz 0,30; bu yüzden sahte ilan şüphesi diyor. Bu skor bir yüzde değil, bir sıralama puanı." |
| 3 | 1:05–1:20 | **Gerçek etiketi göster** | "Bu ilan test kümesinden; model onu eğitimde görmedi. Gerçekten sahteymiş." |
| 4 | 1:20–1:55 | **④ Kelimeler + LR** → ardından **⑥ Ortalama ve eşik** | "LR'yi en çok 'earn', 'work home', 'free join' kelimeleri ve boş şirket profili yukarı çekti. Bu katkılar LR için kesin hesaplanıyor; BERT'in neye baktığını göstermiyoruz. Ortalama 0,85, eşik 0,30'un üstünde." |
| 5 | 1:55–2:20 | (İsterseniz) **Örnek ilan 3** → analiz → etiket | "Bu, kaçırdığımız bir sahte ilan: kurumsal, teknik bir dille yazılmış ve skoru 0,13." |
| 6 | 2:20–2:40 | **Model Sonuçları** | "Testte 107 sahtenin 89'unu yakaladık (recall 0,832). 'Sahte' dediğimiz ilanların %73'ü gerçekten sahteydi. 33 yanlış alarmımız var." |
| 7 | 2:40–3:00 | **Model Nerede Yanıldı?** → açılışta seçili olan *(Work from Home) $20/hr* | "Hataları tek tek okuyup not aldık. Bu ilan açıkça dolandırıcılık dili kullanıyor ama skor düşük kalmış. Kaçırılanların çoğu profesyonel, gerçek ilan gibi yazılmış." |

İpucu: Sayfa değiştirdiğinizde seçili örnek ve son analiz korunur. Yeni bir örnek seçtiğinizde eski sonuç temizlenir.

---

## Dosyalar

```
JobShield\
  app.py                       ← uygulama (menü + sayfa yönetimi)
  jobshield\model.py           ← notebook'taki özellik fonksiyonları + LR/BERT puanlama (birebir kopya)
  jobshield\proje_bilgisi.py   ← notebook çıktısından alınan sabit sayılar (kaynak hücreleriyle)
  jobshield\ekranlar\          ← 4 ekran
  veri\ornekler.json           ← 3 hazır örnek (test kümesi) + kayıtlı skorları
  veri\hatalar.json            ← final modelin validation hataları + notlar (Excel + araclar\ek_notlar.py)
  veri\ozet_hesaplanan.json    ← veri dağılımı ve test metrikleri
  araclar\veri_hazirla.py      ← veri\*.json dosyalarını proje klasöründen yeniden üretir
  araclar\kontrol.py           ← uygulama ile notebook skorlarını karşılaştırır
  modeller\model_dosyalari\    ← tfidf, olcekleyici, lr_son, ek_bilgiler (joblib)
  modeller\bert_model\         ← DistilBERT v2 (siz kopyalayacaksınız)
```

`veri\*.json` dosyalarını yeniden üretmek isterseniz şu komutu kullanın: `python araclar\veri_hazirla.py "C:\...\proje"`. Bu komut proje klasöründeki fake_job_postings.csv, val.csv, test.csv, bert_*_skor.npy ve hata_analizi\*.xlsx dosyalarını kullanır.

## Doğruluk notları
- Hazır örnekler test kümesinden, eşik 0,30'a göre seçildi: Örnek 1 yakalanan sahte (test 1248), Örnek 2 doğru tanınan gerçek (test 497), Örnek 3 kaçırılan sahte (test 2211).
- Hazır örnekler düzenlenmeden analiz edilirse metne hiç dokunulmaz ve skor notebook'la birebir aynı çıkar. Düzenlenmiş örneklerde ve yeni ilanlarda e-posta, telefon ve bağlantılar 03_arayuz'daki gibi `#EMAIL_`, `#PHONE_`, `#URL_` etiketlerine çevrilir. Bu girişler için gerçek etiket gösterilmez.
- Kelime katkıları = LR katsayısı × o ilandaki TF-IDF değeri. Doğrusal modelde bu hesap kesindir. BERT için kelime düzeyinde açıklama gösterilmez.
- Model yalnızca İngilizce ilanlarla eğitildi. İngilizce olmayan bir metin girilirse uygulama uyarı verir.
