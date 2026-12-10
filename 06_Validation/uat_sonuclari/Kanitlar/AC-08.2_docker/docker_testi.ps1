$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
$log = Join-Path $PSScriptRoot "docker_build_log.txt"
"AC-08.2 Docker testi - $(Get-Date -Format 'dd.MM.yyyy HH:mm:ss')" | Out-File $log -Encoding utf8
function L($m){ $m | Tee-Object -FilePath $log -Append }
$base = "https://assume-occasions-designing-clark.trycloudflare.com/api/p/<proje-belirteci>"
try { Invoke-RestMethod -Method Post "$base/presets/1/apply" -ContentType "application/json" -Body "{}" | Out-Null; L "Sablon uygulandi (Turkce - Tamamen Yerel)" } catch { L "Sablon uygulama hatasi: $($_.Exception.Message)" }
try { Invoke-RestMethod -Method Post "$base/generate" -ContentType "application/json" -Body "{}" | Out-Null; L "Kod uretildi" } catch { L "Kod uretim hatasi: $($_.Exception.Message)" }
try {
  $r = Invoke-WebRequest "$base/download" -UseBasicParsing
  $cd = $r.Headers["Content-Disposition"]; L "Content-Disposition: $cd"
  $name = "paket.zip"; if ($cd -match 'filename="([^"]+)"') { $name = $Matches[1] }
  [IO.File]::WriteAllBytes((Join-Path $PSScriptRoot $name), $r.Content)
  L "ZIP indirildi: $name ($($r.Content.Length) bayt)"
} catch { L "ZIP indirme hatasi: $($_.Exception.Message)"; "BITTI EXIT=-1" | Out-File (Join-Path $PSScriptRoot "durum.txt"); exit 1 }
$src = Join-Path $PSScriptRoot "proje"
if (Test-Path $src) { Remove-Item $src -Recurse -Force }
Expand-Archive -Path (Join-Path $PSScriptRoot $name) -DestinationPath $src -Force
L "ZIP icerigi:"; Get-ChildItem $src -Recurse -File | ForEach-Object { L ("  " + $_.FullName.Substring($src.Length+1)) }
L "--- docker version ---"; docker version 2>&1 | ForEach-Object { L $_ }
Set-Location $src
L "--- docker build -t rag-projesi . ---"
$sw = [Diagnostics.Stopwatch]::StartNew()
docker build -t rag-projesi . 2>&1 | ForEach-Object { L "$_" }
$code = $LASTEXITCODE
L "--- docker build bitti: cikis kodu $code, sure $([int]$sw.Elapsed.TotalSeconds) sn ---"
docker image ls rag-projesi 2>&1 | ForEach-Object { L $_ }
"BITTI EXIT=$code" | Out-File (Join-Path $PSScriptRoot "durum.txt") -Encoding utf8
