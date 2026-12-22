# ClaimSearch V8 — Doğal Dil İşleme Dönem Projesi

**Halil İbrahim Şahin** · Afyon Kocatepe Üniversitesi · Danışman: Özkan Aslan

## Teslim dosyaları

| Dosya | İçerik |
|---|---|
| [01 — ClaimSearch V8 Proje ZIP](01_ClaimSearch_V8_Proje.zip) | Güncel proje kodları, veri seti, model kurulum aracı ve test dosyaları |
| [02 — Proje sonuç raporu (PDF)](02_ClaimSearch_V8_Sonuc_Raporu.pdf) | Akademik rapor, ekran görüntüleri, deney ve test sonuçları |
| 03 — Çalıştırma talimatı | Bu sayfa |
| [04 — Açık proje dosyaları](04_ClaimSearch_V8_Kaynak_Kod/) | ZIP'in klasör halinde incelenebilir sürümü |
| [05 — Kurulum kılavuzu](05_KURULUM.md) | Windows'ta sıfırdan kurulum ve sonraki açılışlar |

## Projeyi çalıştırma (Windows)

1. Proje ZIP dosyasını indirip bir klasöre çıkart.
2. Python 3.11 yüklü olsun. Çıkarılan klasörde (run.py ile aynı yerde) adres çubuğuna `cmd` yaz, Enter'a bas.
3. Aşağıdaki komutları sırayla çalıştır:

```cmd
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe download_models.py
.venv\Scripts\python.exe run.py
```

4. Tarayıcıda **http://127.0.0.1:8000** adresini aç.

**Not:** İlk kurulumda internet ve yeterli disk alanı (en az 8 GB önerilir) gerekir. Model ağırlıkları ZIP içinde değildir; indirme aracı resmî kaynaklardan sabit model sürümlerini indirir. Daha önce çalışan ClaimSearch V4–V8 kurulumundaki tamamlanmış `models` klasörünü kopyalayarak model indirme adımını atlayabilirsin. NLLB ticari olmayan kullanım lisansına tabidir. Yeni indirme yönteminin tam ağ kurulumu henüz doğrulanmamıştır; orijinal model paketiyle V8'in tamamı Linux/CPU üzerinde sınanmıştır.

Uygulamada sorgu dilini, BM25 / MiniLM / Akıllı Arama yöntemini ve sonuç sayısını seçip bir bilimsel iddia yazabilirsin. Site ve internet sonuçları ayrı gösterilir. Bu sistem ilgili makaleleri getirir, bilimsel doğruluğa karar vermez.
