# ClaimSearch V4 — Güncelleme (22 Aralık 2026)

## Kurulu V3'ü güncelleme

1. Açık CMD penceresinde Ctrl+C ile sunucuyu durdur.
2. Güncelleme ZIP dosyasının içeriğini, mevcut ClaimSearch_V3 klasörüne (run.py'nin bulunduğu klasör) ayıkla. Aynı isimli dosyaları değiştir. İç içe ikinci bir proje klasörü oluşturma.
3. Mevcut .venv, models, model paket ZIP'leri ve data/live.sqlite3 korunmalı. Yeni Python veya pip kurulumu gerekmez; V3'te kurulmuş paketleri kullan.
4. Klasörü Dosya Gezgini'nde aç. Adres çubuğuna cmd yaz, Enter'a bas.
5. Şu komutu çalıştır:

```cmd
.venv\Scripts\python.exe run.py
```

6. Tarayıcıdan http://127.0.0.1:8000 adresini aç. Ctrl+F5 ile yenile.

## Değişiklikler

- Tek akıllı arama: BM25 ve MiniLM adayları, anlamsal benzerlik ve önemli kelime eşleşmesiyle filtrelenir. İstenen sonuç sayısı bir üst sınırdır. Zayıf makalelerle liste doldurulmaz.
- SciFact kapsam dışıysa kullanıcı isterse internet aramasına geçer. OpenAlex ve PubMed varsayılan; Semantic Scholar yalnızca API anahtarı varsa. İnternet aramasında özetsiz ve zayıf sonuçlar elenir.
- Kısa İngilizce Dünya şekli sorgularında canlı arama sorgusu Earth shape curvature olarak ayrıştırılır; özgün iddia ve kullanılan sorgu kullanıcıya gösterilir.
- SciFact veri seti (5.183 makale) değişmedi. İnternet üzerinden kabul edilen makaleler ayrı yerel SQLite koleksiyonunda kaydedilir. Eski çevrimiçi sorgu önbelleği artık filtreyi atlamaz. İnternet araması kullanıcı tarafından başlatılır.
- 15 dilde arayüz, yerel NLLB ile makale özeti/başlığı ve iddia çevirisi, kaydetme ve CSV korunur.
- MiniLM ve NLLB yalnız yerel yoldan yüklenir. İnternetten ağırlık indirme yoktur. Yerel dosyanın RAM/VRAM'e yüklenmesi ilk kullanımda zaman alabilir. Eksik model varsa hata gösterilir; mevcut paketlerden kurulum yapılmalıdır.
- BM25, MiniLM ve RRF karşılaştırması akademik deney sayfasında korunur. Geçmiş deney verileri uygulama aramasının V4 performansı değildir.

Sonuçların ilgililiği bilimsel doğruluk veya iddia doğrulama anlamına gelmez. Filtre bazı gerçekten ilgili makaleleri de eleyebilir. İnternetsiz canlı makale taraması yapılamaz. API sağlayıcılarının kotası ve erişim durumu değişebilir.
