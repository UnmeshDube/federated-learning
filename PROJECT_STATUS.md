# Federated healthcare implementation

Goal: demonstrate cross-site learning on synthetic data and measure benefit,
patient privacy expenditure and failure recovery through a browser.

Phase 0 | refactor/package-baseline | baseline 7ed6c76, 1c5bee3, 2cf2cb0

- [x] CPU baseline and audit. Python 3.14.4, PyTorch 2.13 CPU.
  All 13 unittest cases pass. Run python -m unittest and python compare.py.
- [ ] Package migration and regression verification
- [ ] Web services, sessions, independent hospital stores and local prediction
- [ ] Five hospitals, invitations, live FedAvg and registry
- [ ] Mutual TLS, Opacus accounting and leakage testing
- [ ] Task catalog, privacy comparisons and resilience
- [ ] Report downloads, demo, browser and restart tests

The existing architecture uses a single Python process. No service isolation
or DP exists. README links predate docs/. Docker and gh are absent from PATH.
Next move reusable modules into packages while preserving comparison output.
