# Sistem testleri

Çalışan sisteme dışarıdan HTTP ile bağlanır; uygulama kodu import edilmez. CI'da çalışmaz.

```powershell
cd 03_Application
docker compose up -d --build
docker compose exec api python -m app.cli create-admin --email yonetici@ornek.com
docker compose exec api python -m app.cli create-admin --email kilit@ornek.com   # yalnızca TC-ST-11 için
$env:BASE_URL = "http://localhost:8080"
$env:RAGMIMAR_YONETICI_EPOSTA = "yonetici@ornek.com"; $env:RAGMIMAR_YONETICI_PAROLA = Read-Host
$env:RAGMIMAR_KILIT_EPOSTA = "kilit@ornek.com";       $env:RAGMIMAR_KILIT_PAROLA = Read-Host
pytest -m system --junitxml=test-results/sistem.xml
```

Yönetici bilgileri tanımlı değilse TC-ST-10 ve TC-ST-11 atlanır. TC-ST-11 kilit hesabını 15 dakika kilitler.
