# ClaimSearch V2 — Çok dilli arama ve çeviri

## Kullanım
- Üstteki **Dil** seçicisiyle web arayüzü anında değişir. Bu işlem çeviri modeli gerektirmez.
- İddia dilini otomatik algılatabilir veya elle seçebilirsin. Kısa iddialarda/diyalektlerde elle seçim daha güvenilirdir.
- İddia İngilizceye çevrilir, sonra mevcut BM25, MiniLM ve RRF arama motoruna gönderilir. İngilizce sorgu arayüzde görünür. Orijinal sorgu değiştirilmez.
- Her makalenin kendi dil seçicisi ve **Çevir** düğmesi vardır. Başlık ve SciFact'ta yer alan özet çevrilir; **Orijinali göster** geri döndürür. Tam makale PDF'leri ve haricî web siteleri bu koleksiyonda yoktur; bunlar çevrilmez.
- Sonuç CSV'si kaynak İngilizce metinleri içerir. Arama skorları ve V1 İngilizce deney ölçümleri değişmez. Çeviri kalitesi ayrı değerlendirme gerektirir.

## Diller
2026 toplam konuşan kişi (ana dil + ikinci dil) sıralamasındaki ilk 15 dilden modelin doğrulanmış 14 dili + Türkçe = **15 seçenek**. Nigerian Pidgin, seçilen modelde dil etiketi bulunmadığından dahil edilmedi:
English, Mandarin Chinese (simplified), Hindi, Spanish, Standard Arabic, French, Bengali, Portuguese, Indonesian, Urdu, Russian, German, Japanese, Egyptian Arabic, Turkish. Arapça, Mısır Arapçası ve Urduca sağdan sola yerleşimi destekler.

Kaynak: [Ethnologue 200](https://www.ethnologue.com/insights/ethnologue200/), [2026 sıralaması](https://www.visualcapitalist.com/ranked-the-worlds-most-spoken-languages-in-2026/).

## Model ve kaynaklar
[facebook/nllb-200-distilled-600M](https://huggingface.co/facebook/nllb-200-distilled-600M), CC BY-NC 4.0 araştırma modeli; akademik kullanım. Sürüm sabitlenmiştir. İlk çeviri model ağırlıklarını (~2,46 GB) Hugging Face üzerinden indirir. API anahtarı gerekmez; metinler uzak bir çeviri servisine gönderilmez. Model önbelleğe alındıktan sonra yerel çalışır. Uyumlu CUDA varsa GPU, yoksa CPU; CPU'da özellikle uzun özetler daha yavaş olabilir. Makine çevirisi bilimsel terminoloji hataları yapabilir; orijinal metin daima erişilebilir. Sertifikalı/klinik çeviri değildir.

Model uzun belgeleri tek seferde çevirmez; SciFact özet cümleleri ayrı parçalar halinde işlenir. 512 token sınırı aşılmaması için uzun cümleler parçalara bölünür; çeviriler birleştirilir. Bellek içi önbellek aynı metin+dil çiftinin tekrar çevirisini hızlandırır.

## V1'den V2'ye geçiş (Git Bash)
Yeni ZIP'i farklı klasöre çıkar. Terminalde proje köküne gel:
```bash
py -3.12 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe run.py
```
Python 3.11 varsa ilk komutta -3.11 kullan. Mevcut 3.11/3.12 sanal ortam varsa onu kullanarak requirements.txt'yi güncelleyebilirsin. BAT veya PowerShell scripti gerekmez.

## API
GET /api/languages
POST /api/search — `source_language`: auto veya dil kodu. Varsayılan en (V1 uyumu).
POST /api/paper/{doc_id}/translate — `{"target_language":"tr"}`.

İngilizce arama değerlendirme sonuçları aynen korunmuştur; çapraz dil erişim performansı henüz sistematik olarak ölçülmemiştir.
