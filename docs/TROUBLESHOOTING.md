# Troubleshooting

- Missing dashboard. Verify frontend/dist/index.html exists and restart after
  building. The server mounts assets at startup.
- Missing hospital. Check its browser port, connection toggle and certificate
  validity. Reconnect and refresh invitations. Accept from its own dashboard.
- Failed quorum. Check the frozen roster, withdrawn sites and rejected replies.
  A new attempt retains previous spending.
- Budget exhausted. Inspect the local ledger. Do not delete the database,
  reset the budget or quietly substitute ordinary training.
- Port conflict. Stop only this demo with scripts/stop.ps1. Check ports
  9210 through 9215 and 9311 through 9315 before restarting.
- Missing ledger or expired certificates. Stop training and recover the
  original ledger or reprovision transport credentials separately. Never
  recreate patient history to make a blocked run pass.
