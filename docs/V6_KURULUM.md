# ClaimSearch V6 — güncelleme ve akademik deney

## Çalıştırma (Windows, CMD)
1. Açık sunucuyu Ctrl+C ile durdurun.
2. ClaimSearch_V6_Guncelleme.zip dosyasının içeriğini mevcut ClaimSearch klasörüne (run.py bulunan yere) çıkarın; eşleşen dosyaları değiştirin.
3. models/, artifacts/, data/, .venv/ ve önceki model paketlerini silmeyin. Bu ZIP bir güncellemedir, tek başına tam kurulum değildir. V4 tam kurulumu veya V5 uygulanmış V4 ile kullanılabilir.
4. CMD'de mevcut klasörde çalıştırın:

```cmd
.venv\Scripts\python.exe run.py
```

http://127.0.0.1:8000 adresinde Ctrl+F5 yapın. Yeni ziyaretçide ve hesapta Okyanus teması varsayılandır; daha önce kaydedilmiş tema tercihleri korunur. Üst çubuktan veya profil menüsünden Ayarlar'a gidilebilir. Yeni paket model indirme veya pip kurulumu gerektirmez; tam ilk kurulum için README'yi izleyin.

## Bilimsel deney
- Derlem: 5.183 SciFact makale başlığı ve özeti.
- BEIR test: 300 sorgu, 339 pozitif eşleşme. Orijinal SciFact geliştirme sorguları ile metin ve kimlik eşleşmesi doğrulandı. Ayrıntı: data/BEIR_QRELS_SOURCE.md.
- Yöntem: BM25 (k1=1.5, b=0.75) ve hazır multi-qa-MiniLM-L6-cos-v1 modelinin normalize vektörleriyle kosinüs benzerliği. RRF ek deneydir.
- Ölçüm: Her sorgunun ilk beş sonucundaki ilgili belge sayısı / sorgunun tüm etiketli ilgili belge sayısı; 300 sorgunun makro ortalaması.
- Recall@5: BM25 %72,84; MiniLM %60,18; RRF %68,77.
- Hata örnekleri: 94 numaralı sorguda BM25 birinci sırada ilgili belgeyi bulurken vektör yöntemi kaçırır; 514 numaralı sorguda tersi görülür; 1 numaralı sorguda ikisi de kaçırır.
- İnternet araması, otomatik çeviri, kayıt ve kullanıcı arayüzündeki ilgi filtresi deneye dahil edilmemiştir. Performans sayfası resmî BEIR eşleşmelerini gösterir; eski 188 sorguluk deney ayrı karşılaştırmadır.

Yerel model ve önceden hazırlanmış belge vektörleriyle yeniden değerlendirmek için:

```cmd
.venv\Scripts\python.exe -m claimsearch.evaluate_beir
```

Sonuçlar results/reproduced_beir/ dizinine yazılır. Paket içindeki results/beir_*.csv dosyaları gerçek ölçüm çıktılarıdır.

## Doğrulama ve teslim
52 model gerektirmeyen Python testi ve Chromium arayüz testi başarılıdır; BEIR sıralaması gerçek MiniLM modeliyle yapılmıştır. İnternet servislerinin anlık erişimi ve tüm 199 dildeki çeviriler bu sürümde tek tek test edilmemiştir. Canlı arama sağlayıcıları kota ve bağlantı durumuna bağlıdır. Oturum, kurtarma kodları ve kullanıcı veritabanı yerel sunucuya aittir; Google hesabı eşitlemesi değildir.

GitHub deposuna .venv, model arşivleri, kullanıcı SQLite dosyaları, .env ve gizli anahtarları eklemeyin. Kaynakları, üçüncü taraf lisansları, deney kodunu ve sonuçları koruyun. Model dosyalarının dağıtımında kendi lisansları geçerlidir.
