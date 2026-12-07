# v1.0 elle yürütme formu

RAGMimar

Hazırlayanlar: Ahmet Sudeys Soylu, Hakan İslam Özdoğan

Sürüm: v1.0, 7 Aralık 2026

v1.0 yürütmesinde Not Run kalan testler ve nasıl tamamlanacakları. Sonuç `elle_sonuclar_v1.0.yaml` dosyasına yazılır, ardından `py -3.11 tools/xlsx/sonuc_isle.py v1.0` çalıştırılır. Sonuç uydurulmaz; yürütülmeyen test Not Run kalır.

## Yönetici hesabı gerektiren sistem testleri: TC-ST-10, TC-ST-11, TC-ST-19

Durum: 7 Aralık 2026, 13:41, sunucuda yönetici hesaplarıyla çalıştırıldı; 21 sistem testinin 21'i geçti, üçü de Pass. Aşağıdaki adımlar tekrar çalıştırmak içindir.

Bu testler otomatiktir; ilk v1.0 yürütmesinde yönetici bilgisi tanımlı olmadığı için atlanmıştı. Sunucuda iki yönetici hesabı gerekir: asıl hesap ve yalnızca kilitleme testi için ikinci bir hesap. TC-ST-11 ikinci hesabı 15 dakika kilitler. TC-ST-19 katalogda pasif bir test bileşeni bırakır.

1. Kilit testi hesabını sunucuda açın (parolayı siz girersiniz):
   `ssh -t opc@92.5.31.135 "cd ~/ragmimar/03_Application && sudo docker compose -p ragmimar -f docker-compose.yml -f docker-compose.sunucu.yml exec api python -m app.cli create-admin --email kilit@ragmimar.test"`
2. PowerShell'de, `03_Application` klasöründe:
   ```powershell
   $env:BASE_URL = "<UAT_Erisim.md'deki adres>"
   $env:RAGMIMAR_YONETICI_EPOSTA = "<yönetici e-postası>"; $env:RAGMIMAR_YONETICI_PAROLA = Read-Host -MaskInput
   $env:RAGMIMAR_KILIT_EPOSTA = "kilit@ragmimar.test";   $env:RAGMIMAR_KILIT_PAROLA = Read-Host -MaskInput
   pytest -m "system and not slow" --junitxml=../05_Dynamic_Testing/sonuclar/v1.0/sistem.xml
   ```
3. Bu XML önceki sistem sonucunun yerine geçer; `sonuc_isle.py v1.0` yeniden çalıştırılır. elle_sonuclar dosyasına bir şey yazmaya gerek yoktur.

## TC-IT-30 veri kalıcılığı (NFR-11)

Docker ve yönetici hesabı gerektirir; yerel Docker Compose ortamında çalıştırılır: `tools/kalicilik_testi.ps1`. Çıktı `05_Dynamic_Testing/kanit/` altına kaydedilir ve elle_sonuclar dosyasındaki TC-IT-30 kaydı gerçek sonuçla güncellenir.

| Alan | Değer |
|---|---|
| Tarih | |
| Komut ve commit | |
| Gerçek sonuç | |
| Durum | |
| Kanıt dosyası | |

## TC-US-01 kullanılabilirlik (NFR-09)

Ekip dışından en az 3 gerçek katılımcıyla yapılır (Y-22). Materyaller `06_Validation/kullanilabilirlik/` altındadır: görev metinleri, gözlemci formu, bilgilendirme ve onay metni. Sonuçlar `sonuclar.yaml` dosyasına girilir ve `py -3.11 tools/xlsx/kullanilabilirlik.py` ile özetlenir; çıkan Pass veya Fail TC-US-01 kaydına yazılır.

| Alan | Değer |
|---|---|
| Tarih | |
| Katılımcı sayısı | |
| Tamamlama oranı | |
| G1, G2, G3 medyan süre | |
| Durum | |
| Kanıt | `06_Validation/kullanilabilirlik/Kullanilabilirlik_Sonuclari.xlsx` |
