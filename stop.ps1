$ErrorActionPreference = 'Stop'
docker compose down
if ($LASTEXITCODE -ne 0) { throw 'docker compose down failed.' }
Write-Host 'Stopped. Database volumes were preserved.' -ForegroundColor Green
