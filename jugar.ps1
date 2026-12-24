# Arranca todo y abre el juego en el navegador.
# Uso:  .\jugar.ps1            (recompila la app solo si hace falta)
#       .\jugar.ps1 -Compilar  (recompila siempre)
param([switch]$Compilar)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$flutter = (Get-Command flutter -ErrorAction SilentlyContinue).Source
if (-not $flutter) { $flutter = "$env:USERPROFILE\flutter\bin\flutter.bat" }

if ($Compilar -or -not (Test-Path mobile\build\web\main.dart.js)) {
    Push-Location mobile
    & $flutter build web --release --no-web-resources-cdn
    Pop-Location
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo compilar la app' }
}
docker compose up -d --build
if ($LASTEXITCODE -ne 0) { throw 'No se pudo iniciar Docker. ¿Está abierto Docker Desktop?' }
# Al recompilar se recrea la carpeta: nginx debe volver a montarla.
docker compose restart web
Start-Process 'http://localhost:8090'
