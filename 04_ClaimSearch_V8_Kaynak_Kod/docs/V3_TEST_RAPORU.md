# V3 doğrulama raporu

- 36/36 otomatik Python testi başarılı (önceki 28 test + 8 canlı veri modülü testi).
- MiniLM ve hazır SciFact vektörleri birleştirilen yerel model paketiyle çalıştı.
- Gerçek OpenAlex ve PubMed çağrıları makale döndürdü. Semantic Scholar HTTP 429 kota hatası verdi; sonuç diğer iki kaynaktan geldi. Semantic Scholar cevap ayrıştırma testi simüle edilmiş veriyle başarılı.
- Başka bir sorguda aynı makalenin DOI'den veya başlıktan eşleşmesi, SQLite kalıcılığı, tekrar sorguda önbellek, yenileme düğmesi, hata halinde eski sonuçlara dönüş test edildi.
- Chromium: canlı ve yerel arama seçimi, yenileme isteği, kaynak hata göstergesi, Japonca arayüz ve 390 px mobil genişlik için test başarılı. Bu tarayıcı kontrolünde dış kaynak cevapları simüle edildi.
- 5 model ZIP'i ayrı ayrı çıkarıldı ve NLLB ağırlıkları SHA-256 ile birleştirildi; oluşturulan ağırlık ile ilk hazırlanan ağırlığın hash değeri aynı. ZIP dosyalarını proje köküne koyup otomatik çıkarma akışı da başarıyla denendi.
- Gerçek yerel FP16 model, 14 hedef dilde birer İngilizce örnek cümleyi çevirdi; İngilizce orijinali değişmedi. Türkçe sorgu İngilizceye çevrilerek 3 makale getirildi. Gerçek makalenin başlığı ve özeti Türkçeye çevrildi.
- Linux ortamında doğrulandı; Windows kurulum adımları sağlandı, Windows üzerinde doğrudan çalıştırılmadı.
- V1 performans değerleri değişmez. Canlı sonuçların ve çok dilli erişimin doğruluğu ayrı sistematik değerlendirmeye tabi tutulmadı; çeviri bilimsel terimlerde hata yapabilir.

Ayrıntı: results/v3_test_run.txt, results/v3_provider_run.txt, results/v3_browser_run.txt, results/v3_assembly_run.txt, results/v3_translation_run.txt.
