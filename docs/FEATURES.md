# Meridian feature guide

Meridian runs a federation office and five to ten simulated hospitals on one
computer. Use synthetic data only. Start with the [setup guide](SETUP.md)
or follow the [five-minute demo](DEMO_GUIDE.md).

## Choose an account

| Account | What you can do |
|---|---|
| Admin | Register hospitals, invite participants, control studies, simulate failures, restore model versions and inspect the office audit log. |
| Researcher or viewer | Review office status, study results, comparisons and reports. Both roles have read-only access to studies. |
| Hospital | Manage participation, train and evaluate locally, make predictions, set a privacy ceiling and inspect the site's audit log. |

The office runs on port 9210. Each hospital has its own browser address,
process and SQLite store. Open hospital links from **Overview**. A shared
demo key lets anyone who knows it sign in as admin.

## Explore a hospital

- **Overview** shows connectivity, local sample counts, the 80/20 patient
  split and scaled feature means. Disconnect and reconnect the site to test
  participation. The five starting populations range from 500 to 1,500.
- **Training** fits a standalone model locally. Review its metrics before
  joining a federation.
- **Studies** lets the hospital accept or decline an invitation. After
  publication, compare the global model against the paired local baseline.
  Use this baseline for comparisons since standalone training can use a
  different schedule.
- **Prediction** accepts four normalized inputs between 0 and 1. Choose a
  local model or a published study model. Predictions stay at the hospital
  and have no clinical validation.

| Task | Model choices | Results to compare |
|---|---|---|
| 30-day readmission | Logistic regression or small neural network | ROC-AUC (higher is better) and Brier score (lower is better) |
| Length of stay | Linear regression or small neural network | Mean absolute error in days (lower is better) |

## Run a federation study

1. **Register sites.** In office **Overview**, add up to five hospitals
   with 500 to 2,000 patients each, in increments of 125. New sites start
   automatically. Select them explicitly for future studies.
2. **Configure the study.** Select participants, model, 1 to 20 rounds,
   1 to 200 local steps, learning rate and a 1 to 60 second round deadline.
   Choose site-specific or shared distributions, set a synthetic seed and
   optionally shift readmission log odds.
3. **Choose training.** Use ordinary FedAvg, private training with noise
   multiplier 1.5 or 2, or synthetic pretraining followed by private training
   at 1.5. Private clipping norms are 0.5, 0.75 and 1.
4. **Invite and run.** Refresh responses after hospitals accept. Start,
   pause or stop after a round, or resume a paused study. Each study keeps
   its own configuration, roster and model history.
5. **Review decisions.** Check participation shares, rejected replies,
   validation scores and model versions after each attempt. Restore an
   earlier accepted version if needed.

### When does a model get published?

Meridian checks the assignment, model layout, deadline and finite values.
It counts each valid hospital once, caps the norm of its change at 1 and
weights it by its registered training population among valid contributors.
A strict majority must participate. Two valid replies out of five leave the
previous version active.

The candidate is evaluated on 1,000 independent synthetic cases. Readmission
cross-entropy may rise by at most 5%, or stay error by at most 0.25 days.
Only accepted candidates advance the version. The [runtime notes](FEDERATED_LEARNING.md)
explain the custom coordinator and the separate NVIDIA FLARE evaluation.

## Compare privacy and performance

- **Research** compares matched private studies. Keep the task, model,
  cohort, roster and training schedule fixed when testing pretraining.
- **Privacy** shows reserved training mechanisms and cumulative epsilon.
  Set a hospital ceiling from 0 to 8. Opacus clips one contribution per
  synthetic patient and adds noise. The accountant uses delta of 0.000001.
- The hospital reserves spending before training. An identical cached retry
  avoids new training. A restart, new task or model rollback does not refund
  spending. A separate checkpoint detects a single ledger file rollback.
- Membership inference is a local leakage diagnostic. A near-chance score
  cannot prove privacy. Accounting covers private training updates only.

## Test failures and inspect results

| View | What to try |
|---|---|
| Security | Simulate offline, slow or timed-out sites, insufficient quorum, exhausted budgets or corrupted labels. |
| Security | Inject duplicate, stale, incompatible, incorrectly shaped, nonfinite or extreme updates. Some cases are simulated at the coordinator. |
| Studies | Inspect validation charts, round duration, payload bytes and site weights. Download JSON, CSV or a model card, or print to PDF. |
| Health | Check process CPU, memory and transfer metrics. Admins and hospitals can rotate their own access keys, invalidating prior sessions. |
| Audit | Review up to 200 recent service events and download the log as JSON. |

Internal hospital requests use mutual TLS and restricted message fields.
Browser traffic uses localhost HTTP. The coordinator sees individual updates,
and one OS account controls all stores. Secure aggregation and distributed
noise are outside the current implementation.

See [measured results](EXPERIMENT_RESULTS.md), [privacy boundaries](PRIVACY_AND_SECURITY.md)
and [open work](../PROJECT_STATUS.md).
