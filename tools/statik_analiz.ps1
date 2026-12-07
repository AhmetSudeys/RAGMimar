# Statik analiz, PowerShell'den: Git Bash ile tools/statik_analiz.sh betiğini aynı argümanlarla çalıştırır.
# Kullanım: .\tools\statik_analiz.ps1 v1.0    veya    .\tools\statik_analiz.ps1 HEAD p18-sonra
$bash = Join-Path (Split-Path (Get-Command git).Source -Parent) "..\bin\bash.exe"
& $bash (Join-Path $PSScriptRoot "statik_analiz.sh") @args
exit $LASTEXITCODE
