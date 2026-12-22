# ClaimSearch V7 – teslim sürümü
1. Sunucuyu Ctrl+C ile durdurun.
2. V7 güncelleme ZIP'ini mevcut run.py dosyasının bulunduğu proje klasörüne çıkarın ve eşleşen dosyaları değiştirin.
3. .venv, models, artifacts ve SciFact veri dosyalarını koruyun.
4. CMD: .venv\Scripts\python.exe run.py
5. Tarayıcıda http://127.0.0.1:8000 açıp Ctrl+F5 yapın.

## Temiz hesap başlangıcı
V7 varsayılan olarak data/accounts_v7.sqlite3 ve yeni oturum çerezini kullanır. Önceki kullanıcılar, kaydedilen makaleler ve talepler aktarılmaz. İlk açılış Okyanus, sorgu dili Türkçe; daha sonraki V7 tercihleriniz korunur. Eski V5/V6 hesabı ve eski tarayıcı kayıtları kullanılmaz.
Eski data/accounts.sqlite3 dosyası bir güvenlik önlemi olarak kendiliğinden silinmez. Bilerek kalıcı silmek istiyorsanız sunucu kapalıyken yalnızca data/accounts.sqlite3 ve varsa data/accounts.sqlite3-wal / -shm dosyalarını kaldırın. Model, corpus.jsonl, claims_*.jsonl ve BEIR sonuçlarını silmeyin. Bu işlem eski hesapları, kayıtları ve talepleri geri alınamaz biçimde siler. Özel CLAIMSEARCH_ACCOUNT_DB değişkeni tanımladıysanız temiz V7 veritabanı için onu kaldırın veya yeni dosya yolunu belirtin.

## Bilimsel özellikler
5.183 SciFact makalesi, BM25, Sentence-Transformers MiniLM (384 boyut), kosinüs benzerliği, BEIR 300 test sorgusu ve 339 pozitif eşleşme, Recall@5 ve hata analizi. Site açılır yöntem menüsünde BM25 veya vektör aramasını seçerek ikisini ayrı deneyin. Akıllı arama uygulamaya özel ek yöntemdir. Çevrimiçi arama bilimsel deneyden ayrıdır. Sonuç sayısı 5/10/20; sorgu dili elle seçilir.
Deneyi tekrar çalıştırmak için:
```cmd
.venv\Scripts\python.exe -m claimsearch.evaluate_beir
```
Bulgular: BM25 %72,84; MiniLM %60,18; ek RRF %68,77. V6 deney kodu ve CSV dosyaları değişmemiştir.

GitHub'a .venv, models, ağırlık arşivleri, SQLite hesap ve canlı arama veritabanları, .env ve gizli anahtarları yüklemeyin.
