# ClaimSearch V8 — kurulum ve kullanım rehberi

## 1. Gereksinimler

- Python 3.11 önerilir (Python 3.12, Linux/CPU üzerinde tam V8 testinde kullanılmıştır).
- Git (veya GitHub'ın Code → Download ZIP seçeneği).
- İlk bağımlılık/model indirmesi için internet bağlantısı; en az 8 GB boş disk alanı önerilir. Büyük modeli ilk çalıştırma ve safetensors dönüşümü için yeterli RAM gerekir.
- CPU ile çalışır; GPU zorunlu değildir.
- Yerel SciFact verisi ve belge vektörleri repoda hazırdır. Veriyi değiştirme.

## 2. Kaynak kodu ve Python bağımlılıkları

Windows **CMD**:

```cmd
git clone https://github.com/halilsahintr/ClaimSearch.git
cd ClaimSearch
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Linux:

```bash
git clone https://github.com/halilsahintr/ClaimSearch.git
cd ClaimSearch
python3.11 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

ZIP ile indirdiysen ZIP'i çıkar, `run.py` bulunan klasörde terminal aç; klonlama ve `cd` komutlarını atla.

<a name="model-dosyalari"></a>
## 3. Model dosyalarını hazırla

Repo model ağırlıkları içermez. Üç seçenekten **birini** uygula:

**A — Mevcut çalışan kurulumun varsa (önerilen):** Eski ClaimSearch_V4/V5/V6/V7/V8 klasöründeki tamamlanmış `models/` klasörünü yeni projenin yanına kopyala. V8 için yeni model gerekmiyor. Modeller şu yolları içermelidir:

```text
models/
  minilm/    config.json, model.safetensors, tokenizer.json, modules.json, ...
  nllb/      config.json, model.safetensors, tokenizer.json, sentencepiece.bpe.model, ...
```

**B — Orijinal V4 model paketi:** Paket_1'i çıkar, Paket_2 ve Paket_3 ZIP'lerini run.py yanında bırak. Orijinal paketi çalıştırarak modeli birleştir; ardından A seçeneğindeki gibi tamamlanmış models klasörünü kopyala. Model parçası arşivleri mevcutsa `install_models.py` yerel doğrulama ve birleştirme yapar. Orijinal V8 deneyinin tam yeniden üretimi için bu paket referanstır.

**C — Model paketine erişimin yoksa:** Resmî Hugging Face depolarındaki sabit model revision'larını açıkça indir:

```cmd
.venv\Scripts\python.exe download_models.py
.venv\Scripts\python.exe download_models.py --check
```

Linux: `./.venv/bin/python download_models.py`. Yalnız MiniLM için `--model minilm`, yalnız NLLB için `--model nllb` kullanılabilir. İndirme açık bir kurulum adımıdır, `run.py` kendiliğinden model indirmez. NLLB yalnız lisansının izin verdiği ticari olmayan kullanım içindir. Gerekirse PyTorch 2.6+ ile resmî bin dosyası safetensors'a çevrilir. Bu yol, orijinal V4 FP16 NLLB paketinin birebir aynısı değildir; GitHub'a eklenen bu alternatif indirme yolunun gerçek uzak ağ indirmesi ve Windows üzerinde çalıştırılması ayrıca sınanmalıdır. Dosya kontrolü model kalitesini doğrulamaz.

### 4. Uygulamayı başlat

Windows CMD:

```cmd
.venv\Scripts\python.exe run.py
```

Linux:

```bash
./.venv/bin/python run.py
```

Tarayıcıdan **http://127.0.0.1:8000** adresini aç. API: **http://127.0.0.1:8000/docs**. Çıkmak için terminalde Ctrl+C.

BM25 İngilizce yerel arama model ağırlıkları olmadan kullanılabilir; anlamsal sıralama, akıllı arama, çeviri ve bazı canlı filtreler model gerektirir. Tam deneyim için iki modeli de hazırla.

## 5. Uygulamanın kullanımı

- Sitenin üstündeki sorgu dilini seç. Örneğin Türkçe ve `D vitamini kalsiyum emilimini artırır.` yaz.
- Akıllı Arama/BM25/MiniLM seç, sonuç sayısını belirle ve ara.
- Site sonuçları sabit SciFact verisinden, internet sonuçları ayrı sağlayıcılardan gelir.
- Akıllı Arama sonuç vermezse BM25 veya MiniLM'e geç; bunlar filtrelenmemiş adaylar olabilir.
- Makale başlığına ve özetine bak, gerekirse çevir ve orijinaline dön. CSV indirebilirsin.
- Kaydetme ve talep için hesap oluştur. Kurtarma kodunu güvenli bir yerde tut.
- Performans sayfasında BEIR ölçümlerini ve hata örneklerini incele.

İnternet sağlayıcıları bağlantı ve kota durumuna bağlıdır. Gerekiyorsa `.env.example` içindeki değişkenleri işletim sistemi ortam değişkeni olarak ayarla; gerçek anahtarları Git'e ekleme. Ana arayüz sorgunun İngilizce biçimini çevrimiçi sağlayıcılara gönderebilir. Yerel sonuçlar bu sağlayıcılardan bağımsızdır.

## 6. Testler ve deneyin yeniden üretimi

Sanal ortamı etkinleştir (Windows: `.venv\Scripts\activate.bat`; Linux: `source .venv/bin/activate`):

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python -m claimsearch.evaluate_beir
python -m claimsearch.audit_smart
python -m tests.real_v8
python -m tests.translation_v8
python -m tests.translation_batch_v8
```

Model gerektirmeyen CI alt kümesi:

```bash
python -m unittest tests.test_api tests.test_core tests.test_translation tests.test_live tests.test_relevance tests.test_v5 tests.test_v8 -v
```

Tarayıcı testi için ayrı terminalde uygulamayı başlat, ardından:

```bash
python -m pip install playwright
python -m playwright install chromium
python -m tests.browser_v5
python -m tests.browser_v8
```

[Gerçek V8 test kayıtları](docs/V8_TEST_RAPORU.md) ve [sonuç dosyaları](results/) önceki doğrulamaları içerir. 66/66 tam test Linux/CPU üzerinde geçmiştir; model içermeyen GitHub Actions bu tam testten farklıdır.

## 7. Sorun giderme

| Belirti | Çözüm |
|---|---|
| Python bulunamadı | Python 3.11 kur, Windows'ta `py -3.11 --version` çalıştır. |
| Local model missing / model incomplete | 3. adımı uygula; model dosyalarının yerini kontrol et. |
| Vektörler veri/model sürümüyle eşleşmiyor | Orijinal `data/corpus.jsonl` ve `artifacts/` dosyalarını geri yükle. Veriyi değiştirmeyi planlıyorsan ayrı deneyde `python -m claimsearch.prepare --rebuild` kullan. |
| 8000 portu kullanımda | Diğer ClaimSearch sunucusunu kapat. |
| Arama boş dönüyor | Sorguyu değiştir veya BM25/MiniLM alternatiflerini dene. Boşluk iddianın yanlış olduğunu göstermez. |
| İnternet servisi hatası | Bağlantıyı, varsa ortam değişkeni anahtarını ve servis kotasını kontrol et; yerel aramayı kullan. |
| İlk çeviri yavaş | Model ilk kez belleğe yüklenir; CPU'da bekleme süresi normal olabilir. |

Mevcut kurulumunu güncellemek için [V8 güncelleme kılavuzu](docs/V8_KURULUM.md). Hesap veritabanını, modelleri ve sanal ortamı kendi bilgisayarında koru; GitHub'a yükleme.
