# Privacy-Preserving Federated Healthcare Intelligence Network

## 1. What is the exact problem?

**Can several hospitals improve a shared model while keeping patient records local and protecting each person's privacy?**

The problem statement leaves the prediction task and model open. The proposed platform lets the operator choose both for each experiment. A **task** defines the question, the available inputs and what counts as a correct answer. A **model** is the mathematical method used to learn that answer.

Imagine a small hospital that sees very few readmissions. Its own data may contain too few examples for a model to learn useful patterns. Other hospitals have more examples, but the project rules out combining their patient records in a central database.

**Federated learning** lets each hospital train a copy of the same model. Training adjusts numbers called *weights* that determine how inputs affect a prediction. A coordinator combines the changes to those weights and sends the updated model back. Each cycle is one *round*.

The team must demonstrate three things.

1. **Usefulness.** Compare the shared model with each hospital's own model. Identify which hospitals benefit and which see worse performance.
2. **Privacy.** Show how each hospital keeps control of its records and protects each patient's identity. Measure what someone could infer about an individual because [model updates can reveal information about training records](https://www.nist.gov/blogs/cybersecurity-insights/privacy-attacks-federated-learning).
3. **Reliability.** Show what happens when a hospital goes offline or sends an invalid or harmful update.

## 2. Choosing the task and model

The same network can run any of the following proposed experiments. Each uses synthetic data.

| Task | What the model predicts | Model choice | How to judge it |
|---|---|---|---|
| Readmission within 30 days | At discharge, estimate the probability of an unplanned return. | Logistic regression or a small neural network | ROC-AUC measures how well the model ranks higher-risk cases. Higher is better. |
| Length of stay | At admission, estimate how many days the patient will spend in hospital. | Linear regression | Mean absolute error in days. Lower is better. |

**One task and one compatible model per federated run.** To compare the two readmission models, run each separately on the same patient splits. To switch to length of stay, start a new run with its own inputs, target, weights and metrics. A hospital can join several experiments. Their updates never mix.

**Why the input rules change.** Length of stay is known at discharge, so it can help predict a later readmission. At admission, that same value is the answer we are trying to predict. Including it as an input would give the model the answer in advance.

