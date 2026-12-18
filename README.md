# Federated healthcare research prototype

Run from this directory with Python 3.10+ and the standard library.
Tested on Python 3.14. All inputs are fixed synthetic changes.

```powershell
python -m unittest -v
python -c "from fedavg import Update, decide; rows = [Update(s,'r1',(x,)) for s,x in zip('ABD',(.1,.05,-.02))]; print(decide((.4,), 'r1', dict(A=400,B=600,C=800,D=1000,E=1200), rows, lambda old,new: True))"
```

A, B and D represent 2,000 eligible training patients. Their shares
are 20%, 30% and 50%. The weighted change is +0.025, taking the
illustrative parameter from 0.400 to 0.425. The example always approves
validation to isolate arithmetic. It measures no predictive improvement.

## Scope and design decisions

- [Project rules](AGENTS.md) require synthetic data and separate privacy
  and utility evidence. This function sees each site's full change.
  The site norm cap of 1.0 provides no patient privacy guarantee.
- [Architecture](Federated-Healthcare-Architecture.md) separates the
  hospital from the round owner. The next milestone is five synthetic
  cohorts with stable 80/20 patient splits and matched local and
  federated readmission models. Compare per-site ROC-AUC and calibration.
- [Technical design](Federated-Healthcare-Technical-Design.md) supplies
  the majority rule, whole-vector cap and registered weights. First valid
  reply wins. Conflicts are rejected. The caller must supply trusted
  identities, unique assignment IDs and validated layouts. Before use
  across processes, enforce authenticated manifests, deadlines, payload
  limits and durable decisions. Replace the example callback with a
  comparison on 1,000 independent cases using the task's tolerance.
- [FLARE evaluation](NVIDIA-FLARE-Research.md) proposes testing a runtime
  against this arithmetic. Vary reported steps and verify the same 0.425,
  then test restart recovery and provisioned mutual TLS before adoption.
  This module schedules no rounds and has no FLARE dependency.

Private training requires patient-level accounting and durable budget
reservations across tasks. Training, leakage tests, transport, storage
and the dashboard remain future work. No clinical use.
