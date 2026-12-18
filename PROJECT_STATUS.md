# Meridian project status

Goal: measure collaborative prediction, disclosure and recovery on synthetic
hospital cohorts. Phase 10 verification in progress. Branch feat/site-audit.
Audit commits 5a9e62e and 7ce41e9 follow the verified a858efc transport fix.
b7cbe97 makes durable reservations authoritative for display.
Relevant commits include 41d6596, deac406, 9c6f9c7, 9b3fb42 and 849afde.

- [x] Audit and migration. CPU CLI reproduced the five-cohort baseline.
- [x] Six FastAPI processes, React views, four account roles, persistent SQLite
  state, independent service keys and authenticated hospital RPC.
- [x] Five hospital populations, local models, global inference and metrics.
- [x] Invitations, selectable roster, pause, resume, weighted FedAvg, quorum,
  independent validation, version history and rollback.
- [x] Two tasks with four model choices, private training, cumulative RDP,
  membership diagnostic and independent synthetic pretraining.
- [x] Validation plots, CSV, model card, JSON and print-to-PDF workflow.
- [x] Windows launch, shutdown and restart. Edge observed 5/5 connected.
  Twenty-two tests passed, Ruff and mypy passed, Vite and TypeScript built.
- [ ] Wider browser regression, deployment hardening and credential rotation.
- [ ] Durable tamper detection, configurable clipping
  and private optimization at equal spending. No secure aggregation.
- [ ] Live registration beyond the fixed roster, configurable synthetic data
  quality and IID profiles, end-to-end FLARE evaluation and scale benchmarks.
- [x] Audit export and role enforcement verified in Edge and through the API.
  An oversized authenticated RPC returned 413. Four valid sites published a
  49-parameter model when one simulated change contained nonfinite values.
- [ ] Resource dashboards, interruption stress tests and complete failure
  coverage. Some faults are coordinator injections.
- [ ] Docker verification. Docker and GitHub CLI unavailable on this machine.

Use scripts/setup.ps1 once and scripts/start.ps1 to launch. See README.md.
The failed initial certificate test left one invitation without recipients.
Use Refresh invitations to retry. The privacy panel supports site ceilings and shows reserved mechanisms.
Next verify interruption handling under concurrent load. GitHub credentials
were unavailable for the audit push. Check remote status before publishing.
Use only on a trusted developer machine. The local OS account controls all
stores and credentials. Browser HTTP is loopback only.
