# NFR-11 kalıcılık testi (TC-IT-30). Docker Compose ile çalışan sisteme karşı yürür.
# Önce: cd 03_Application; docker compose up -d --build
# Yönetici parolası sorulur, hiçbir dosyaya yazılmaz.
param([string]$Eposta = $(Read-Host "Yönetici e-postası"))
$parola = Read-Host "Yönetici parolası" -AsSecureString
$env:RAGMIMAR_YONETICI_EPOSTA = $Eposta
$env:RAGMIMAR_YONETICI_PAROLA = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($parola))
Push-Location (Join-Path $PSScriptRoot "..\03_Application")
try {
    .\.venv\Scripts\python.exe -m pytest tests/integration/test_kalicilik.py -m slow -v
} finally {
    Remove-Item Env:RAGMIMAR_YONETICI_PAROLA
    Pop-Location
}
