# Son test raporu

Test ortamı: Python 3.12, PyTorch 2.5.1 CPU, Sentence-Transformers 3.4.1, Transformers 4.48.3, yerel FastAPI, Chromium 131 headless. İlk model indirmesi önceki deneyde tamamlandı; testler yerel model önbelleğiyle gerçekleştirildi.

| Kontrol | Durum |
|---|---|
| 19 otomatik birim ve API/semantic entegrasyon testi | 19/19 başarılı |
| 5.183 makale, benzersiz kimlikler ve 384 boyutlu indeks | Başarılı |
| BM25, anlamsal arama, hibrit ve karşılaştırma | Başarılı |
| Boş/geçersiz sorgu doğrulaması ve eşleşme olmayan sorgu | Başarılı |
| Gerçek browser: arama, makale özeti, kaydetme, CSV indirme | Başarılı |
| Gerçek browser: performans grafiği, K değiştirme | Başarılı |
| 390 px mobil görünüm, yatay taşma ve JS hata kontrolü | Başarılı |
| 188 dev iddiası ile yeniden değerlendirme | Başarılı |
| Orijinal ve yeniden üretilmiş toplu metrikler | Maksimum fark 2.22e-16 |
| 4 sayfalık PDF raporunun görsel kontrolü | Başarılı |

Çalıştırma komutları README dosyasında. Ölçüm çıktılarına results klasöründen erişilebilir.

**Henüz yapılmamış ortam kontrolleri:** Kullanıcının gerçek Windows makinesinde temiz bağımlılık kurulumu ve Google Colab oturumundaki notebook arayüzü. İlk kurulumda internet ve yeterli disk alanı gerekir. Resmi SciFact test etiketleri mevcut değildir; dev sonuçları resmi test başarısı değildir.
