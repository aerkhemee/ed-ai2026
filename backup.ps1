$ErrorActionPreference = 'Stop'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
New-Item -ItemType Directory -Force -Path 'backups' | Out-Null
$target = "backups/edai-$stamp.sql"
docker compose exec -T db pg_dump -U edai -d edai --no-owner --clean --if-exists | Out-File -FilePath $target -Encoding utf8
if ($LASTEXITCODE -ne 0) { Remove-Item $target -ErrorAction SilentlyContinue; throw 'pg_dump failed. Check database logs.' }
Write-Host "SQL backup created: $target" -ForegroundColor Green
