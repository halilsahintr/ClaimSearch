# ClaimSearch V3 — 3 paket ile kurulum
1. ClaimSearch_V3_Paket_1.zip arşivini çıkar.
2. ClaimSearch_V3_Paket_2.zip ve ClaimSearch_V3_Paket_3.zip dosyalarını çıkartmadan ClaimSearch_V3 klasörüne (run.py ile aynı yere) koy.
3. Git Bash ile proje klasörünü aç:
```bash
py -3.11 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe run.py
```
4. http://127.0.0.1:8000 adresine git.
İlk açılış modelleri yerelde otomatik birleştirir, model indirmez. Python kütüphaneleri ilk kurulumda internet gerektirir. Canlı makale araması internet gerektirir. SciFact, yerel arama ve çeviri modelleri yerelde çalışır. GitHub'a models, .venv, gizli anahtarlar ve veritabanını yükleme. NLLB ticari olmayan araştırma amaçlıdır (CC BY-NC 4.0).
