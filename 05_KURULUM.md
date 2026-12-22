# ClaimSearch V8 — Kurulum Kılavuzu (Windows)

Bu kılavuz ClaimSearch'in **en güncel V8 sürümünü** sıfırdan çalıştırmak içindir.

## 1. Gerekli programı kur

Bilgisayarda Python 3.11 yüklü olmalıdır. [Python indirme sayfası](https://www.python.org/downloads/).

Python kurulum ekranında **Add Python to PATH** seçeneğini işaretle. Kurulumu tamamladıktan sonra CMD'de kontrol et:

```cmd
py -3.11 --version
```

İlk kurulum için internet bağlantısı ve en az 8 GB boş disk alanı önerilir.

## 2. Projeyi indir ve çıkart

1. [ClaimSearch V8 proje ZIP'ini aç](01_ClaimSearch_V8_Proje.zip) ve GitHub'daki indirme düğmesine bas.
2. ZIP dosyasına sağ tıklayıp **Tümünü ayıkla** seçeneğini kullan.
3. Ayıklanan klasörü aç. İçinde `run.py` ve `requirements.txt` bulunmalıdır.
4. Dosya Gezgini'nin üstündeki adres çubuğuna `cmd` yaz ve Enter'a bas.

## 3. Kütüphaneleri yükle

CMD'ye sırayla şu iki komutu yaz:

```cmd
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

İndirme bitene kadar bekle.

## 4. Model dosyalarını indir

```cmd
.venv\Scripts\python.exe download_models.py
.venv\Scripts\python.exe download_models.py --check
```

Bu adım MiniLM ve NLLB modellerini resmî kaynaklardan indirir. Ağırlıklar büyük olduğu için ilk kurulum zaman alabilir. Modeller yerelde saklanır. NLLB ticari olmayan kullanım lisansına tabidir.

Daha önce çalışan ClaimSearch kurulumunun eksiksiz `models` klasörü varsa onu yeni klasöre kopyalayabilir ve indirme adımını atlayabilirsin. Orijinal model paketiyle tam V8 testleri yapılmıştır; yeni ağdan indirme yolunun uçtan uca kurulumu henüz ayrıca doğrulanmamıştır.

## 5. Projeyi başlat

```cmd
.venv\Scripts\python.exe run.py
```

Terminal açık kalsın. Tarayıcıda aşağıdaki adresi aç:

**http://127.0.0.1:8000**

## 6. Kullanım

Sorgu dilini ve arama yöntemini seç, örneğin **D vitamini kalsiyum emilimini artırır.** yaz ve Ara düğmesine bas. İlgili makaleler Site ve İnternet sekmelerinde gösterilir.

## 7. Sonraki açılışlar

Her seferinde kurulum yapmana gerek yok. Proje klasöründe CMD'yi açıp yalnızca:

```cmd
.venv\Scripts\python.exe run.py
```

Sunucuyu kapatmak için terminalde Ctrl+C tuşlarına bas.

