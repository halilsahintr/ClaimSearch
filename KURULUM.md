# ClaimSearch V4 — Sıfırdan kurulum (Windows)

Bu paket önceki V3'ü gerektirmez. Üç ZIP dosyası zorunludur.

1. ClaimSearch_V4_Paket_1.zip dosyasına sağ tık → Tümünü ayıkla.
2. Ayıklanan ClaimSearch_V4 klasörünü aç (run.py orada olmalı).
3. ClaimSearch_V4_Paket_2.zip ve ClaimSearch_V4_Paket_3.zip dosyalarını ayıklamadan bu klasöre kopyala.
4. Dosya Gezgini'nin adres çubuğuna cmd yazıp Enter'a bas.
5. Şu komutları sırayla çalıştır:

```cmd
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe run.py
```

6. http://127.0.0.1:8000 adresini aç.

İlk pip kurulumu Python kütüphanelerini indirir; bu yalnızca bir kez gerekir. MiniLM, NLLB, SciFact veri seti ve vektörleri pakette hazırdır. İlk açılışta model parçaları yerel ZIP'lerden birleştirilir ve SHA-256 doğrulanır. Model indirilmez. İlk arama ve çeviride modelin belleğe yüklenmesi zaman alabilir. En az 8 GB boş alan önerilir.

Sonraki açılışlarda yalnızca:

```cmd
.venv\Scripts\python.exe run.py
```

Aramayı durdurmak için CMD'de Ctrl+C. GitHub'a kaynak kodunu yüklerken .venv, models, ZIP paketleri ve yerel veritabanını kaynak kod deposuna ekleme. .gitignore bunları dışlar. Üçüncü taraf lisanslarını koru; NLLB ticari olmayan kullanım içindir.

Arama: SciFact 5.183 bilimsel özet, canlı literatür (OpenAlex ve PubMed), yerel kaydedilmiş literatür. Makale bulunamayınca alakasız sonuçlarla doldurulmaz. Akıllı arama iddianın doğru ya da yanlış olduğuna karar vermez. Önceki karşılaştırmalı BM25/MiniLM/RRF deneyleri performans ekranında korunmaktadır.
