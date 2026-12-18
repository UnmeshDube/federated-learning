# Local setup

Tested on Windows with Python 3.14.4, PyTorch 2.13 CPU, Opacus 1.6.0,
Node 24 and Microsoft Edge. Install Python and Node, then run
` .\scripts\setup.ps1 ` and ` .\scripts\start.ps1 ` in the repository.
Setup uses .venv-app and rebuilds the web assets. The first launch generates
development keys. Keep .local private and outside Git.

| Browser port on 127.0.0.1 | Account | Key file |
|---|---|---|
| 9210 | admin | .local/0/admin |
| 9210 | researcher or viewer | .local/0/researcher or .local/0/viewer |
| 9211 | City General Hospital | .local/1/hospital |
| 9212 | Sunrise Medical Center | .local/2/hospital |
| 9213 | Green Valley Hospital | .local/3/hospital |
| 9214 | Metropolitan Healthcare | .local/4/hospital |
| 9215 | National Medical Institute | .local/5/hospital |

For example, use `Get-Content .local/1/hospital` in a private PowerShell
window, then paste the value into City General's login. Avoid screen sharing keys.
Sign out after use. Stop with `.\scripts\stop.ps1` between experiments.
Restart with `.\scripts\start.ps1`. Keep the existing databases and ledgers.

Docker Compose is an unverified alternative for a separate installation.
Use `docker compose up --build`, then `docker compose exec demo cat .local/0/admin`.
Stop with `docker compose down`. Never remove the persistent volume or
switch installations to reset spending on overlapping synthetic cohorts.
