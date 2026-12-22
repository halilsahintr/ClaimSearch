# ClaimSearch V8

**Bilimsel araştırma iddiasına ilgili makale bulma | Scientific claim-to-paper retrieval**

Afyon Kocatepe Üniversitesi · Bilgisayar Mühendisliği · Doğal Dil İşleme dönem projesi
**Geliştirici:** Halil İbrahim Şahin · **Danışman:** Dr. Öğr. Üyesi Özkan Aslan

[Kurulum ve kullanım](KURULUM.md) · [V8 sonuç raporu (PDF)](docs/ClaimSearch_V8_Sonuc_Raporu_Public.pdf) · [Test raporu](docs/V8_TEST_RAPORU.md) · [API](docs/API.md)

ClaimSearch, bir araştırma iddiasını alarak bilimsel makale özetleri arasında bilgi getirme (information retrieval) yapar. Yerel SciFact koleksiyonunda BM25 ve MiniLM kosinüs benzerliğini karşılaştırır; ayrı çevrimiçi sekme ile OpenAlex ve PubMed üzerinden yeni kaynak aramaya imkân verir. **İddianın doğruluğuna karar vermez.**

## Hızlı başlangıç

Python 3.11 önerilir. İlk kurulumda internet ve model dosyaları için yeterli disk alanı gerekir (en az 8 GB boş alan önerilir).

**Windows (CMD)**
```cmd
git clone https://github.com/halilsahintr/ClaimSearch.git
cd ClaimSearch
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**Linux**
```bash
git clone https://github.com/halilsahintr/ClaimSearch.git
cd ClaimSearch
python3.11 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

### Modelleri kur ve çalıştır

Bu repo kaynak kodunu, 5.183 belgelik korpusu ve hazır vektörleri içerir; büyük model ağırlıkları dahil değildir.

