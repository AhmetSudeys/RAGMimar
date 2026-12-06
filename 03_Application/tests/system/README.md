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
playwright install chromium   # arayüz testleri için, bir kez (paket requirements-dev.txt içinde)
pytest -m "system and not slow" --junitxml=test-results/sistem.xml
pytest -m slow tests/system/test_docker_build.py       # TC-ST-20, uzun sürer, Docker ister
```

Arayüz testleri (`ui/test_ui.py`) her adımın ekran görüntüsünü `05_Dynamic_Testing/kanit/ui/` altına yazar.
TC-ST-19 test bileşenini bir projede kullanıp sildiği için katalogda pasif bir test bileşeni kalır.

Yönetici bilgileri tanımlı değilse TC-ST-10 ve TC-ST-11 atlanır. TC-ST-11 kilit hesabını 15 dakika kilitler.
