# Baseline audit at 7ed6c76

Python 3.14.4 with CPU torch 2.13 runs 13 unittest cases. No project
dependency manifest existed. Ruff and mypy live in .venv-check.
Ignore rules cover credentials, local records and models but need frontend
build and dependency exclusions.

| Source | Responsibility and tests | Decision and limits |
|---|---|---|
| cohorts.py | Synthetic episodes, stable partitions, validation and discharge transforms. Three tests cover these contracts. | Keep in hospital/datasets. Add persistent site ownership. No real imports. |
| fedavg.py | Registered counts, retries, quorum, norm bound, validation callback. Four tests include fixed arithmetic and failure. | Keep in federation/aggregation. Requires authenticated assignment binding, size checks and durable versions upstream. |
| readmission.py | Paired SGD, metrics and validation. Two tests cover replay, ties, suppression and rejection. | Move to ml/tasks. Separate site state from task operations for services. No DP. Pairwise AUC uses quadratic memory. |
| compare.py | Local experiment loop and JSON CLI. Four tests cover paired replay, rejection, missing metrics and settings. | Preserve in analytics as a research baseline. Use a separate service runtime for distributed trials. |
| test_*.py | Regression tests named for the modules above | Move intact into tests/unit and retarget mock path. |

No duplicate application modules found. Reuse sampling, transforms and
aggregation instead of duplicating them. The simulator shares memory and
trusts site names. Small-class suppression and clipping do not secure a
network or provide a formal privacy bound.
