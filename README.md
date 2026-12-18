# Meridian | Federated healthcare research

Train across five synthetic hospitals on a single CPU machine.
The browser demo compares local and shared models, exercises quorum and
shows the cumulative accounting cost of private model updates.

## Run on Windows

Use Python 3.14 and Node 24. From the repository root in PowerShell run

```powershell
.\scripts\setup.ps1
.\scripts\start.ps1
```

Open [the federation office](http://127.0.0.1:9210). On this machine
setup is complete. Use a second terminal to read your local key.

```powershell
Get-Content .local/0/admin
```

See [setup](docs/SETUP.md) for hospital keys, ports and shutdown.
Follow the [judge walkthrough](docs/DEMO_GUIDE.md). Only synthetic data
is supported. Do not expose these local services to other machines.

## Engineering guide

- [Architecture](docs/ARCHITECTURE.md) and [API](docs/API_DOCUMENTATION.md)
- [Training](docs/FEDERATED_LEARNING.md) and [privacy boundaries](docs/PRIVACY_AND_SECURITY.md)
- [Measured results](docs/EXPERIMENT_RESULTS.md) and [limitations](PROJECT_STATUS.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md) and [baseline audit](docs/EXISTING_CODE_AUDIT.md)

The reproducible non-private baseline remains available with
`python -m analytics.comparison` inside the application environment.
Use `python -m pytest tests` for the regression suite.
The browser test `python scripts/demo_test.py` requires Edge, live services
and five connected sites. It adds studies and consumes privacy budget.
