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

Admin and hospital users can use Health > Rotate my access key. Enter the
current key and confirm to replace the role file. All sessions for that
key expire. The new key is never returned in an API response. Sessions
issued by older versions must sign in again. Avoid downgrading authentication
code while old sessions are unexpired.

To renew internal certificates, stop all services, run
`.venv-app\Scripts\python -m backend.rotate_tls` from the repository root,
restart and check connectivity. The command checks the local ports, stages
new certificate pairs and moves the previous set under .local/retired-*.
Protect retired files and dispose of them according to your key policy.
Do not restore compromised keys. This does not modify browser trust.

## Checkpoint recovery

Each new service.db has a service.checkpoint.db alongside it. Both must use
SQLite DELETE journals on local storage. An attached transaction writes both
the accountant history and its SHA-256 digest. Missing or inconsistent
checkpoints block training. Protect both files and back them up together
while services are stopped. A privileged operator replacing both copies can
defeat this check. This is not a hardware or remote trust anchor.

For an installation predating checkpoints, stop services, reconcile each
site's history against independent reservation records, and back up the
database. Only then use hospital.checkpoint.enroll(path) for each confirmed
legacy store. Never enroll a missing checkpoint to bypass a mismatch.
Downgrading writers would leave stale checkpoints. Stop training before
rollback and recover the latest verified pair without refunding spending.
