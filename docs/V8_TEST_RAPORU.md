# ClaimSearch V8 — son test, hata analizi ve teslim raporu
Tarih: 22 Aralık 2026

## Uygulanan değişiklikler
- Akıllı Arama boşsa, BM25 ve vektör aramasına doğrudan geçiş sunulur. Sonuçlar filtrelenmemiş aday olarak açıkça etiketlenir; ilgili olmayan sonucu zorla kabul etme yoktur. Alternatif arama yalnız SciFact isteğini tekrarlar.
- Kullanıcıya gösterilen BM25 sıralaması sıfır skorlu dolgu belgelerini içermez. BEIR ham sıralama kodu ve metrikler değişmedi.
- API ve paket sürümü V8; metrik kapsamı daha açık biçimde belirtilir. Yeni testler ve hata analizi komutu eklenmiştir.
- V7 hesap veritabanı ve oturum/tema/dil tercihleri korunur; kullanıcı verileri arşivde bulunmaz.

## Yeniden üretilen akademik deney
5.183 belge, 384 boyutlu normalize vektörler, 300 BEIR test sorgusu, 339 pozitif ilgililik eşleşmesi. Yerel MiniLM ile üç yöntemin 900 ilk-beş sıralaması, tüm sorgu bazlı ve toplu metrikleri önceki CSV dosyalarıyla birebir eşleşti.

| Yöntem | Recall@5 | Precision@5 | MRR@5 | nDCG@5 |
|---|---:|---:|---:|---:|
| BM25 | %72,84 | %15,80 | %61,32 | %63,60 |
| MiniLM | %60,18 | %13,53 | %50,77 | %52,35 |
| Hibrit RRF (ek) | %68,77 | %15,07 | %59,75 | %61,15 |

Akıllı Arama ayrı uygulama ölçümü: 300 sorguda 62 boş sonuç, Recall@5 %54,53. Bu 62 sorgunun 37'sinde BM25, 20'sinde vektör, toplam benzersiz 40'ında en az bir etiketli ilgili belge ilk 5'tedir. Bu, alternatif yöntemlerin keşif için yararlı olabileceğini gösterir; tek başına her adayın ilgili olduğunu veya doğruluğu kanıtlamaz. Filtre değiştirilmedi; başarım artışı iddiası yoktur.

## Doğrulamalar
- 66/66 otomatik test: birim, API ve gerçek MiniLM/NLLB entegrasyon.
- Gerçek Chromium: hesap, kurtarma, kaydetme, ayarlar, mobil uyum, gerçek boş Akıllı Arama, BM25'e geçiş, MiniLM, CSV; JavaScript hata yok. İki tarayıcı testinde internet bölümü kontrollü simüle edildi.
- Gerçek NLLB: üç arşiv parçası ve birleşik ağırlık SHA-256 ile doğrulandı. Türkçe D vitamini sorgusu İngilizceye çevrildi; 30720103 başlığı ve özeti Türkçeye çevrildi, özgün metin korunuyor.
- Gerçek API: BM25, MiniLM, RRF ve Akıllı Arama için 5/10/20 sonuç seçeneklerinin 12'si de geçti.
- Gerçek internet: iki ayrı API isteği 5 sonuç verdi. İkinci istek OpenAlex ve PubMed kaynaklarını içerdi ve sağlayıcı hatası yoktu. Kimlik, başlık ve bağlantı bilgileri v8_live_sources.json içindedir. DOI'ler sağlayıcıdan alınmıştır; dış yayıncıların tam metinleri tek tek incelenmedi.
- 199 dil kodunun tamamı yerel tokenizer tarafından tanındı; 42 dilde üretim çeviri fonksiyonu üzerinden tek cümle denendi, 199 dilin tamamı ek olarak gerçek modelin toplu üretim testiyle boş olmayan çıktı verdi. Bu çeviri kalitesi/uzman doğruluğu ölçümü değildir.
- Python kaynakları compileall ve JavaScript node --check kontrollerini geçti.
- Testler Linux, CPU, Python 3.12, PyTorch 2.6.0+cpu, Sentence-Transformers 3.4.1, Transformers 4.48.3 üzerinde yapıldı. Windows kurulum adımları sağlanmıştır ancak Windows üzerinde yeni bir test çalıştırılmamıştır.

## Sınırlar
Sabit SciFact koleksiyonunun kapsamı dışındaki iddialar için sonuç olmayabilir. Boş sonuç iddianın yanlış olduğu anlamına gelmez. İlgililik tahmini ve makine çevirisi kusursuz değildir. Çevrimiçi kaynaklar bağlantı/kota/anahtar durumuna bağlıdır; canlı arama BEIR ölçümüne dahil değildir. Güvenlik kontrolleri bağımsız güvenlik denetimi yerine geçmez.

## Dosyalar
- results/V8_unit_tests.txt, V8_model_assembly.txt, V8_beir_reproduction.txt, V8_smart_audit.txt
- results/smart_audit.csv ve değişmemiş beir_* CSV'leri
- results/V8_browser_regression.txt, V8_browser_real.txt, v8_empty_smart.png, v8_broadened_bm25.png
- results/v8_real_api.json, v8_live_sources.json, v8_language_smoke.csv, v8_language_batch.csv, V8_language_batch.txt
- docs/V8_KURULUM.md
