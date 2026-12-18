# NVIDIA FLARE for a federated healthcare network

**Research and architecture recommendation** · 18 December 2026 · Five simulated hospitals · Synthetic data only

**Recommendation.** Use NVIDIA FLARE to run the federated training jobs. Keep the project's task catalog, patient privacy controls, model acceptance rules and comparison dashboard. First verify that the selected FLARE workflow gives each hospital its intended weight, accepts a round only with at least three valid hospitals and rejects incompatible updates. Those checks determine whether it is a good fit.

This is a proposed alternative to the custom coordinator in the [technical design](Federated-Healthcare-Technical-Design.md). It leaves the [original architecture](Federated-Healthcare-Architecture.md) available for comparison. The review covers [FLARE 2.9.1](https://github.com/NVIDIA/NVFlare/releases/tag/2.9.1), listed on [PyPI](https://pypi.org/project/nvflare/2.9.1/) on 12 November 2026. No software was installed and no project benchmarks were run.

## 1. What FLARE does

**NVIDIA Federated Learning Application Runtime Environment** is an open-source Python framework for coordinating machine learning across organizations. In our case, each hospital has a FLARE client and its own patient records. The server distributes a model and a training task. Each client trains locally and sends back an approved update. The server combines compatible updates and starts another round. [NVIDIA's architecture guide](https://nvflare.readthedocs.io/en/2.9.1/system_architecture/system_architecture.html) describes the server, clients and components that run this process.

The operator still chooses the question. In one job the hospitals might estimate 30-day readmission risk using logistic regression. In another, they might predict length of stay using linear regression. Each model has five parameters in our examples. The numbers mean different things, so **the two jobs must never share an aggregate**. FLARE handles job execution. Our application defines which task, model, inputs and output units belong together.

### What the evidence says

| Evidence | Finding | Implication for this project |
|---|---|---|
| [2025 computational pathology study, experiment 2A](https://pmc.ncbi.nlm.nih.gov/articles/PMC12357140/) | Three clients and a server operated across four countries. The federated tumor segmentation model generalized best across the test sets. On the dermatology cohort, its own local model led by **0.11 mean F1**. | A higher network average can coexist with a worse outcome for one site. Show the worst site change and how many hospitals improved. |
| [Same study, table 3b](https://pmc.ncbi.nlm.nih.gov/articles/PMC12357140/) | Increasing local epochs from 5 to 20 raised average tumor segmentation F1 from 0.67 to 0.75. The experiment took 25.2 days instead of 10.3. These were large imaging jobs. | Measure training time alongside quality. Our small tabular models need their own timing measurements. |
| [CMU–NVIDIA biomedical hackathon report](https://aws.amazon.com/blogs/publicsector/federated-learning-for-biobank-data-at-the-cmu-nvidia-hackathon/) | The FedGen team used FLARE, synthetic data distributed across virtual sites and local logistic regression. | This is a close precedent for our demonstration format. It establishes feasibility of that workflow, without validating our healthcare predictions. |

## 2. What FLARE would change in our architecture

```text
             OUR APPLICATION                         RESPONSIBILITY
  ┌───────────────────────────────────────┐
  │ Streamlit dashboard and task catalog  │    Select task and view results
  └───────────────────┬───────────────────┘
                      │ approved experiment
  ┌───────────────────▼───────────────────┐
  │ FastAPI service and SQLite history    │    Save settings and decisions
  └───────────────────┬───────────────────┘
                      │ submit and monitor a FLARE job
  ┌───────────────────▼───────────────────┐
  │ FLARE server and workflow controller  │    Run rounds and collect replies
  │ Custom aggregation and validation     │    Check and publish the model
  └───────────────────┬───────────────────┘
                      │ mutual TLS in the provisioned test
      ┌───────┬───────┼───────┬───────┐
      ▼       ▼       ▼       ▼       ▼
      A       B       C       D       E        One FLARE client per hospital
      │       │       │       │       │
    Local   Local   Local   Local   Local      Private data and local ledgers
```

**Use one service to control each round.** Let the FLARE server own round scheduling and communication. FastAPI would submit approved jobs and read results through the FLARE API. Retire the custom hospital polling and update-upload routes in this variant. Keep the browser gateway for the operator interface. Let the FLARE clients use the provisioned FLARE connection directly.

| Requirement | FLARE advantage | What our team would add |
|---|---|---|
| Simulate hospitals | The [simulator and proof-of-concept modes](https://nvflare.readthedocs.io/en/2.9.1/system_architecture/system_architecture.html) let a team test several clients on one host. | Generate different patient populations at each site. Preserve a fixed training and test split per patient. |
| Change tasks and models | The [Client API](https://nvflare.readthedocs.io/en/2.9.1/programming_guide/execution_api_type/client_api.html) connects local training scripts to FLARE. [Recipes](https://nvflare.readthedocs.io/en/2.9.1/user_guide/data_scientist_guide/available_recipes.html) supply workflows for several frameworks and algorithms. | Approve task and model pairs, lock label definitions and units, verify the parameter layout and reject incompatible versions. |
| Aggregate updates | FLARE supports weighted averaging, custom aggregators and model differences. | Use registered training counts, cap the size of each site's change and validate a candidate before publishing it. |
| Protect communication | [Mutual TLS](https://nvflare.readthedocs.io/en/2.9.1/user_guide/admin_guide/security/communication_security.html) authenticates both ends. [Site policies](https://nvflare.readthedocs.io/en/2.9.1/user_guide/admin_guide/security/site_policy_management.html) let hospitals restrict local activity. | Issue separate hospital identities, restrict approved jobs and verify that an unregistered client cannot contribute. |
| Protect patient information | [FLARE's privacy guide](https://nvflare.readthedocs.io/en/2.9.1/user_guide/admin_guide/security/differential_privacy.html) describes update filters and integration with Opacus for private training. | Exclude direct identifiers, enforce patient-level accounting across jobs, test leakage and limit recorded metrics. |
| Handle failures and compare performance | [Controllers](https://nvflare.readthedocs.io/en/2.9.1/apidocs/nvflare.apis.controller_spec.html) support response counts and wait periods. The [FLARE API](https://nvflare.readthedocs.io/en/2.9.1/welcome.html) supports job monitoring. | Count only valid contributions, preserve the last accepted model and compare local, federated and private runs at each site. |

The [FLARE Dashboard](https://nvflare.readthedocs.io/en/2.9.1/programming_guide/dashboard_api.html) helps administrators register participants and distribute startup kits. Our Streamlit dashboard has a different audience. It should tell a reviewer which hospitals benefited, how much privacy budget was used and why the server rejected a candidate.

## 3. A default that changes our result

The built-in streaming FedAvg workflow in the reviewed version multiplies a configured site weight by the reported number of training steps for that round. With no site-specific multiplier, the factor is one. See the [FedAvg aggregation logic](https://nvflare.readthedocs.io/en/2.9.1/_modules/nvflare/app_common/workflows/fedavg.html) and [step-weight handling](https://nvflare.readthedocs.io/en/2.9.1/_modules/nvflare/app_common/workflows/base_fedavg.html).

In the [existing worked example](Federated-Healthcare-Technical-Design.md#worked-example-with-two-failures), hospital C times out and E submits an invalid change. Assume A, B and D each report ten steps.

| Hospital | Registered training patients | One weight change | Share with equal step counts and default multipliers | Intended patient-count share |
|---|---:|---:|---:|---:|
| A | 400 | +0.100 | 33⅓% | 20% |
| B | 600 | +0.050 | 33⅓% | 30% |
| D | 1,000 | −0.020 | 33⅓% | 50% |
| **Combined change** | **2,000** | | **+0.04333** | **+0.02500** |

The same starting weight of **0.400** becomes **0.44333** with equal shares or **0.42500** under the proposed patient-count rule. This arithmetic illustrates two valid weighting policies. It does not establish which produces the better model.

**How to preserve the design.** For a controlled test with identical step counts, configured site multipliers proportional to the registered counts reproduce the intended shares. For the fault-tolerant workflow, use a custom aggregator that derives weights from the locked roster and renormalizes over valid sites. A change in reported steps must not change a hospital's share of the average. Because our clients send differences, the aggregator must preserve the difference format and apply it once to the corresponding base model. [FLARE documents this compatibility requirement](https://nvflare.readthedocs.io/en/2.9.1/user_guide/data_scientist_guide/available_recipes.html).

## 4. Drawbacks and how to address them

### FLARE deployment and integration costs

| Drawback | Proposed improvement | Evidence to collect |
|---|---|---|
| **Setup and maintenance.** [FLARE 2.9.1 lists Linux and macOS](https://nvflare.readthedocs.io/en/2.9.1/installation.html) and requires matching client and server versions. Certificate distribution adds work. | Use the same pinned Linux container image for all sites on our Windows host. Mount different credentials and data volumes. Verify the versions, certificates and job configuration before training. | Record time to start five clients. An incompatible client must fail the readiness check with a clear reason. |
| **Simulation can hide security gaps.** NVIDIA's [deployment comparison](https://nvflare.readthedocs.io/en/2.9.1/system_architecture/system_architecture.html) lists no communication security for Simulator and optional security for proof-of-concept mode. | Use Simulator for learning experiments, then repeat a round over provisioned mutual TLS with five distinct identities. | Confirm the expected identities and encrypted transport. An untrusted certificate must yield zero accepted contributions. |
| **Performance overhead.** Scheduling, serialization and authentication may dominate when a model contains only five numbers. | Measure local training, transfer, aggregation and waiting time separately. Tune local steps and deadlines together. Recalculate privacy spending when the schedule changes. | Compare median and 95th-percentile round time, measured network bytes and time to the same quality target for 3, 5 and 10 sites. |
| **Advanced protections complicate validation.** FLARE's [encrypted FedAvg recipe](https://nvflare.readthedocs.io/en/2.9.1/user_guide/data_scientist_guide/available_recipes.html) requires specially provisioned clients and does not run in Simulator. | Keep it as a separate experiment. Document which tensors the server can see, who can decrypt them and how to validate contributions if the server cannot inspect them. | Compare transmission size, round duration, model quality and which individual checks remain possible. |

### Risks that remain with any federated framework

**Individual privacy.** Hospitals keeping their records local still leaves [information in model updates](https://www.nist.gov/blogs/cybersecurity-insights/privacy-attacks-federated-learning). Generate synthetic records without patient names. A site-only index such as `P-0042` exists only for record management and splitting. Exclude that index from training inputs, messages, logs and dashboards.

For the protected run, train with Opacus using one row per patient. Limit each patient's contribution and add calibrated noise. Record cumulative privacy loss ε at the same δ across rounds and tasks involving the same patients. If a hospital switches tasks or a released update is rejected, retain its privacy cost. Multiple visits per patient would require grouping or a revised analysis. A filter's own privacy accounting cannot establish a patient-level bound for every training and reporting operation. See [FLARE's distinction between filters and training](https://nvflare.readthedocs.io/en/2.9.1/user_guide/admin_guide/security/differential_privacy.html) and [NIST SP 800-226](https://csrc.nist.gov/pubs/sp/800/226/final).

**Unequal benefits.** Differences in hospital populations can make a shared model worse for some sites. Compare FedAvg against local models and optionally [FedProx](https://nvflare.readthedocs.io/en/2.9.1/user_guide/data_scientist_guide/available_recipes.html), which discourages local weights from moving too far from the shared starting model. Verify the client actually applies its extra loss term. Report the worst hospital's change alongside the average. A favorable average alone should never trigger adoption.

**Malicious or unreliable clients.** A valid certificate identifies a site. Its contribution may still be faulty. Invite all five hospitals, check the job ID, starting model, field order, tensor shapes and finite values, then cap the length of each accepted update. Count distinct valid sites. With fewer than three, retain the previous model. Record the failure and the cause. Test invalid updates and plausible but harmful changes separately. Small targeted changes may evade these checks.

**Server visibility.** Mutual TLS protects the connection. In ordinary FedAvg, the server can read the updates it receives. If hospital requirements forbid this, make secure aggregation a design priority. A server that cannot see individual updates cannot directly inspect their values or clip them in plaintext. The site controls and aggregate validation policy would need a new trust analysis. FLARE's [confidential computing support in 2.9.1](https://nvflare.readthedocs.io/en/2.9.1/release_notes/flare_291.html) is a technical preview, so keep it outside the initial demonstration.

## 5. What our team can contribute

The strongest demonstration would show which hospitals benefit from collaboration and how privacy protection affects their model quality. Use FLARE to execute the experiment and make these three capabilities visible.

1. **Catch a wrong prediction task before training.** Demonstrate that a five-parameter length-of-stay update cannot enter a five-parameter readmission job. Show the exact reason the run or contribution was blocked.
2. **Carry privacy spending across tasks.** Switch tasks on the same synthetic cohort. Show the remaining budget at that hospital and decline a training block that would exceed it. Keep patient identities local.
3. **Explain each round's outcome.** Show enrolled sites, valid contributions, actual averaging shares, rejected updates, validation result and published model version. A reviewer should be able to reproduce the 0.425 example from the fixed synthetic test inputs.

### Proposed evaluation sequence

| Stage | Experiment | What would count as success |
|---|---|---|
| 1. Correctness | Use fixed updates from A, B and D. Repeat after changing reported step counts. | The intended weighted result stays at 0.425 within numerical tolerance. A duplicate update is counted once. |
| 2. Collaboration | With identical patient splits, compare local-only, ordinary FedAvg and private FedAvg. Repeat on independent synthetic cohorts. | Report each hospital's change, the average and the worst result. Use ROC-AUC for readmission and mean absolute error in days for stay duration. Show declines as well as gains. |
| 3. Leakage | At each site, check whether prediction loss can distinguish training patients from similar held-out patients. Compare ordinary and private runs. | Show membership-inference ROC-AUC separately from predictive performance and ε at fixed δ. An attack AUC near 0.5 indicates weak evidence from that test alone. [Membership inference evaluation](https://github.com/tensorflow/privacy/blob/master/tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/README.md) |
| 4. Security and failure | Test an invalid identity, a timeout, a malformed update, an extreme update and fewer than three valid sites. | Invalid identities and malformed changes contribute nothing. Oversized changes are bounded. Without quorum, the published version stays unchanged. |
| 5. Scale and convergence | Vary site count while holding per-site workload comparable. Graph validation quality by round and elapsed time. | Report time, bytes, participation, rejection rate and rounds to a predeclared target. Record when a target is never reached. |

**Decision after the trial.** Adopt FLARE as the runtime if the integrated workflow preserves the required weighting, privacy and recovery rules and the team can reproduce the secure demonstration. If custom coordination dominates the effort, retain the original design as a fallback and document which requirement caused the mismatch. The prototype is for synthetic research. Any future use in care requires separate clinical validation and oversight by qualified professionals.
