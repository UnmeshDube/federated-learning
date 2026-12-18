# Measured synthetic experiments

Windows CPU, Python 3.14.4, PyTorch 2.13 CPU and Opacus 1.6.0.
The relocated CLI reproduced mean paired ROC-AUC change +0.096303 over
seeds 42 to 46, 20 rounds of 10 steps. Cohort means ranged from +0.0492
to +0.1484. Sixteen of 25 site comparisons improved. The worst fell 0.1038.

The browser studies below each used three rounds of ten steps, learning
rate 0.1, seed 42 for site data and 100042 for independent validation.
Each site used the same fixed 80/20 patient split. Values are single trials.
Byte counts are observed successful RPC request and response bodies for
study operations, excluding polling, headers, handshakes and retransmissions.

| Study | Active sites | Final validation | Bytes | Cumulative epsilon |
|---|---:|---:|---:|---:|
| Readmission logistic | 5 | 0.5825 cross-entropy | 9597 | Unaccounted |
| Private logistic, noise 1.5 | 5 | 0.5817 cross-entropy | 9864 | 1.3787 |
| Stay linear, malformed first update at each round | 4 valid | 4.4563 days MAE | 9682 | Unaccounted |
| Pretrained private logistic, noise 1.5 | 4 | 0.5413 cross-entropy | 9984 | 1.7492 |

The fifth hospital was offline in the pretrained run. Its ledger remained at
1.3787. The other four retained 1.7492 after restart. Differences in
participation and cumulative spending preclude an optimization claim.
At City General, on 100 held-out patients in the pretrained study, global
ROC-AUC was 0.4871 vs local 0.4492 and Brier was 0.1576 vs 0.1509.
Global recall was zero at threshold 0.5. Membership loss AUC was 0.5379.
These results do not establish predictive usefulness or patient privacy.

In another study with three invited hospitals, the first round published
version 1 at validation loss 0.6289. After pause and two withdrawals, the
resumed attempt failed quorum and retained the exact same version and loss.

## Matched privacy trial and CPU scaling, December 19

Edge ran two five-site synthetic IID studies on seed 42. Both used logistic
readmission, zero initialization before any pretraining, learning rate 0.1,
three rounds of ten private steps per site, Poisson probability 0.05,
patient clip 0.5 and noise multiplier 1.5. One arm added 200 public synthetic
steps on seed 671345. Final independent validation cross-entropy was 0.5635
for standard DP and 0.5469 after pretraining. The paired change was -0.01660.
Only one pair was measured. No test-score or general improvement claim follows.
At delta 1e-6 each isolated RDP schedule costs epsilon 1.3787. Accounting
composed both trials with earlier releases. Cumulative epsilon became 2.3322
at sites 1 through 4 and 2.0599 at site 5. These are update-only estimates.

### Scale procedure

Use an isolated working directory, the same Windows CPU environment as above,
and no other demo on the ports. Register five extra sites with 1000 patients
each, named Benchmark Site 6 through Benchmark Site 10. From the directory
holding this demo's .local run scripts/scale_demo.py via its absolute path.
It creates ordinary studies only. Keep benchmark stores separate from the demo.
Numerical thread pools were limited to one per process. A ten-site warmup on
seed 9000 preceded seeds 9001 to 9003. Each configuration used synthetic IID
readmission, 3 rounds of 10 steps per site, 5% sampling and a 60 s deadline.
Sites 1/3/5, 1 through 5 and 1 through 10 average 800 training patients each.
All 27 measured rounds were accepted. Ranges span nine rounds per row.

| Sites | Mean s (min to max) | Mean upload B | Mean download B | Office CPU s | Office RSS MiB |
|---|---|---:|---:|---:|---:|
| 3 | 0.415 (0.264 to 0.739) | 614 | 1246 | 0.123 | 360.8 |
| 5 | 0.733 (0.520 to 1.239) | 1020 | 2095 | 0.165 | 361.5 |
| 10 | 1.556 (0.997 to 1.998) | 2043 | 4307 | 0.352 | 362.4 |

Bytes are successful training RPC JSON bodies per round, excluding headers,
TLS, invitations, final distribution and failed requests. Process CPU may
include polling. RSS is sampled, not peak. Collection is sequential.
On seed 9004 a timed-out site left four valid replies, a duplicate was counted
once and the two-of-five trial retained version 0. The latter two scenarios
inject faults at the coordinator. Browser CSV agreed with the Health display.