For the worked example, simulate five hospitals with 500, 750, 1,000, 1,250 and 1,500 patients. Each site reserves 20% of its patients for final testing. Each patient belongs to one hospital. The [technical design](Federated-Healthcare-Technical-Design.md#task-and-model-configuration) describes the proposed configurations and how to add another task.

## 3. Proposed architecture

```text
                 Choose task and model
                            |
             Check compatibility at each site
                            |
                   Central coordinator ---- Run history and models
      Model and run plan ↓  |  ↑ Updates and summary scores
                            |
      +----------+----------+----------+----------+
      |          |          |          |          |
  Hospital A     B          C          D          E
  Each site keeps its own data and trains locally.
```

| Component | Responsibility |
|---|---|
| Task and model catalog | Lists approved tasks, model choices, input rules, training settings, privacy controls and evaluation metrics. |
| Hospital client | Checks the selected configuration, prepares local data, trains the chosen model and evaluates it. Patient rows, labels and individual predictions stay here. |
| Communication layer | Uses [TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html) with mutual authentication. Each hospital and the coordinator verify each other's certificates before exchanging messages. |
| Coordinator | Locks the settings for the run, checks each update against them and combines only compatible contributions. It has no access to hospital storage. |
| Model store and audit log | Keep global versions, decisions and results separate by task, model and run. Discard individual updates after processing. |
| Dashboard | Lets an operator select a task, see compatible models, start comparisons and simulate failures. Viewers have read-only access. |

**Suggested tools.** Use Docker Compose to isolate each hospital's storage, PyTorch with [Opacus](https://opacus.ai/docs/faq) for local training, a FastAPI coordinator, SQLite for run history and Streamlit for the dashboard.

## 4. How a training run works

**Before round one**, the operator selects the task, model, hospitals and privacy settings. Each hospital confirms it can use the same input definitions, target, preprocessing rules and model structure. Resolve mismatches before starting. Changing any of these settings creates a new run.

1. **Send the model.** The coordinator sends every hospital the same weights, configuration identifier, round number and deadline.
2. **Train locally.** Each hospital assigns every patient a unique local index such as `P-0042` to organize records and keep training and test groups separate. The training dataset never includes real names or other direct identifiers. The model trains on clinical features and outcomes. The index never enters the model or leaves the hospital.
3. **Return the change.** Each hospital sends the changes to the selected model's shared weights, identified by run, configuration, round and starting model version.
4. **Check and combine.** The coordinator checks the identifiers and the expected number, shape and type of parameters. For the proposed models it uses [Federated Averaging (FedAvg)](https://proceedings.mlr.press/v54/mcmahan17a.html). Each accepted hospital's share equals its registered training count divided by the total training count of accepted hospitals.
5. **Validate and repeat.** The coordinator checks the candidate on independent synthetic cases for the selected task. It keeps the last accepted model when the candidate fails. The example allows up to 20 rounds.

**Worked example.** Suppose C goes offline and E sends an invalid update. A, B and D have 400, 600 and 1,000 training patients. They contribute 20%, 30% and 50% respectively. If they change one model weight by +0.10, +0.05 and −0.02, the combined change is **+0.025**. A starting weight of 0.40 becomes 0.425.

## 5. Privacy and failure handling

**Protect patient identities.** If a hospital needs to link an index back to a patient, it keeps that lookup table separate from the training data and restricts access to authorized staff. This practice is called [pseudonymization](https://ico.org.uk/media/for-organisations/guide-to-data-protection/guide-to-the-general-data-protection-regulation-gdpr/what-is-personal-data-1-0.pdf#page=7). It reduces the risk of identification but cannot guarantee anonymity.

**Protect individual patients.** Each hospital uses [differentially private training (DP-SGD)](https://arxiv.org/abs/1607.00133) in the private run. It caps each patient's contribution to a training step and adds calibrated random noise to the sum. This limits how much including one patient can change the distribution of training outputs.

**Track the privacy budget.** The hospital accounts for the same patients across rounds, retries that require new training, model changes and different tasks. Switching tasks never restores spent privacy budget. If a hospital cannot verify the remaining budget or support the requested protection, it declines private training. Report privacy loss (ε) at a fixed allowance (δ). [Lower ε at a fixed δ means stronger protection](https://doi.org/10.6028/NIST.SP.800-226).

**Define who can see updates.** The coordinator follows the protocol but can inspect each hospital's update. This enables individual checks. If the coordinator must see only the combined result, [secure aggregation](https://research.google/pubs/practical-secure-aggregation-for-privacy-preserving-machine-learning/) is an optional extension. It would require redesigning checks that depend on seeing individual updates.

| Incident | Proposed response |
|---|---|
| Hospital misses the deadline | Continue with at least three valid hospitals out of five. Otherwise keep the previous model and retry with a new round ID. |
| Unknown sender, duplicate or stale update | Reject it and log the reason. Accept one update per registered hospital per round. |
| Incompatible or malformed update | Reject the wrong task, model, input order, parameter layout or invalid numbers. Even two models with five weights can predict different outcomes. Limit the size of each valid change before averaging. |
| Candidate performs much worse | The readmission example allows at most a 5% rise in validation loss. The stay example allows at most 0.25 additional days of mean absolute error. A small harmful change could still pass. |

## 6. What the user should see in the demo

The operator selects a task and a compatible model, then starts three runs using the same local patient splits, model initialization and comparable training effort.

| Run | Question it answers |
|---|---|
| Local only | How well can each hospital do by itself? |
| Federated | How does collaboration change performance compared with local training? |
| Federated with differential privacy | Does the protected model still beat the local model? How does leakage change compared with ordinary federated training? |

Each hospital evaluates the three resulting models on the same local test patients and returns summary scores. The operator tests a disconnected hospital and a faulty update on a separate synthetic cohort. Finally, the operator switches tasks and verifies that the dashboard loads new input rules and metrics while preserving the previous run's history.

| Evaluation | What to show on the dashboard |
|---|---|
| Model quality | Show each hospital's change from local training and the average across hospitals. Compare ROC-AUC for readmission or error in days for length of stay. Keep unrelated tasks on separate charts. |
| Privacy leakage | For both federated models, test locally whether prediction errors reveal who was in training. Use equal numbers of training and held-out patients. A [membership inference](https://www.tensorflow.org/responsible_ai/privacy/tutorials/privacy_report) ROC-AUC near 0.5 means this test did about as well as guessing. It cannot prove zero leakage. Show ε and δ separately. |
| Communication and scale | Record total upload and download bytes, seconds per round and total runtime. Repeat with 3, 5 and 10 hospitals, keeping the workload per hospital comparable and requiring a majority to proceed. |
| Robustness | Compare completed rounds, rejected updates and model quality with and without failures. Confirm that unregistered clients cannot submit updates. |
| Convergence | Plot the task's validation metric by round and mark each rejected candidate. |

## 7. Assumptions and limits

- The examples use models with compatible numerical parameters for FedAvg. An additional model family needs a reviewed training and aggregation method before it appears in the catalog.
- Counts, round limits and acceptance thresholds are illustrative. No experiments have been run, and a shared model may perform worse at some hospitals.
- Only the private training mechanism has a privacy budget. The comparison runs and diagnostic reports use synthetic data. The budget does not cover the entire demonstration.
- A simulation cannot establish clinical safety, regulatory compliance or protection against a compromised hospital. A future validated model could help a qualified clinician prioritize follow-up reviews. The clinician remains responsible for interpreting the score and making care decisions.
