# ClaimSearch V2 — Çok dilli modül test raporu

## Doğrulanan işlevler

| Kontrol | Sonuç |
|---|---|
| Python birim ve API testleri (V1 dahil) | 28/28 başarılı |
| 15 dil arayüz sözlükleri, dil kodları, hata işleme | Başarılı |
| Chromium arayüz testi (15 dil, üç RTL dil, 390 px ekran, kaydetme, CSV, performans ekranı, çevir/orijinal akışı; çeviri cevabı simüle edilmiş) | Başarılı |
| Chromium uçtan uca gerçek NLLB çevirisi, orijinal metne dönüş, kaydetme ve CSV | Başarılı |
| Gerçek NLLB ile 14 hedef dile İngilizceden örnek cümle çevirisi + İngilizce orijinali | 15/15 başarılı |
| Gerçek Türkçe iddianın İngilizceye çevrilmesi ve BM25 araması | Başarılı |
| Gerçek SciFact belgesinin başlık ve özetinin Türkçe çevirisi | Başarılı |

## Gerçek model örnekleri
- Kaynak: Vitamin D is important for bone health.
- Türkçe: D vitamini kemik sağlığı için önemlidir.
- Almanca: Vitamin D ist wichtig für die Knochengesundheit.
- İspanyolca: La vitamina D es importante para la salud ósea.
- Türkçe sorgunun İngilizce arama karşılığı: Vitamin D deficiency negatively affects bone health.
- Dönen makale belgesi: 30720103; çevrilen başlık: D vitamini durumu: ölçüm, yorum ve klinik uygulama.

Gerçek çıktılar ve ölçülen süreler: `results/translation_live.json`. Bu kısa örnekler çeviri sisteminin çalıştığını gösterir, tüm çeviriler için doğruluk garantisi veya kalite skoru değildir. Bilimsel terimler ve formüller hatalı çevrilebilir. CPU ortamında örnek cümleler model yükleme dahil yaklaşık 0–22 saniye sürdü; makale özetleri daha uzun sürebilir. İngilizce kaynak metni doğrudan gösterir.

## Sınırlamalar
- SciFact 5.183 makale özeti içerir; tam makale PDF'si ve dış siteler çeviri kapsamı dışında.
- V1 arama metrikleri İngilizcedir. Çok dilli arama kalitesi ayrı bir benchmark ile henüz ölçülmedi.
- Linux ortamında test edildi; Windows kurulum akışı belgelenmiştir ancak doğrudan Windows üzerinde sınanmamıştır.
- İlk çeviri ~2,46 GB model indirmesi gerektirir.
- NLLB modeli akademik araştırma amaçlı ve CC BY-NC 4.0 lisanslıdır.
