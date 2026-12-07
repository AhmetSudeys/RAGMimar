# Güvenlik testleri

**Yalnızca ekibin kendi yerel ortamında veya kendi sunucusunda çalıştırılır** (GELISTIRME.md bölüm 10). Başka bir sisteme karşı çalıştırılmaz.

Testler uygulamayı süreç içinde açar ve entegrasyon testleriyle aynı test veritabanını (`TEST_DATABASE_URL`) kullanır. CI'da çalışmaz.

```powershell
cd 03_Application
docker compose up -d db
pytest -m security --junitxml=test-results/guvenlik.xml
```

| Test | Dosya |
|---|---|
| TC-SEC-01 belirteç tahmini, herkese açık proje listesi yok | `test_erisim.py::test_belirtec_tahmini` |
| TC-SEC-02 belirteç veritabanında ve loglarda açık değil, 10.000 belirteçte çakışma yok | `test_gizlilik.py` |
| TC-SEC-03 parola düz metin değil, bcrypt maliyeti en az 12 | `test_gizlilik.py::test_parola_duz_metin_yok` |
| TC-SEC-04 20 SQL injection ve XSS yükü | `test_girdi.py` |
| TC-SEC-05 XSS yükleri arayüzde çalışmaz | `../system/ui/test_ui.py::test_xss_calismaz` (çalışan sisteme karşı, Playwright) |
| TC-SEC-06 üretilen 30 pakette gizli değer yok | CI `guvenlik.yml`; yerelde `sh tools/gitleaks_tara.sh` |
| TC-SEC-07 kaba kuvvet kilidi | `test_erisim.py::test_kaba_kuvvet_kilidi` |
| TC-SEC-08 sahte JWT | `test_erisim.py::test_sahte_jwt` |
| TC-SEC-09 hata yanıtında sızıntı yok | `test_hata_sizintisi.py` |
