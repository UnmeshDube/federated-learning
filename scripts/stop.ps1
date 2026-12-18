$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root '.venv-app\Scripts\python.exe'
$pattern = '^"?' + [regex]::Escape($python) + '"? -m backend\.main (?:[0-9]|10)$'
$targets = Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
    Where-Object { $_.CommandLine -match $pattern }
if ($targets) {
    $targets | ForEach-Object { Stop-Process -Id $_.ProcessId -ErrorAction SilentlyContinue }
}
