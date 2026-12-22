# Araştırma İddiasına İlgili Makale Bulma
## Proje raporu — ClaimSearch
Afyon Kocatepe Üniversitesi · Mühendislik Fakültesi · Bilgisayar Mühendisliği

## Özet
Bilimsel literatür taramasında, araştırma iddiasını destekleyen veya çürüten yayınların hızlı biçimde bulunması önemlidir. Bu projede SciFact koleksiyonu üzerinde BM25 kelime tabanlı arama ile Sentence-Transformers tabanlı anlamsal arama karşılaştırılmış, ayrıca iki sıralamayı birleştiren Reciprocal Rank Fusion (RRF) yöntemi geliştirilmiştir. 5.183 makale özetinin vektörleri hesaplanmış ve 188 etiketli dev iddiası üzerinde modeller aynı ölçütlerle değerlendirilmiştir. BM25 nDCG@10 değerinde 0,8110 ile öne çıkarken, hibrit yöntem Recall@20 değerinde 0,9662 elde etmiştir. Sistem, kullanıcı sorgusuna ilgili makaleleri sıralayan yerel web arayüzü ve REST API sunmaktadır.

**Anahtar kelimeler:** Bilgi getirme, BM25, Sentence-Transformers, cosine similarity, SciFact, RRF.

## 1. Problem ve kapsam
Kısa bir bilimsel iddia girdi olarak alınır. En ilgili makalelerin başlığı, özeti, kimliği ve sıralama skoru çıktı olarak verilir. Koleksiyon SciFact ile sınırlıdır. Çıktı bir destekleme/çürütme kararı değildir, daha sonraki incelemeye aday makaleleri getirir.

## 2. Veri seti
| Bölüm | Kayıt |
|---|---:|
| Makale koleksiyonu | 5.183 |
| Train iddiaları | 809 |
| Dev iddiaları | 300 |
| Test iddiaları | 300 |
| Kanıt etiketli dev iddiaları | 188 |
| Kanıt etiketi olmayan dev iddiaları | 112 |

SciFact'ta makaleler başlık, özet cümleleri ve belge ID ile; iddialar metin ve etiketli kanıt makaleleriyle saklanır. Test etiketleri açık değildir. Makale başlığı ve özet cümleleri birleştirilmiş, BM25 için küçük harf dönüşümü ve regex tokenization uygulanmıştır. Anlamsal model ham birleştirilmiş metni kullanır. Veri analizi grafiği:

![Veri analizi](../results/data_analysis.png)

## 3. Yöntemler
**BM25.** Her sorgu terimi için IDF ağırlığı ve belgede görünme sıklığına bağlı skor hesaplanır. Belge uzunluğu normalizasyonu yapılır. k1=1,5; b=0,75. Stopword temizliği ve kök bulma uygulanmamıştır.

**Anlamsal model.** multi-qa-MiniLM-L6-cos-v1 önceden eğitilmiş modeller ailesinden alınmıştır. 384 boyutlu normalize vektörler elde edilmiştir. Birim vektörlerde cosine benzerliği iç çarpıma eşittir: cos(q,d) = (q·d) / (||q|| ||d||). Hazır model yeniden eğitilmemiştir.

**Hibrit RRF.** Skor ölçekleri farklı iki yöntemin sıraları kullanılır: RRF(d) = 1/(60+r_BM25(d)) + 1/(60+r_semantic(d)). Sabit 60 ve eşit ağırlık kullanılmış; dev sonuçlarına göre ayar yapılmamıştır.

## 4. Sistem mimarisi
```
Kullanıcı / Web arayüzü
           |
  FastAPI /api/search
           |
       ClaimEngine
      /           \
   BM25      MiniLM + cosine
      \           /
       RRF (isteğe bağlı)
           |
  Sıralanan makale özetleri
```
Vektör matrisi 5.183 × 384; vektörler belge ID dizisi ve corpus hash manifesti ile birlikte saklanır. Model ilk anlamsal istekte yüklenir. Uygulama varsayılan olarak localhost'ta çalışır.

