$ErrorActionPreference = 'Stop'
Write-Host 'ED AI Organization - Setup' -ForegroundColor Cyan
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { throw 'Docker CLI not found. Install Docker Desktop.' }
docker info *> $null
if ($LASTEXITCODE -ne 0) { throw 'Docker Engine is not running. Start Docker Desktop first.' }
if (-not (Test-Path '.env')) {
  $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
  try {
    $a = New-Object byte[] 48
    $b = New-Object byte[] 64
    $rng.GetBytes($a); $rng.GetBytes($b)
  } finally { $rng.Dispose() }
  $pg = [Convert]::ToBase64String($a).TrimEnd('=').Replace('+','-').Replace('/','_')
  $jwt = [Convert]::ToBase64String($b).TrimEnd('=').Replace('+','-').Replace('/','_')
  @"
APP_ENV=development
POSTGRES_PASSWORD=$pg
JWT_SECRET=$jwt
ACCESS_TOKEN_MINUTES=30
FRONTEND_ORIGIN=http://localhost:3000
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
OPENAI_API_KEY=
"@ | Set-Content -Encoding ASCII '.env'
  Write-Host '.env created with random secrets.' -ForegroundColor Green
} else { Write-Host '.env exists; keeping it.' -ForegroundColor Yellow }
Write-Host 'Setup complete. Run .\run.ps1 next.' -ForegroundColor Green
