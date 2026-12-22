# ClaimSearch V8 — REST API

Yerel sunucu: `http://127.0.0.1:8000` · Etkileşimli Swagger: `http://127.0.0.1:8000/docs`.

## Arama ve model uçları

| Method | Endpoint | İşlev |
|---|---|---|
| GET | /api/info | V8 sürümü, koleksiyon ve deney kapsamı |
| GET | /api/models/status | Yerel MiniLM ve NLLB dosyalarının hazır olma durumu |
| GET | /api/examples | Örnek iddialar |
| POST | /api/search | Ham yöntem grupları veya Akıllı Arama |
| POST | /api/search/site | Sabit SciFact koleksiyonu, alternatif arama bilgisi |
| POST | /api/live/search | Canlı veya önbellekteki ayrı internet sonuçları |
| GET | /api/live/info | Sağlayıcılar ve önbellek bilgisi |
| GET | /api/paper/{doc_id} | Yerel makale başlığı ve özeti |
| POST | /api/paper/{doc_id}/translate | Yerel veya canlı makalenin başlık/özet çevirisi |
| GET | /api/languages | Desteklenen dil kodları |
| GET | /api/locale/{code} | Arayüz dil dizeleri |
| GET | /api/metrics/beir | Güncel BEIR test metrikleri (300 sorgu) |
| GET | /api/metrics | Tarihsel SciFact dev metrikleri (188 sorgu) |

### Yerel arama örneği

```json
{
  "query": "Vitamin D increases calcium absorption.",
  "method": "bm25",
  "top_k": 5,
  "source_language": "en"
}
```

Yöntemler: `smart`, `bm25`, `semantic`, `hybrid`, `compare`. Sorgu: 1–1000 karakter, boş metin geçersiz. API top_k 1–20; arayüz 5/10/20 seçeneklerini sunar. Sorgu dili manuel seçilir; `/api/languages` listesindeki kodlar geçerlidir. İngilizce dışındaki sorgular yerel NLLB ile İngilizceye çevrilir.

```python
import requests
base = "http://127.0.0.1:8000"
payload = {"query": "Vitamin D increases calcium absorption.",
           "method": "bm25", "top_k": 5, "source_language": "en"}
response = requests.post(base + "/api/search/site", json=payload, timeout=60)
response.raise_for_status()
for paper in response.json()["groups"]["site"]:
    print(paper["title"])
```

`/api/search/site` yanıtı normal aramada `groups.site`, `corpus_size`, `relevance_filtered` ve `alternative_methods` alanları döndürür. Akıllı Arama boşsa alternatif yöntemler `bm25` ve `semantic` olabilir. `compare` çağrısı ise yöntem gruplarını olduğu gibi döndürür. Farklı yöntemlerin skorları doğrudan kıyaslanamaz.

### Ayrı canlı arama

```json
{
  "query": "Vitamin D and bone health",
  "top_k": 5,
  "source_language": "en",
  "mode": "live",
  "refresh": false
}
```

`POST /api/live/search` için `mode` değeri `live` veya `cached` olabilir. Servis kotaları ve kimlik bilgileri sonucu etkileyebilir. Canlı sonuçlar BEIR ölçümüne girmez.

### Çeviri

`POST /api/paper/30720103/translate` için gövde: `{"target_language":"tr"}`. Çeviri yanıtında özgün başlık ve özet de bulunur; model bilimsel doğruluk garantisi vermez.

### Hesap uçları

`/api/account/` altında register, login, reset, me, logout, preferences, saved ve suggestions işlemleri bulunur; Swagger'daki güncel gövde şemalarını kullan. Durum değiştiren hesap istekleri için `X-ClaimSearch: 1` başlığı gereklidir; hesap işlemlerinde oturum çerezi kullanılır. Dış origin kabul edilmez.

Hata kodları: 400 geçersiz sorgu/dil, 403 yasak hesap isteği, 404 bulunamayan belge, 422 şema doğrulama, 503 model/arama/çeviri hizmeti hazır değil. İlgililik araması doğruluk kararı değildir.
