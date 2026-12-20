"""Final modelin validation hatalarından ekip notu olmayan 20 ilan için yazılan gözlem notları.
(Excel'deki 23 not ekibin hücre 31 hata analizinden gelir.) Değiştirmek için metni düzenleyip
araclar/veri_hazirla.py'yi yeniden çalıştırın."""
EK_NOTLAR = {
    # --- Kaçırılan sahte ilanlar ---
    379:  ("Genel satış ilanı", "Haftalık yüksek kazanç vaadi, komisyonlu satış"),
    964:  ("Profesyonel, gerçek ilan gibi yazılmış", "Ayrıntılı tıbbi görevler, evden çalışma vaadi"),
    1087: ("Profesyonel, gerçek ilan gibi yazılmış", "Şirket geçmişi anlatılmış, ücret başlıkta"),
    1532: ("Açık dolandırıcılık dili, yine kaçırıldı", "Kısa ve yazım hatalı, günlük ödeme vaadi"),
    1587: ("Profesyonel, gerçek ilan gibi yazılmış", "Köklü mağaza zinciri gibi kurumsal metin"),
    # --- Yanlış alarmlar ---
    145:  ("İşveren bilgisi eksik / kısa, genel ilan", "Yalnızca nitelik listesi, şirket profili boş"),
    522:  ("İşveren bilgisi eksik / kısa, genel ilan", "Kısa ilan, şirket adı yok"),
    556:  ("İşveren bilgisi eksik / kısa, genel ilan", "Profil boş, dağınık ve bağlantılı metin"),
    650:  ("Sahte ilanlara benzeyen dil", "Haftalık ücret, deneyimsiz iş, e-postayla CV"),
    713:  ("İşveren bilgisi eksik / kısa, genel ilan", "Otel adı metinde, şirket profili boş"),
    1260: ("Aracı (işe alım) firma ilanı", "Tavsiye primi ve \"ekstra nakit\" dili"),
    1306: ("Aracı (işe alım) firma ilanı", "Aracı firma, başka şirket adına ilan"),
    1379: ("Aracı (işe alım) firma ilanı", "Diğer ilanla aynı şablon, tavsiye primi"),
    1448: ("İşveren bilgisi eksik / kısa, genel ilan", "Ücret başlıkta, şirket adı yok"),
    1491: ("Aracı (işe alım) firma ilanı", "Şablon ilan, her kelime büyük harfle"),
    1515: ("Sahte ilanlara benzeyen dil", "Acele çağrısı (ASAP), geçici iş"),
    1782: ("İşveren bilgisi eksik / kısa, genel ilan", "Gayriresmî dil, ücret ve konum yok"),
    1867: ("İşveren bilgisi eksik / kısa, genel ilan", "Teknik ilan, şirket adı yok"),
    2016: ("İşveren bilgisi eksik / kısa, genel ilan", "Şirket adı metinde, profil boş"),
    2099: ("İşveren bilgisi eksik / kısa, genel ilan", "Tek cümlelik açıklama, şirket adı yok"),
}
