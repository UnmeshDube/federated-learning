# Trust model

Use synthetic data exclusively. Local list positions identify one episode per
patient and never enter the four model features. The split is stable for
fixed seed, site and size. Predictions and membership scores stay local.
The office sees individual model changes, training counts and spending.
Secure aggregation and distributed noise are absent.

Each hospital serializes RPC training. For add/remove adjacency on a fixed
training partition, Opacus clips one gradient per patient at norm 1 and
adds noise at the selected multiplier. Each step samples independently
with probability 0.05. The RDP ledger reserves the block before fitting at
delta 1e-6 and cumulative epsilon limit 8 across all tasks. Local baselines
and diagnostics are outside the mechanism. A repeated identical assignment
uses its cached result. Interrupted reservations can overcount. The displayed
epsilon is recomputed from the ledger. Lowering the local ceiling blocks
future reservations over that ceiling without changing spent epsilon. No guarantee
covers resplitting after population changes, non-private releases, arbitrary
code execution, database tampering, or the entire demonstration.

Browser traffic is HTTP on loopback. The internal RPC requires paired
certificates with separate trust roots and 30-day validity. A local developer
can access all key files. Use a trusted machine. Deployment needs isolated
secrets, browser HTTPS, hardening, tamper resistance and independent review.
