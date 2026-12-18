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
