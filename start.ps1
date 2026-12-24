# Start MySQL, build the frontend if needed, then launch the backend. Use -Rebuild after editing the frontend.
param([switch]$Rebuild)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

function Assert-Success([string]$Step) {
    if ($LASTEXITCODE -ne 0) { throw "$Step failed (exit $LASTEXITCODE)" }
}

# Install only when the dependency file changed or the last install did not finish
function Install-Dependencies([string]$File, [string]$Marker, [scriptblock]$Install) {
    $installed = if (Test-Path $Marker) { "$(Get-Content $Marker -Raw)".Trim() }
    if ($installed -eq (Get-FileHash $File).Hash) { return }
    & $Install
    # Hash again because npm may rewrite the lock file
    Set-Content $Marker (Get-FileHash $File).Hash -Encoding ascii
}

if (-not (Test-Path .env)) { throw 'Missing .env. Copy .env.example to .env and set the passwords.' }

docker compose up -d --wait
Assert-Success 'MySQL'

Install-Dependencies backend\requirements.txt backend\.venv\.installed {
    if (-not (Test-Path backend\.venv\Scripts\pip.exe)) {
        python -m venv backend\.venv
        Assert-Success 'Create venv'
    }
    backend\.venv\Scripts\python -m pip install -r backend\requirements.txt
    Assert-Success 'pip install'
}

if ($Rebuild -or -not (Test-Path frontend\dist)) {
    Push-Location frontend
    try {
        Install-Dependencies package-lock.json node_modules\.installed { npm install; Assert-Success 'npm install' }
        npm run build
        Assert-Success 'Frontend build'
    } finally { Pop-Location }
}

Set-Location backend
& .venv\Scripts\python -m app.main