- Mevcut V4–V8 kurulumun varsa, çalışan **models/** klasörünü yeni repoda `run.py` ile aynı seviyeye kopyala. Paketli kurulumun varsa [kurulum rehberindeki](KURULUM.md) adımları izle.
- İlk kez kuruyorsan [model indirme rehberini](KURULUM.md#model-dosyalari) kullan. Modeller açıkça indirilir, uygulama kendiliğinden model indirmez.

```cmd
.venv\Scripts\python.exe run.py
```

Linux: `./.venv/bin/python run.py`

Tarayıcıda **http://127.0.0.1:8000** adresini aç. REST API'nin Swagger arayüzü: **http://127.0.0.1:8000/docs**.

## Nasıl kullanılır?

1. Sorgu dilini seç (varsayılan Türkçe).
2. Bilimsel iddianı yaz. Örnek: `D vitamini kalsiyum emilimini artırır.` veya `Vitamin D increases calcium absorption.`
3. Akıllı Arama, BM25 ya da MiniLM yöntemini ve 5, 10 veya 20 sonuç seçeneğini belirle.
4. **Site** sekmesinde sabit SciFact koleksiyonuna, **İnternet** sekmesinde ayrı canlı kaynaklara eriş.
5. Akıllı Arama boşsa alternatif yönteme geç. Filtrelenmemiş aday uyarısını dikkate al.
6. Makale başlığını ve özetini çevirebilir, özgün metni inceleyebilir, CSV çıktısı alabilirsin. Hesap oluşturarak makale kaydedebilir, talep gönderebilir ve tema/dil seçimini saklayabilirsin.

### Uygulama ekranları

**Akıllı Arama: boş sonuç ve alternatif arama seçenekleri**

![V8 gerçek tarayıcı testi: boş Akıllı Arama](results/v8_empty_smart.png)

**BM25: alternatif aday listesi ve uyarı**

![V8 gerçek tarayıcı testi: BM25 adayları](results/v8_broadened_bm25.png)

Bu ekran görüntülerinde yerel arama gerçek, internet bölümü kontrollü simülasyondur. Canlı kaynak doğrulaması ayrı yapılmıştır.

## Sistem mimarisi

```mermaid
flowchart TD
    A[Kullanıcı / Web arayüzü] --> B[FastAPI]
    B --> C[NLLB: gerektiğinde sorgu çevirisi]
    C --> D[SciFact sabit koleksiyonu]
    D --> E[BM25]
    D --> F[MiniLM + kosinüs]
    E --> G[Akıllı filtre / alternatif adaylar]
    F --> G
    B --> H[OpenAlex / PubMed / isteğe bağlı Semantic Scholar]
    H --> I[Çevrimiçi sonuçlar ve SQLite önbelleği]
    G --> A
    I --> A
    B --> J[SQLite: hesap, tercihler, kayıtlar, talepler]
```

Hibrit RRF, akademik karşılaştırmada ve API'de ek sıralama yöntemidir. İnternet araması ve çeviri, sabit İngilizce BEIR deneyinden ayrıdır.

## Akademik deney — BEIR / SciFact

5.183 makale özeti · 300 test iddiası · 339 pozitif ilgililik eşleşmesi · 384 boyutlu MiniLM vektörleri.

| Yöntem | Recall@5 | Precision@5 | MRR@5 | nDCG@5 |
|---|---:|---:|---:|---:|
| **BM25** | **72,84%** | **15,80%** | **61,32%** | **63,60%** |
| MiniLM | 60,18% | 13,53% | 50,77% | 52,35% |
| Hibrit RRF | 68,77% | 15,07% | 59,75% | 61,15% |

![BEIR Recall@5 yöntem karşılaştırması](docs/recall_at_5.png)

Akıllı Arama ayrı uygulama ölçümünde %54,53 Recall@5 ve 62 boş sorgu üretmiştir. Bu 62 sorgunun 40'ında BM25 veya MiniLM ilk beşte en az bir ilgili belge bulmuştur. Bu bir doğruluk sınıflandırma ölçümü değildir.

[Ham metrikler](results/beir_model_comparison.csv) · [Sorgu bazlı sonuçlar](results/beir_per_query_metrics.csv) · [İlk beş sıralama](results/beir_top5_rankings.csv) · [Boş sonuç denetimi](results/smart_audit.csv)

## Test ve doğrulama

22 Aralık 2026 tarihli Linux/CPU testinde 66/66 otomatik test geçti. MiniLM ve NLLB gerçek model testleri, 199 dil kodu için toplu model üretimi, canlı OpenAlex/PubMed isteği ve gerçek Chromium tarayıcı senaryoları ayrı doğrulandı. Dil testi bilimsel çeviri kalitesi ölçümü değildir. Windows kurulum adımları sağlanmıştır; önceki tam model testi Windows'ta yapılmamıştır.

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python -m claimsearch.evaluate_beir
python -m claimsearch.audit_smart
```

Bu komutları etkin sanal ortamda çalıştır. Tam test için modeller gerekir. Model olmadan çalıştırılabilecek CI alt kümesi ve tarayıcı testleri [kurulum rehberinde](KURULUM.md) açıklanır.

[66 test kaydı](results/V8_unit_tests.txt) · [BEIR yeniden üretim kaydı](results/V8_beir_reproduction.txt) · [Dil testi](results/V8_language_batch.txt) · [Canlı API örneği](results/v8_live_sources.json) · [GitHub Actions](https://github.com/halilsahintr/ClaimSearch/actions)

## Proje yapısı

```text
ClaimSearch/
  claimsearch/    # FastAPI, arama, çeviri, oturum, canlı sağlayıcılar
  static/         # Web arayüzü
  data/           # SciFact ve BEIR etiketleri
  artifacts/      # Hazır belge vektörleri ve manifest
  notebooks/      # Deney defteri
  docs/           # Akademik rapor, kurulum ve geçmiş sürümler
  results/        # CSV, test kanıtları ve ekran görüntüleri
  tests/          # Birim, entegrasyon ve tarayıcı senaryoları
  models/         # Yerelde kurulur, Git'e dahil edilmez
  run.py          # Yerel sunucuyu başlatır
```

## Belgeler

- [Güncel V8 kurulum/kullanım](KURULUM.md)
- [Akademik sonuç raporu (PDF, 22 sayfa; öğrenci numarası gizlendi; teslim anındaki kayıt)](docs/ClaimSearch_V8_Sonuc_Raporu_Public.pdf)
- [V8 test raporu](docs/V8_TEST_RAPORU.md)
- [V8 güncelleme açıklaması](docs/V8_KURULUM.md)
- [Çok dilli işlemler](docs/MULTILINGUAL.md)
- [Eski V1–V7 belgeleri](docs/) (tarihsel; güncel BEIR değerleriyle karıştırılmamalıdır)

## Kaynaklar, lisanslar ve sınırlar

- [SciFact (Wadden vd., 2020)](https://aclanthology.org/2020.emnlp-main.609/) ve [BEIR/SciFact](https://huggingface.co/datasets/BeIR/scifact) — [veri lisansı](data/SOURCE_LICENSE.md), [qrels kaynağı](data/BEIR_QRELS_SOURCE.md).
- [MiniLM](https://huggingface.co/sentence-transformers/multi-qa-MiniLM-L6-cos-v1) — Apache-2.0.
- [NLLB](https://huggingface.co/facebook/nllb-200-distilled-600M) — CC BY-NC 4.0; araştırma ve ticari olmayan kullanım. [Model bildirimleri](docs/THIRD_PARTY_MODELS.md).
- Proje için ayrıca açık kaynak kod lisansı seçilmemiştir; üçüncü taraf lisansları kendi bileşenlerine uygulanır.
- Tam bilimsel makale metinleri içerilmez. İlgililik skoru bilimsel doğruluk değildir. Canlı servisler kota, anahtar ve erişime bağlıdır. Çeviri teknik terimleri yanlış aktarabilir.
- İnternet sekmesi sorguyu harici sağlayıcılara iletir. Gerçek API anahtarları, hesap verileri ve model ağırlıkları repoya yüklenmemelidir.
