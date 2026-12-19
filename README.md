# Meridian | Federated healthcare research

Meridian lets you compare a hospital's own model with a model trained across
multiple hospitals. Run five simulated hospitals and a federation office on
one CPU machine, then register up to five more hospitals from **Overview**.

**Synthetic data only.** Each hospital trains in its own process and keeps
records in its local store. All processes share one OS account. Predictions
are experimental and have no clinical validation.

[Explore all features](docs/FEATURES.md) | [Five-minute walkthrough](docs/DEMO_GUIDE.md)

## Start the Windows demo

Use Python 3.14 and Node.js 24 for the tested setup. From the repository
root in PowerShell, run setup once, then start the services.

```powershell
.\scripts\setup.ps1
$env:DEMO_ACCESS_KEY = "123"
.\scripts\start.ps1
```

Keep the terminal open. Choose a role and enter **123** on a fresh demo.
Anyone with this key can sign in as admin. Keep the demo on localhost.

| Open in a browser | Account | Key file |
|---|---|---|
| [Federation office](http://127.0.0.1:9210) | admin, researcher, viewer | `.local/0/<role>` |
| [City General](http://127.0.0.1:9211) | hospital | `.local/1/hospital` |
| Other hospitals on ports 9212 through 9220 | hospital | `.local/<slot>/hospital` |

**Already launched before?** Existing accounts keep their keys. Read the
current key in a private second terminal, for example `Get-Content .local/0/admin`.
The launcher uses `DEMO_ACCESS_KEY` only when creating a store, including
new hospital slots. Leave it unset for independent random keys.

Stop with `.\scripts\stop.ps1`. Keep `.local` private and intact across
restarts. It holds credentials, studies and cumulative privacy spending.

### Docker Compose alternative

Run `docker compose up --build` and use the same browser links. Compose
defaults to `123` for new accounts and stores state in the `study-data`
volume. Stop with `docker compose down`. This path has not been verified
locally. A static frontend deployment alone cannot run the Python services.

## Try a study

1. Sign in as admin. Choose **Readmission**, ordinary FedAvg, three rounds
   and ten local steps. Invite the five hospitals.
2. Open each hospital from the office and accept under **Studies**.
   Refresh invitations in the office and start training.
3. Review each site's weight and the accepted model version. At City General,
   compare the published model with the study's matched local baseline.
4. Repeat with private training and the same cohort. Check cumulative
   spending under **Privacy**. Each new private training run costs budget.

See the [five-minute walkthrough](docs/DEMO_GUIDE.md) for fault simulation,
rollback and exports, or [setup](docs/SETUP.md) for all hospital addresses.

## What the demo measures

- **Predictive quality.** Compare logistic regression or a small neural
  network for 30-day readmission using ROC-AUC and Brier score. Compare
  linear regression or a neural network for length of stay using mean
  absolute error in days.
- **Privacy.** Opacus training supports configurable clipping and noise.
  The ledger tracks spending across studies and model rollbacks. Membership
  inference is a separate diagnostic and cannot establish a privacy guarantee.
- **Round integrity.** Meridian's custom runtime bounds updates and weights
  them by registered eligible training counts. Publication requires a strict
  majority of valid sites and independent synthetic validation. With two
  valid replies out of five, the previous model stays active.
- **Performance.** Health shows resource and transfer measurements. In the
  [Windows CPU benchmark](docs/EXPERIMENT_RESULTS.md), all 27 measured rounds
  passed. Mean round time rose from 0.415 seconds at three sites to 1.556
  seconds at ten sites.

Hospital RPC uses mutual TLS. Browser access uses loopback HTTP. The
coordinator sees individual updates. Secure aggregation is not implemented.
NVIDIA FLARE was [evaluated separately](docs/FEDERATED_LEARNING.md).

## Development

Run these commands from the repository root after setup.

```powershell
.\.venv-app\Scripts\python -m pytest tests -q
npm.cmd --prefix frontend run build
.\.venv-app\Scripts\python -m analytics.comparison
```

The optional Edge test `.\.venv-app\Scripts\python scripts/demo_test.py`
requires five connected hospitals. It creates studies and spends privacy budget.

- [Architecture](docs/ARCHITECTURE.md) and [API](docs/API_DOCUMENTATION.md)
- [Privacy boundaries](docs/PRIVACY_AND_SECURITY.md) and [open work](PROJECT_STATUS.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md) and [baseline audit](docs/EXISTING_CODE_AUDIT.md)
