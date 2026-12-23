# Start MySQL, build the frontend if needed, then launch the backend. Use -Rebuild after editing the frontend.
param([switch]$Rebuild)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

function Assert-Success([string]$Step) {
    if ($LASTEXITCODE -ne 0) { throw "$Step failed (exit $LASTEXITCODE)" }
}

if (-not (Test-Path .env)) { throw 'Missing .env. Copy .env.example to .env and set the passwords.' }

docker compose up -d --wait
Assert-Success 'MySQL'

if (-not (Test-Path backend\.venv)) {
    python -m venv backend\.venv
    Assert-Success 'Create venv'
    backend\.venv\Scripts\python -m pip install -r backend\requirements.txt
    Assert-Success 'pip install'
}

if ($Rebuild -or -not (Test-Path frontend\dist)) {
    Push-Location frontend
    try {
        if (-not (Test-Path node_modules)) { npm install; Assert-Success 'npm install' }
        npm run build
        Assert-Success 'Frontend build'
    } finally { Pop-Location }
}

Set-Location backend
& .venv\Scripts\python -m app.main