## 5. Deney tasarımı
Dev kümesinden evidence alanı boş olmayan 188 iddia seçilmiştir. SUPPORT ve CONTRADICT olarak işaretlenen belgelerin tümü ilgili kabul edilmiştir. 112 kanıtsız iddia değerlendirmeden çıkarılmıştır. Train iddiaları model eğitimi için kullanılmamıştır. K = 1, 5, 10, 20. Precision@K: ilgili döndürülen/K; Recall@K: ilgili döndürülen/tüm ilgili; MRR@K: ilk ilgili sıranın tersi; nDCG@K: ideal sıralamaya göre normalize edilmiş indirgenmiş kazanç; HitRate@K: en az bir ilgili belge bulunan sorgu oranı. Tüm metrikler sorgu ortalamasıdır.

## 6. Bulgular
| Model | Precision@10 | Recall@10 | MRR@10 | nDCG@10 | HitRate@10 |
|---|---:|---:|---:|---:|---:|
| BM25 | .0979 | .9158 | .7822 | .8110 | .9309 |
| MiniLM | .0899 | .8168 | .6750 | .7064 | .8245 |
| Hibrit RRF | .0989 | .9184 | .7710 | .8015 | .9309 |

![Model karşılaştırması](../results/model_comparison.png)

Hibrit RRF Recall@20 = 0,9662 ile BM25'in 0,9437 sonucunu aşmıştır. Buna karşın BM25 ilk ilgili makalenin sırası ve nDCG açısından daha yüksek değerler elde etmiştir. Düşük Precision değerleri, her iddia için etiketli ilgili makale sayısının çoğunlukla çok az olmasından da kaynaklanır. Bu değerler sınıflandırma accuracy değerleri değildir. Anlamsal yöntemin düşük çıkması veri alanı, model seçimi ve metin kesilmesiyle ilişkili olabilir; nedenler bağımsız ablasyon deneyleriyle sınanmamıştır.

## 7. Uygulama özellikleri
Kullanıcı dört moddan birini seçip sorgu girer. Özetler açılabilir; sonuçlar CSV olarak indirilebilir ve seçilen makaleler tarayıcıda saklanabilir. Performans paneli ölçümlerin K seçimine göre karşılaştırmasını sunar. API Swagger üzerinden de denenebilir.

## 8. Sınırlılıklar ve gelecek çalışmalar
- Veri İngilizce, büyük ölçüde biyomedikal alandadır. Türkçe model doğrulaması yapılmamıştır.
- MiniLM 512 token sınırında 455 makalenin metnini kesmiştir. Parça bazlı embedding veya daha uzun bağlamlı bir model karşılaştırılabilir.
- Kanıtsız iddialar değerlendirme dışında olduğundan sistemin "kanıt yok" karar başarısı ölçülmez.
- Veri etiketleri eksiksiz tüm ilgili yayınları içermeyebilir.
- Resmi test etiketleri yoktur; verilen ölçümler bağımsız test veya gerçek yaşam başarısı olarak sunulmamalıdır.
- Bir sonraki akademik geliştirme, train üzerinde ağırlık ayarı ve farklı model karşılaştırmasıyla daha sıkı holdout protokolüdür.

## 9. Sonuç
Proje, bilimsel iddialara aday makale getirme işini gerçekleştiren ve deneyleri yeniden üretilebilen bir uygulama ortaya koymuştur. BM25 güçlü bir baseline olup hibrit yöntem daha geniş tarama için fayda sağlamıştır. Nihai bilimsel karar uzman incelemesine bırakılmalıdır.

## Kaynakça
1. Wadden ve ark. (2020). Fact or Fiction: Verifying Scientific Claims. EMNLP. https://doi.org/10.18653/v1/2020.emnlp-main.609
2. Robertson ve Zaragoza (2009). The Probabilistic Relevance Framework: BM25 and Beyond. https://doi.org/10.1561/1500000019
3. Cormack, Clarke ve Büttcher (2009). Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods. https://doi.org/10.1145/1571941.1572114
4. Sentence-Transformers model kartı. https://huggingface.co/sentence-transformers/multi-qa-MiniLM-L6-cos-v1
5. SciFact veri deposu. https://github.com/allenai/scifact
