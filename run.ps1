$ErrorActionPreference = 'Stop'
if (-not (Test-Path '.env')) { throw '.env not found. Run .\setup.ps1 first.' }
docker info *> $null
if ($LASTEXITCODE -ne 0) { throw 'Docker Engine is not running. Start Docker Desktop.' }
Write-Host 'Building and starting services...' -ForegroundColor Cyan
docker compose up --build -d
if ($LASTEXITCODE -ne 0) { throw 'Docker Compose failed. Run: docker compose logs --tail=150' }
$ready = $false
for ($i=0; $i -lt 30; $i++) {
  try {
    $w = Invoke-WebRequest 'http://localhost:3000' -UseBasicParsing -TimeoutSec 3
    $a = Invoke-RestMethod 'http://localhost:8000/health' -TimeoutSec 3
    if ($w.StatusCode -ge 200 -and $a.status -eq 'ok') { $ready=$true; break }
  } catch {}
  Start-Sleep -Seconds 3
}
if ($ready) {
  Write-Host 'System is running.' -ForegroundColor Green
  Write-Host 'Web: http://localhost:3000'
  Write-Host 'API: http://localhost:8000/health'
  Write-Host 'Docs: http://localhost:8000/docs'
} else {
  Write-Warning 'Health checks did not pass within 90 seconds.'
  docker compose ps
  Write-Host 'Logs: docker compose logs --tail=150'
}
