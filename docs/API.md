# REST API

Yerel adres: http://127.0.0.1:8000. Swagger: /docs.

| Method | Endpoint | Açıklama |
|---|---|---|
| GET | /api/info | Koleksiyon ve deney özeti |
| GET | /api/examples | SciFact örnek iddiaları (etiket yok) |
| POST | /api/search | Makale sırala |
| GET | /api/paper/{doc_id} | Makale özeti |
| GET | /api/metrics | Gerçek deney ölçümleri |

Arama isteği:
```json
{"query":"Vitamin D deficiency affects bone health.","method":"compare","top_k":5}
```
Yöntemler: bm25, semantic, hybrid, compare. top_k: 1–50. query: 1–1000 karakter. Yanıt `groups` nesnesinde yöntem başına sonuç listesi döndürür. Her sonuç rank, doc_id, title, abstract, score, mümkünse bm25_rank ve semantic_rank içerir. Skorlar farklı ölçeklerdedir, karşılıklı olarak doğrudan kıyaslanamaz. HTTP 400 geçersiz metin; 422 şema doğrulaması; 503 model/indeks çalıştırma hatası.

Örnek Python:
```python
import requests
r=requests.post("http://127.0.0.1:8000/api/search",json={"query":"Vitamin D and bone health","method":"bm25","top_k":5})
r.raise_for_status()
print(r.json()["groups"]["bm25"][0]["title"])
```
