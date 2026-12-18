# Meridian project status

The Windows synthetic demo runs on the stacked review branches through
`test/flare-trial`. Run scripts/setup.ps1 once, then scripts/start.ps1.
Open http://127.0.0.1:9210 and follow docs/DEMO_GUIDE.md. Use
scripts/stop.ps1 for shutdown. Preserve site databases and checkpoints.

## Verified

- Edge sign-in, five connected primary hospitals after restart, role checks,
  local and global models, audit export, CSV and health views.
- Two tasks and four model choices, invitations, weighted FedAvg, strict
  majority, independent validation, version history and rollback.
- Private training, cumulative RDP reservations, single-file rollback
  detection and matched synthetic pretraining runs. Both ledger files
  remain under one OS account. Joint rollback is outside this check.
- Configurable seed, IID and shifted cohorts, learning rate and clipping.
  See docs/EXPERIMENT_RESULTS.md for measured outcomes and limitations.
- Separate scale demo with enrollment up to ten hospitals, process metrics,
  27 accepted benchmark rounds, timeout, duplicate and quorum checks.
- Access key rotation and mutual TLS certificate renewal on the isolated
  demo. A retired certificate failed authentication.
- 30 pytest tests passed. Ruff, mypy, TypeScript and Vite passed.
- FLARE 2.9.1 controller weighting changed with reported optimizer steps.
  Keep the custom runtime. See docs/FEDERATED_LEARNING.md for reproduction.

## Open work

- Provisioned FLARE transport and recovery evaluation. Windows simulator
  workspace cleanup failed. Docker deployment was not exercised.
- Separate OS identities and browser HTTPS before any remote use. Browser
  access is loopback HTTP. Only internal hospital RPC uses mutual TLS.
- Concurrent process interruption stress, configurable missingness and
  repeated private comparisons. Some fault cases use coordinator injection.
- Secure aggregation, distributed noise and adaptive clipping remain
  research work. The coordinator sees individual site updates.

Use synthetic records only. No clinical validation is claimed.
