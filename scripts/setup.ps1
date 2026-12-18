$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
if (-not (Test-Path .venv-app/Scripts/python.exe)) {
    python -m venv .venv-app
    if ($LASTEXITCODE) { throw 'Python environment creation failed' }
}
$deps = & .venv-app/Scripts/python.exe -c "import tomllib; print(*tomllib.load(open('pyproject.toml','rb'))['project']['dependencies'],sep=chr(10))"
if ($LASTEXITCODE) { throw 'Use Python 3.11 or newer' }
& .venv-app/Scripts/python.exe -m pip install @deps playwright pytest
if ($LASTEXITCODE) { throw 'Python dependency installation failed' }
npm.cmd --prefix frontend ci
if ($LASTEXITCODE) { throw 'Frontend installation failed' }
npm.cmd --prefix frontend run build
if ($LASTEXITCODE) { throw 'Frontend build failed' }
