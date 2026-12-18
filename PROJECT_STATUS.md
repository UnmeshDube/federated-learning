# Meridian project status

Goal: measure collaborative prediction, disclosure and recovery on synthetic
hospital cohorts. Phase 10 verification in progress. Branch docs/demo-handoff.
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
  Nineteen tests passed, Ruff and mypy passed, Vite and TypeScript built.
- [ ] Wider browser regression, deployment hardening and credential rotation.
- [ ] Durable tamper detection, site-specific budgets, configurable clipping
  and private optimization at equal spending. No secure aggregation.
- [ ] Live registration beyond the fixed roster, configurable synthetic data
  quality and IID profiles, end-to-end FLARE evaluation and scale benchmarks.
- [ ] Full audit and resource dashboards, error handling, stronger payload
  contracts, timeout and failure tests. Some faults are coordinator injections.
- [ ] Docker verification. Docker and GitHub CLI unavailable on this machine.

Use scripts/setup.ps1 once and scripts/start.ps1 to launch. See README.md.
The failed initial certificate test left one invitation without recipients.
Use Refresh invitations to retry. Next verify private recovery across errors,
including the gap between durable reservation and the displayed snapshot.
Use only on a trusted developer machine. The local OS account controls all
stores and credentials. Browser HTTP is loopback only.
