> Arşiv: V5 yönergesi. Güncel sürüm için [V6_KURULUM.md](V6_KURULUM.md) dosyasını kullanın.

# ClaimSearch V5 – V4 üzerine güncelleme

1. Açık sunucuyu Ctrl+C ile durdur.
2. V5 güncelleme ZIP dosyasını mevcut ClaimSearch_V4 klasörüne (run.py'nin bulunduğu dizine) ayıkla. Aynı isimli dosyaların üzerine yaz.
3. models/, .venv/, data/corpus.jsonl, artifacts/ ve data/live.sqlite3 dosyalarını silme. V4 model ve veri paketleriyle uyumludur. Yeni pip bağımlılığı yoktur.
4. CMD'de aşağıdaki komutu çalıştır:
   ```cmd
   .venv\Scripts\python.exe run.py
   ```
5. http://127.0.0.1:8000 adresini aç. Ctrl+F5 ile yenile.

## Arama
Bir sorgu ile iki ayrı istek: Site makaleleri (SciFact ve önceden toplanmış makaleler) ve İnternet makaleleri (OpenAlex/PubMed; eski sonuç önbelleği varsa etiketlenir). İkisi ayrı sekmelerde görüntülenir. Sonuç sayısı her sekmede bir üst sınırdır. Site sorgusu başlarken yerel koleksiyonda bulunan kayıtlarla sınırlıdır; yeni internet sonuçları önceki V4 davranışıyla yerelde önbelleğe alınabilir. İnternet bağlantısı yoksa yalnızca erişilebilen kayıtlar gösterilir. Kullanıcıya sorgunun internet sağlayıcılarına da gönderildiği belirtilir. Skor doğruluk/kanaat ölçüsü değildir.

## Hesap ve güvenlik
- Arama ve tema/dil seçenekleri için oturum gerekmez. Makale kaydetme için hesap gerekir. Kullanıcı adı ve en az 12 karakterli şifreyle kaydol. Google hesabına bağlanmaz.
- Aynı tarayıcıda oturum çerezi 30 gün geçerlidir. Farklı tarayıcıda veya aynı sunucuya başka cihazdan bağlanıldığında aynı ClaimSearch hesabıyla giriş yapılırsa kayıtlar bulunur. Uygulama başka bir bilgisayarda bağımsız kuruluysa bu veritabanı otomatik senkronize olmaz.
- Şifreni unuttuğunda kayıt sırasında bir kez gösterilen kurtarma kodunu kullan. Her başarılı sıfırlama yeni kod üretir ve tüm eski oturumları geçersiz kılar. SMTP olmadığı için e-posta sıfırlama bağlantısı yoktur.
- Hesap ayarları ve kayıtlar data/accounts.sqlite3 içinde; eski V4 tarayıcı kayıtları profildeki içe aktarma düğmesiyle aktarılabilir. SQLite kopyasını yedekle, GitHub'a yükleme. Model/vektör dosyaları değişmez.
- PBKDF2-HMAC-SHA256 (600.000 tur, benzersiz rastgele salt); kurtarma ve oturum tokenlarının SHA-256 özeti; HttpOnly/SameSite Strict çerezler, hesap başına kayıt yetkilendirmesi, SQL parametreleri, istek oran sınırları, CSRF özel başlık ve Origin kontrolü, CSP, TrustedHost, istemcide güvenli DOM oluşturma. Bunlar bağımsız güvenlik denetimi değildir. Parolalar geri çözülebilen biçimde şifrelenmez. Veritabanındaki araştırma kayıtları disk düzeyinde şifrelenmez.
- Yerel sunucu 127.0.0.1 ile sınırlı kalır. İnternete dağıtım ayrı HTTPS ters vekil/sunucu yapılandırması gerektirir; CLAIMSEARCH_PUBLIC_ORIGIN=https://alanadiniz ve CLAIMSEARCH_SECURE_COOKIE=1 ayarları HTTPS dağıtımda kullanılmalıdır. Güvenli dağıtım ve yedekleme sorumluluğu sunucu yöneticisindedir.
- Kaynak kodunun okunamaz biçimde gizlenmesi güvenlik sağlamaz; GitHub kaynak kodu açık kalabilir, kullanıcı verileri ve anahtarlar hariç tutulur.

## Talepler
Konu, açıklama ve isteğe bağlı bağlantı içeren talepler inceleme kuyruğuna kaydedilir. Talep hiçbir şekilde koleksiyona otomatik eklenmez. Misafir de talep gönderebilir; hesapla gönderilen talepler profilde listelenir. Yerel yönetici CMD'de:
```cmd
.venv\Scripts\python.exe -m claimsearch.manage_requests list
.venv\Scripts\python.exe -m claimsearch.manage_requests list --all
.venv\Scripts\python.exe -m claimsearch.manage_requests review TALEP_ID reviewed
```
Durumlar pending/reviewed/rejected. Yönetici komutu makale eklemez, yalnızca inceleme durumunu değiştirir.

## Dil ve temalar
Model tokenizer'ındaki 202 dil/yazı sistemi kodundan İbranice hariç 201 seçenek; aynı dilin farklı yazımı ayrı seçenek olabilir. Türkçe/İngilizce arayüz metinleri hazır. Diğer diller için sabit etiketler mevcut çeviriler ve yerel NLLB ile hazırlanıp data/ui_locales/ altında önbelleğe alınır; ilk seçim uzun sürebilir. NLLB çevirileri makine çevirisidir, tüm dillerde doğruluk testi yapılmamıştır. Otomatik sorgu dili algılama daha az dili destekleyebilir; el ile seçmek her model dilinde mümkündür. Beş görünüm: sistem, açık, koyu, okyanus, orman.

## Test kapsamı
51 model gerektirmeyen Python testi geçti (hesap, erişim, CSRF, kurtarma, kayıt, talepler, API, dil kataloğu, mevcut arama yöntemleri). Gerçek Chromium tarayıcı testi geçti: çift sekme, hesap kayıt/giriş/sıfırlama, sekmeler arası kalıcılık, tema, dil (Türkçe/İngilizce), talep, performans ekranı, mobil taşma yok; tarayıcı arama cevaplarında deterministik test verileri kullanıldı. Hesap ve talep veritabanı gerçekti. JavaScript sözdizimi ve HTML kimlikleri kontrol edildi. V4'te gerçek MiniLM/NLLB testleri geçmişti. Bu güncellemede ağırlıklar ve vektörler değişmedi; V5 gerçek model ve canlı sağlayıcı entegrasyonu ile 201 dilin çeviri kalitesi ayrı ayrı yeniden test edilmedi.

Güvenlik rehberi: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html ; https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html ; https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html .
