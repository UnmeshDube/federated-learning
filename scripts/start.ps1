$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
if (-not (Test-Path frontend/dist/index.html)) { throw 'Run scripts/setup.ps1 first' }
foreach ($port in (9210..9220) + (9311..9320)) {
    if ([Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners().Port -contains $port) {
        throw "Port $port already in use"
    }
}
Write-Host 'Open http://127.0.0.1:9210 when the services have started.'
& .venv-app/Scripts/python.exe -m backend.main
