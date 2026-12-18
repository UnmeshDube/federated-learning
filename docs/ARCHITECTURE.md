# Deployment boundaries

```mermaid
flowchart LR
  A[Office browser] --> C[Office FastAPI 9210]
  C --> D[(Study registry)]
  C -->|mTLS| H[Hospital worker 9311 to 9315]
  B[Hospital browser] --> S[Site FastAPI 9211 to 9215]
  H --> L[(Site SQLite and privacy ledger)]
  S --> L
  H --> T[Local CPU training]
  S --> T
```

One office process and five site processes run on loopback. Each serves the
same React build. The site generates its deterministic patient rows in memory.
SQLite holds settings, sessions, study snapshots, model states and accounting.
The office contacts each worker sequentially. The UI polls every 2.5 seconds.
No central route proxies local training data or individual inference.
All processes share a developer OS account. This is application separation,
not filesystem isolation against a compromised process.
