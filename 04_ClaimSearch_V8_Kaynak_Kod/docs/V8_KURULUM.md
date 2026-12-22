# ClaimSearch V8 — kurulum ve teslim

## Mevcut V4/V5/V6/V7 projenizi güncelleyin
1. Sunucuyu Ctrl+C ile kapatın. Proje klasörünüzü yedekleyin.
2. ClaimSearch_V8_Guncelleme.zip dosyasını mevcut run.py'nin bulunduğu klasöre çıkarın. Eşleşen dosyaları değiştirin.
3. .venv, models, artifacts, data ve mevcut hesap veritabanını koruyun. V8 V7 hesaplarını veya ayarlarını yeniden sıfırlamaz.
4. CMD'de `.venv\Scripts\python.exe run.py` çalıştırın.
5. http://127.0.0.1:8000 adresini açın, Ctrl+F5 ile yenileyin.

Yeni model ağırlığı veya bağımlılık gerekmez; V4 model paketleri kullanılır.

## Sıfırdan kurulum
1. ClaimSearch_V4_Paket_1.zip'i çıkarın.
2. Paket_2 ve Paket_3 dosyalarını run.py ile aynı klasöre koyun (ZIP olarak).
3. V8 güncellemesini ilk paketin oluşturduğu proje klasörüne uygulayın.
4. Windows CMD:
```cmd
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe run.py
```
İlk açılış yerel model parçalarını doğrulayıp birleştirir; model internetten indirilmez. Kurulum için Python paketlerinin indirilmesi gerekebilir.

## GitHub/UES
ClaimSearch_V8_GitHub_Teslim.zip kaynak kodu, sabit veri seti, gömme dizini, testler ve akademik deney çıktıları içeren temiz kaynak arşividir. Model ağırlıkları, hesap/önbellek veritabanları, gizli anahtarlar ve sanal ortam dahil değildir. Yerel çalıştırma için mevcut V4/V7 kurulumundaki models klasörünü kopyalayın veya yukarıdaki paketli kurulumu kullanın. Raporu ayrıca teslim edin; GitHub'a model ZIP'lerini veya kişisel verileri göndermeyin.

## Test komutları
```cmd
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe -m claimsearch.evaluate_beir
.venv\Scripts\python.exe -m claimsearch.audit_smart
.venv\Scripts\python.exe -m tests.real_v8
.venv\Scripts\python.exe -m tests.translation_v8
.venv\Scripts\python.exe -m tests.translation_batch_v8
```
Tarayıcı testleri için Playwright ve Chromium ayrıca gerekir. Uygulama çalışırken `python -m tests.browser_v5` ve `python -m tests.browser_v8` komutları kullanılabilir. Çevrimiçi sağlayıcılar erişim/anahtar/kota koşullarına bağlıdır; servis kesintisinde yerel SciFact araması etkilenmez.
