# TC-ST-20, AC-08.2: 3 hazır şablondan üretilen paketlerde docker build çalıştırır.
# Kullanım: powershell -File tools\uretilen_kod_docker_dogrula.ps1 [-Sablon yerel|bulut|minimum] [-Python python]
param([string]$Sablon = "", [string]$Python = "python")
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("ragmimar_docker_" + [guid]::NewGuid().ToString("N"))
$kanit = Join-Path $repo "05_Dynamic_Testing\kanit"
New-Item -ItemType Directory -Force $kanit | Out-Null
& $Python (Join-Path $repo "tools\uretilen_kod_docker_hazirla.py") $tmp $Sablon
if ($LASTEXITCODE -ne 0) { exit 1 }
$sonuc = 0
foreach ($dizin in Get-ChildItem $tmp -Directory) {
    $dosya = Join-Path $kanit ("docker_build_" + $dizin.Name + ".txt")
    $onceki = $ErrorActionPreference; $ErrorActionPreference = "Continue"
    docker build -t ("ragmimar-uretilen-" + $dizin.Name) $dizin.FullName *> $dosya
    $kod = $LASTEXITCODE
    $ErrorActionPreference = $onceki
    Add-Content -Path $dosya -Value "Cikis kodu: $kod" -Encoding utf8
    Write-Host ($dizin.Name + ": docker build cikis kodu " + $kod)
    if ($kod -ne 0) { $sonuc = 1 }
}
Remove-Item -Recurse -Force $tmp
exit $sonuc
