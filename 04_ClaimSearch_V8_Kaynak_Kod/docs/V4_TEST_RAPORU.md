# V4 test ve değerlendirme
22 Aralık 2026

## Otomatik testler
46 Python testi geçti (gerçek yerel MiniLM ve NLLB ağırlıkları da kullanıldı). HTTP istekleri engellenmişken İngilizce arama ve Türkçe çeviri çalıştı. Modeller için ağ isteği gerekmedi.

## Gerçek arama kontrolleri
- SciFact: "The world is flat" → 0 sonuç; "Vitamin D deficiency affects bone health" → 5 sonuç.
- Canlı arama: "The world is flat" → "Earth shape curvature"; ilk sonuç "Earth's curvature and visibility between two points". Canlı sağlayıcılar OpenAlex ve PubMed bu testte yanıt verdi. Sonuçlar doğruluk kararı değildir ve zamanla değişebilir.
- Canlı arama: "Vitamin D deficiency affects bone health" → "Vitamin D and Bone Disease" ve ilgili diğer makaleler.
- Birden fazla konuda koleksiyon dışı sorgular sıfır sonuç döndürdü; bu örnek testler her muhtemel sorgu için garanti değildir.

## SciFact geliştirme kümesi
188 kanıtlı dev iddiası (112 kanıtsız iddia değerlendirmeye alınmadı). Top K=5. Mevcut RRF taban çizgisi ve V4 filtreli arama, aynı yerel vektörler ile karşılaştırıldı.

| Yöntem | Hit@5 | Recall@5 |
|---|---:|---:|
| Filtrelenmemiş RRF | 85,64% | 84,26% |
| V4 akıllı arama | 76,06% | 74,51% |

V4 ortalama 2,87 sonuç döndürdü; 14 iddiada yeterli eşleşme bulunmadı. Daha muhafazakâr filtre alakasız sonuçları önlemeyi hedefler ama ilgili sonuçların bir kısmını da eler. Bu nedenle V4'ün genel doğruluğunun arttığı iddia edilemez. Bunlar filtre ayarı yapılan geliştirme kümesi ölçümleridir; bağımsız test kümesi değerlendirmesi veya precision ölçümü değildir. Canlı ve çok dilli aramanın kapsamlı değerlendirmesi henüz yapılmadı.

JavaScript sözdizimi kontrolü geçti. Chromium otomasyon testleri yürütülmek istendi, fakat test ortamındaki Chromium çalıştırılabilir dosyası mevcut olmadığı için tarayıcı testleri tamamlanamadı. Windows'taki son görsel kontrol kullanıcı ortamında yapılmalıdır.
