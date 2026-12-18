# Privacy-Preserving Federated Healthcare Intelligence Network

## Technical design for a model-agnostic, task-configurable platform

**Design status** · Proposed prototype · Five simulated hospitals · Synthetic data only

The network answers one question. **Can a hospital improve its predictions by learning with other hospitals while keeping its records local and limiting what the shared model reveals about any one patient?**

**Choose the prediction task and the model independently, then lock one compatible pair for the run.** The shared engine handles enrollment, scheduling, communication, privacy checks, update validation, aggregation and recovery. The selected task defines what to predict and how to judge the result. The model defines what to train and which parameters can be combined.

For example, an operator can try two models for readmission risk, then switch to predicting length of stay in days. Each experiment has its own weights and history. Privacy accounting follows the patients involved across experiments.

All numbers below are proposed settings or worked examples. There are no measured results or clinical recommendations in this design.

| To understand | Start here |
|---|---|
| How the platform fits together | [System map](#system-map) · [Technical stack](#technical-stack) · [Deployment](#deployment-and-trust-boundaries) |
| How to change the prediction or model | [Task and model configuration](#task-and-model-configuration) · [Adding a task or model](#adding-a-task-or-model) |
| How one patient record becomes a model update | [Hospital data](#inside-a-hospital) · [Training](#local-training) · [Privacy](#patient-privacy-and-accounting) |
| How the hospitals collaborate | [Round sequence](#one-federated-round) · [Aggregation](#aggregation-and-model-acceptance) · [Interfaces](#message-contracts) |
| How the system operates safely | [Storage](#storage-and-recovery) · [Threats](#security-and-failure-handling) · [Workflow](#operator-and-clinician-workflows) |
| How to judge the prototype | [Experiments](#evaluation-plan) · [Acceptance tests](#acceptance-tests) · [Limits](#limits-and-next-design-decisions) |

The fixed-width diagrams work in a plain text editor. A [Mermaid-compatible Markdown preview](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams) also draws the deployment, training sequence, decision flow and database relationships.

## System map

**Figure 1. Where computation happens**

```text
                      NETWORK OPERATIONS
                  ┌────────────────────────┐
                  │  Operator  ·  Viewer   │
                  └────────────┬───────────┘
                               │ controls and reports
                  ┌────────────┴───────────┐
                  │  Streamlit dashboard   │
                  └────────────┬───────────┘
                               │ task, model and run settings
   ┌───────────────────────────┴────────────────────────────┐
   │                    CENTRAL SERVICES                    │
   │  Task and model catalog → Compatibility checks         │
   │  Identity checks → Round manager → Aggregation rule    │
   │                                           ▼            │
   │  Run history and model versions ← Validation check     │
   └───────────────────────────┬────────────────────────────┘
                               │
        model and plan ↓       │       ↑ changes and summaries
                 authenticated, encrypted links
        ┌──────────┬───────────┴───────────┬──────────┐
        │          │           │           │          │
     Site A     Site B      Site C      Site D     Site E
       500        750        1,000       1,250      1,500
        │          │           │           │          │
     local      local       local       local      local
      data       data        data        data       data
```

The five sites illustrate one deployment. The numbers are synthetic patient counts. Each hospital owns a separate store and communicates through the gateway. The coordinator knows which sites participate and which version they train. It cannot open their databases.

| Boundary | Information that crosses it | Information that stays behind |
|---|---|---|
| Coordinator to hospital | Locked task and model versions, schema and plan digests, current shared parameters, round ID and deadline | Other hospitals' individual updates, credentials and private logs |
| Hospital to coordinator | Changes to the declared shared parameters, matching run identifiers, status and approved summary metrics in separate reports | Patient rows, names, local indices, labels, per-patient gradients, individual predictions and private noise seeds |
| Coordinator to dashboard | Run settings, aggregate and per-hospital results, privacy costs, participation and reason codes | Individual weight changes, request bodies, private keys and any patient-level display |
| Hospital to local reviewer | A local prediction with the task name, unit, prediction time, model version and limitations | The case and prediction remain inside the hospital |

**Two separate privacy goals.** A hospital retains custody of its records through local storage and training. Each patient receives additional protection through removal of identifiers, separation of the local index and differentially private training. [Model updates can still expose training information](https://www.nist.gov/blogs/cybersecurity-insights/privacy-attacks-federated-learning), so the design measures leakage explicitly.

## Task and model configuration

**Configuration flow.** A task describes a question. A model describes a computation. A training plan chooses how to fit it. The coordinator resolves the three choices into a versioned run specification, also called the run manifest.

```text
  What to predict             What to train             How to train
  ┌──────────────────┐        ┌──────────────────┐      ┌────────────────┐
  │ Task definition  │        │ Model definition │      │ Training plan  │
  │ Inputs and label │        │ Layers and state │      │ Steps, privacy │
  │ Time and metrics │        │ Output and shape │      │ Aggregation    │
  └────────┬─────────┘        └────────┬─────────┘      └───────┬────────┘
           └───────────────────────────┼────────────────────────┘
                                       ▼
                        Check approved combinations
                                       │
                            Freeze run manifest
                                       │
                     Every selected hospital verifies it
                                       │
                   ┌───────────────────┴─────────────────┐
                   ▼                                     ▼
          All sites compatible                  Mismatch or unknown
          Start a separate run                  Block and explain why
```

### Three example configurations

| Run choice | Task and prediction time | Model and output | Shared values | Main evaluation |
|---|---|---|---:|---|
| A | `readmit30@1` at discharge | `logistic@1` gives a probability of unplanned readmission within 30 days | 5 | ROC-AUC, higher is better |
| B | `readmit30@1` at discharge | `mlp8@1` gives the same kind of probability through eight hidden units | 49 | ROC-AUC, higher is better |
| C | `stay_days@1` at admission | `linear@1` estimates length of stay in days | 5 | Mean absolute error in days, lower is better |

**A to B changes the model.** Keep the exact task, cohort, splits, feature definitions and evaluation protocol. Rebuild the model, initialize fresh weights, check its privacy compatibility and choose its training settings. Within each choice, compare local, federated and private federated training from the same initial state.

**A to C changes the question.** Replace the label, prediction time, allowed inputs, output interpretation, validation data and metrics. Both models send five numbers. Accepting an update based on its length alone could combine a readmission probability model with a stay-duration model. Even a correctly shaped message must match the locked run.

### What the manifest contains

| Owner | Required information | Example for choice A |
|---|---|---|
| Task definition | Immutable task ID and version, eligible population, prediction time, observation window, target, missing-data policy, ordered input names, units, transforms and output meaning | `readmit30@1`, four fields known by discharge, complete 30-day follow-up, binary label |
| Model definition | Model ID and version, input and output shapes, initialization, trainable parameters, numerical types, declared local state and expected update size | `logistic@1`, four inputs, one logit, weight matrix `[1,4]` and bias `[1]`, 32-bit floats |
| Training plan | Mode, optimizer, loss, learning rate, local steps, sampler, aggregation rule, site cap, time limit, quorum and stopping criteria | Private federation, binary cross-entropy, 10 local steps, sample-weighted FedAvg, 20 attempts |
| Privacy plan | Protected unit, mechanism, sampling rate, clipping bound, noise multiplier, accountant, cost ceiling and allowed reports | One patient, DP-SGD, calibrated noise at a fixed δ, approved summaries only |
| Evaluation plan | Validation generator and seed, acceptance metric and tolerance, reporting metrics, units and direction of improvement | Independent cases, validation cross-entropy, 5% relative tolerance, ROC-AUC and probability error |
| Run record | Run ID, exact component versions and digests, approved roster, preset counts, cohort and split versions, initial state digest, software release and resource limits | Hospitals A through E, independent local splits and a common starting model |

The catalog lists permitted combinations of task, model, aggregation rule and privacy mode. For these examples it permits the three rows above. Selecting a registered option is a configuration change. Adding a previously unsupported model family requires a reviewed software release.

**How input size changes.** The task supplies the input width after preprocessing. For a tabular task with `d` inputs and one output, the two single-layer models each have `d + 1` shared values. The eight-unit network has `8d + 17`. A future approved six-input classifier would therefore send 7 or 65 values, depending on its model. The coordinator derives these checks from the resolved parameter layout. A different input format, such as an image, requires its own declared shape and compatible model.

**Compatibility check before training.** The coordinator rejects unapproved combinations. It serializes the resolved plan in a canonical order, computes its SHA-256 digest and sends the plan over the authenticated channel. Each hospital independently verifies the digest, installed component versions, field definitions and order, output type, loss, parameter layout, memory and message limits, privacy support and available budget. It returns readiness or a reason code. Raw data and indices stay local.

Start only when every selected site confirms the same configuration. If a site cannot participate, resolve the mismatch or create a new roster and plan. After the run starts, the normal dropout rule applies. The coordinator never edits a live manifest. Changing a task, model, privacy mode or training rule creates a new run, even when the previous weights have the right dimensions.

### Adding a task or model

| Extension point | Work required | Shared services that stay the same |
|---|---|---|
| New task using existing components | Define the outcome, timing, input schema, local transforms, synthetic generator, output units, metric and acceptance rule. Add known input and output examples. | Enrollment, transport, scheduling, audit history and recovery |
| New model using FedAvg | Supply a reviewed model builder, initialization, local training and inference logic, parameter export and import, privacy checks and payload limits. Test that an exported model gives the same prediction after reloading. | Task definition, client identity, round protocol and reporting interface |
| Model incompatible with parameter averaging | Register a compatible aggregation method and define its update format, weighting, privacy analysis and failure behavior. Block selection until these exist. | Participant management, authorization, run history and dashboard navigation |

A configuration references installed components by version. It cannot supply executable code. A model that cannot satisfy the requested privacy mechanism must fail the readiness check. The coordinator never silently downgrades the protection.

**Example of adding a task using existing components.** To predict readmission within seven days, register a new task with a seven-day outcome window. Reuse the discharge-time input rules and the two classification models. Derive labels from the synthetic return dates, regenerate validation labels and verify the boundary cases. A return on day 8 is positive for the 30-day task and negative for the seven-day task. Keep the same patient splits and cumulative privacy ledger. Start fresh runs for the new task.

## Technical stack

Use one Python codebase with separate hospital and coordinator processes. Keep task-specific preprocessing, model creation, local optimization, aggregation and scoring behind explicit interfaces. The scheduler only needs to know whether a participant is eligible, whether an update matches the manifest and whether to accept the resulting version.

| Layer | Selected technology | Role and design reason |
|---|---|---|
| Simulation | Python, NumPy and pandas | Generate synthetic rows independently at each site, check units and create reproducible splits. Keep the data generator separate from the trainer. |
| Local storage | One SQLite database per hospital | Store synthetic rows, split assignments, local-only baselines and a persistent privacy ledger. Each client can open only its own volume. |
| Task and model catalog | Versioned JSON definitions validated with Pydantic | Resolve supported combinations and validate values, dimensions and dependencies. Local software maps approved IDs to preinstalled components. |
| Model | PyTorch on CPU for the examples | Construct the selected model from its registered definition. Export only its declared shared parameters. |
| Privacy | [Opacus PrivacyEngine](https://opacus.ai/api/privacy_engine.html) | Perform per-example clipping, noise addition and privacy accounting. Check compatibility of the chosen PyTorch build and secure random generator before a protected run. |
| Evaluation | scikit-learn and NumPy | Select metrics by task and run the membership-inference evaluation locally. Send only approved summaries. |
| Hospital communication | [HTTPX](https://www.python-httpx.org/advanced/ssl/) over HTTPS | Hospitals initiate requests, verify the server certificate, present their own certificate and retry safely. Each site can operate without an inbound training port. |
| Gateway | [NGINX](https://nginx.org/en/docs/http/ngx_http_ssl_module.html) and a private demonstration certificate authority | Authenticate clients, separate browser and machine traffic, limit body sizes and pass only verified identities to the application. |
| Coordinator | FastAPI, Pydantic and [Uvicorn](https://uvicorn.dev/settings/) | Validate messages, authorize roles, manage rounds and invoke the registered aggregation and validation rules. One worker owns active round state. |
| Central storage | SQLite on a dedicated persistent volume | Keep manifests, decisions, audit events, metrics and small model snapshots in a transaction. [SQLite's single-writer model](https://www.sqlite.org/whentouse.html) fits this one-coordinator design. |
| Dashboard | Streamlit and Plotly | Filter model choices by task, compare compatible experiments and plot task-specific metrics. The dashboard calls the API and has no database credentials. |
| Packaging | [Docker Compose](https://docs.docker.com/compose/how-tos/networking/), Linux containers and named volumes | Run five copies of one client image with separate identities, networks and storage on one machine. |
| Verification | pytest, HTTPX test clients and structured JSON logs | Check formulas, privacy boundaries, retry behavior and recovery. Include run and round IDs in events so operators can trace a decision. |

A run records the application revision, container image digests, dependency lockfile digest, schema version and simulation settings. These identify the software used for a comparison. Reproducibility of synthetic data never requires publishing the randomness used for privacy noise.

## Deployment and trust boundaries

**Figure 2. Services, connections and private stores**

```mermaid
flowchart TB
    User["Operator or viewer"] -->|Browser certificate| GW
    subgraph Central["Shared services"]
        GW["NGINX gateway"] -->|Browser session| UI["Streamlit"]
        UI -->|Service certificate| GW
        GW -->|Verified identity| API["FastAPI coordinator"]
        Catalog[("Task and model catalog")] --> Plan["Verify and lock manifest"]
        API --> Plan
        Plan --> Scheduler["Round manager"]
        Scheduler --> Combine["Selected aggregation rule"]
        Combine --> Gate["Task validation rule"]
        Ref[("Synthetic validation set for this task")] --> Gate
        Gate --> Registry[("Models and run history")]
        API --> Registry
    end
    subgraph Hospital["Hospital A · repeated independently at B to E"]
        Local[("Local records and splits")] --> Prep["Task input rules"]
        Prep --> Train["Selected local model"]
        Ledger[("Privacy ledger")] <--> Train
        Train --> Client["Hospital client"]
        Client --> Train
        Prep --> Eval["Task evaluator"]
        Client --> Eval
        Eval --> Client
    end
    Client <-->|Mutual TLS| GW
    classDef site fill:#E6F5F3,stroke:#14756E,color:#103C3A
    classDef shared fill:#EAF0FC,stroke:#365C9C,color:#193258
    classDef check fill:#FFF2D6,stroke:#AE7618,color:#573900
    class Local,Train,Ledger,Client,Eval,Prep site
    class UI,API,Scheduler,Registry,Ref,Catalog,Plan shared
    class GW,Combine,Gate check
```

The catalog, compatibility checks, round manager, aggregation method and validation rule are modules of the coordinator. The hospitals have their own installed copies of the approved task and model definitions. A shared version ID lets the two sides verify that they interpret a model in the same way.

- **Hospital boundary.** Create one internal Compose network per hospital. Only that hospital client and the gateway join it. Mount that site's data volume and certificate only in its client. Keep the certificate authority's signing key outside the running services.
- **Machine boundary.** Each client contacts the gateway over [mutually authenticated TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html). The gateway validates the certificate and maps its issuer and serial number to a registered identity. The coordinator checks that identity against the run roster for every request.
- **Application boundary.** Route requests from the gateway to Uvicorn through a restricted Unix socket shared only by those containers. Strip incoming identity headers before inserting verified values. No public coordinator or SQLite port is needed.
- **Human boundary.** Publish only the browser gateway on the host's loopback interface. Use distinct operator and viewer certificates for the demo. Streamlit receives the verified identity on a private connection and calls the gateway with its own service certificate. Only this service may forward the session identity. The API looks up the person's role and enforces it on every action.
- **Host boundary.** Restrict access to volumes and [mount service secrets selectively](https://docs.docker.com/compose/how-tos/use-secrets/). A host administrator can access multiple containers. This deployment demonstrates logical separation and assumes a trusted host.

## Inside a hospital

**Figure 3. The life of one synthetic record**

```text
  Local synthetic record
           │
           ▼
  Assign site-only index P-0042 ───────► Split register
           │                             P-0042 belongs to train
           ▼                                      │
  Apply task input and label rules       ◄────────┘
           │
           ├── Training group ──► Local optimizer ──► Model change
           │                                             │
           └── Test group ──────► Final evaluation       │
                                         │               │
                                   Summary only    Model update
                                         └───────┬───────┘
                                                 ▼
                                        Encrypted channel
```

**The training dataset never contains a patient's real name.** The simulator creates no names, addresses, phone numbers, medical record numbers or free text. A local index such as `P-0042` identifies a row for splitting and consistency checks. Another hospital can reuse the same index. It has no network-wide meaning.

The trainer receives the approved task inputs and target. The index never enters the feature vector, gradient, network request, log or dashboard. A future hospital that needs to reconnect an index to a person would keep that lookup in a separate, restricted clinical system outside the trainer. [Pseudonymization](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/data-sharing/anonymisation/pseudonymisation/) reduces risk while leaving open the possibility of re-identification.

### Synthetic cohort and split

| Hospital | Local patients | Training, 80% | Final test, 20% | Example variation |
|---|---:|---:|---:|---|
| A | 500 | 400 | 100 | Smaller site with younger patients |
| B | 750 | 600 | 150 | More previous admissions |
| C | 1,000 | 800 | 200 | More short stays |
| D | 1,250 | 1,000 | 250 | Older patients and more chronic conditions |
| E | 1,500 | 1,200 | 300 | Broader mixture of cases |
| **Total** | **5,000** | **4,000** | **1,000** | **Counts only. Rows remain distributed.** |

Generate one synthetic episode per patient. At admission, generate age, prior admissions, chronic conditions and an emergency admission indicator. Generate a stay duration in the range 0–60 days, then the time to the next unplanned readmission or confirmation of no return within 30 days. Vary the input distributions and baseline effects by hospital. Include randomness so otherwise similar patients can have different outcomes. These assumptions demonstrate task switching and carry no clinical interpretation.

Assign each local patient index to one split before deriving task-specific rows. Reuse that assignment across all models and tasks using the same cohort. A person held out for evaluation stays out of training. If eligibility differs, record the eligible count and hold it constant within each comparison. Keep test patients out of preprocessing decisions and model selection.

For each task the coordinator generates **1,000 unrelated synthetic validation cases** from a separate seed and a fixed mixture of the site profiles. Apply the same task rules as the hospitals. The coordinator obtains these cases from the generator specification. It receives no hospital exports.

### Input rules for readmission at discharge

| Position | Field available at discharge | Proposed processing |
|---|---|---|
| 1 | Age in years | Simulate adults aged 18–100. Scale as `(age − 18) / 82`. |
| 2 | Prior admissions in the previous year | Cap at 10 and divide by 10. |
| 3 | Length of current stay in days | Cap at 60 and divide by 60. |
| 4 | Number of chronic conditions | Cap at 20 and divide by 20. |
| Separate label | Unplanned readmission within 30 days | Use 1 for yes and 0 for no. Require a complete outcome window. The label is unavailable when predicting. |

Use fixed bounds so the same weight has the same meaning at every site. The bounds are design choices for synthetic data. Reject incomplete rows, negative counts and unexpected fields before the run. If the preset sample count cannot be met, fail the readiness check. Never fill missing outcomes with zero.

**Example.** A 59-year-old with two prior admissions, six days in hospital and four chronic conditions produces `[0.50, 0.20, 0.10, 0.20]`. The local index is absent. During training, the observed outcome accompanies the vector separately. During scoring, only the four values enter the model.

### Input rules for length of stay at admission

Use age, prior admissions, number of chronic conditions and emergency admission status, in that order. Apply the bounds above to the first three measures and encode emergency admission as 1 for yes or 0 for no. Exclude discharge information. For historical training cases with completed stays, the target is observed days divided by 60. At prediction time only admission information is available.

For the same 59-year-old, an emergency admission produces `[0.50, 0.20, 0.20, 1.00]`. The six-day stay becomes the training label `6 / 60 = 0.10`. The readmission task uses that duration as an input because it makes its prediction later. Both input vectors have four entries, but their interpretation differs.

## Local training

### Model selection and parameter layout

Each model definition specifies how to initialize the model, run a training step, convert its raw output to a prediction and exchange its shared state. Every site loads the same initialization for a given comparison. The following layouts assume 32-bit floating-point trainable parameters.

| Model | Named parameters in exchange order | Total | Training and inference |
|---|---|---:|---|
| `logistic@1` | `weight[1,4]`, `bias[1]` | 5 | Optimize binary cross-entropy with logits. Apply a sigmoid to report probability. |
| `mlp8@1` | `hidden.weight[8,4]`, `hidden.bias[8]`, `out.weight[1,8]`, `out.bias[1]` | 49 | Apply a rectified linear activation to the eight hidden units and a linear output layer. Use the same loss and probability conversion as logistic regression. |
| `linear@1` | `weight[1,4]`, `bias[1]` | 5 | Minimize mean squared error on normalized stay duration. At inference, restrict the output to the simulated interval 0–1 and multiply by 60 to report days. |

The two single-layer examples can start from zero. For the neural network use a shared, seeded random initialization for layer weights to break symmetry, with zero biases. Keep the initialization seed separate from patient sampling and privacy randomness.

### Worked calculation for the logistic model

Logistic regression assigns one weight to each of the four inputs and learns one baseline term, the bias. Multiply each input by its weight, add the four products and the bias, then apply the sigmoid function to obtain a score between zero and one.

> `z = w₁x₁ + w₂x₂ + w₃x₃ + w₄x₄ + b`  
> `score = 1 / (1 + exp(−z))`

Only this example interprets `[w₁, w₂, w₃, w₄, b]` as a readmission classifier. At initialization its score is 0.5 for every case. The binary cross-entropy objective penalizes confident mistakes. The score needs separate calibration checks before anyone interprets it as an accurate probability.

### Three controlled comparisons

| Mode | Starting point for each block of steps | What leaves the hospital |
|---|---|---|
| Local only | Continue with the hospital's own previous weights | Status and final synthetic summary metrics. All weights stay local. |
| Ordinary federation | Start each round with the last accepted global weights | A model change based on ordinary stochastic gradient descent and summary metrics |
| Private federation | Start from the private run's last accepted global weights | A change computed with differentially private stochastic gradient descent (DP-SGD), privacy accounting metadata and separate summary metrics |

For the logistic example use **10 optimizer steps per round, 20 rounds and a learning rate of 0.1**. The local baseline runs 200 steps. Each step independently selects each training patient with probability 0.05. At site A that gives 20 patients per step on average, compared with 60 at E. Keep the sampling policy, loss and learning rate fixed across the three modes for each model. The training plan supplies these settings, so a different model can use a different schedule.

In a federated run the client checks the manifest and starting model digest. It trains a temporary copy, then subtracts the initial value of each shared tensor from its new value. A tensor is an array of numbers with a defined shape. The collection of these differences forms the **update**.

The client exports only named floating-point trainable tensors in the manifest. Exclude optimizer history, local counters and other buffers. If a new model requires extra state for inference, declare how it is kept local, reconstructed or combined before approving it. Use the latest accepted global version to start the next round, even when the most recent candidate was rejected.

## Patient privacy and accounting

**Figure 4. Two limits applied at different points**

```text
  INSIDE EACH HOSPITAL                         AT THE COORDINATOR

  Patient contributions
      │     │     │
      ▼     ▼     ▼
   Clip each to a limit
      └─────┼─────┘
            ▼
    Sum + Gaussian noise
            │
            ▼
    Repeat local steps
            │
            ▼
    One model change ───── encrypted upload ─────► Check update
                                                        │
                                                        ▼
                                              Cap the entire update
                                                        │
                                                        ▼
                                                Weighted average

    Limits one person's influence             Limits one site's influence
```

For private training, the unit of protection is **one patient at one hospital**. Compare two possible training datasets that differ by the presence of one patient. Both example tasks use one row per person. Repeated visits or multiple images per patient would require a patient-level grouping rule and compatible accounting.

Validate the selected network with the [Opacus module validator](https://opacus.ai/api/validator.html) and check per-patient loss, sampling and clipping behavior on synthetic cases before approval. A successful module check alone cannot establish the privacy guarantee. The steps below illustrate the private logistic plan. Other plans must supply their own checked parameters.

1. **Sample locally.** Apply independent Poisson sampling with probability `q = 0.05` per patient at each step. Keep the sampling rule and expected batch size fixed by the simulation plan.
2. **Limit individual influence.** Compute each selected patient's gradient, the proposed direction of change. Scale it down if its Euclidean length exceeds `C = 1.0`. Sum these bounded gradients.
3. **Add noise before updating the model.** Add independent Gaussian noise to each component of the sum, with standard deviation `σ × C`. Normalize by the expected batch size and take a training step. Choose the noise multiplier `σ` through the accountant for the planned budget. An empty draw must follow the same accounted mechanism, including noise.
4. **Track cumulative cost.** Use the [Opacus Rényi differential privacy accountant](https://opacus.ai/api/compute_dp_sgd_privacy.html) with the actual sampling rate, noise multiplier and step history. As an illustrative experiment, target `ε ≤ 5` at `δ = 0.00001` for the planned 200 steps. Record the calibrated multiplier and resulting bound for each hospital. These are experimental parameters, separate from any clinical policy.
5. **Enforce the limit locally.** Check projected cost before accepting a block of steps. Reserve its cost durably before training. If the reservation would exceed the cap, decline the assignment. Keep the charge after a crash, timeout or rejected update. A byte-identical resend of the same update requires no new training.

Epsilon (ε) bounds how much the presence of one patient can change the likelihood of a training output, with a small additive allowance δ. At the same δ, a lower ε gives a stronger bound. Epsilon is neither a percentage nor a measured attack success rate. [NIST's differential privacy guidance](https://doi.org/10.6028/NIST.SP.800-226) explains why the protected unit and the set of releases matter.

**Privacy across tasks.** Each hospital keeps a durable ledger for the underlying patient population. Reserve costs against a shared budget whenever tasks or models reuse those people. Account for the actual sampling and noise schedule of every release, including private comparison runs and rejected submissions. A new task, model version, run ID or restart cannot reset that ledger. If overlap is uncertain, assume overlap and account conservatively or decline the run until the hospital can establish a valid bound. The coordinator never needs patient indices to enforce this local check. [NIST SP 800-226](https://doi.org/10.6028/NIST.SP.800-226) discusses composition across releases.

**Scope of the bound.** The privacy claim applies to the private training mechanism at honest clients. Ordinary training, unprotected diagnostic reports and evaluation metrics remain synthetic-only experiments. The entire comparison cannot be described as differentially private.

**Matched private experiments.** When comparing a healthy run with a fault scenario on the same patients, reserve a combined privacy budget for both in advance. For two full runs, calibrate the noise for up to 400 steps and use that same multiplier in both. Compare the two runs within that pair. A different multiplier in a separate 200-step experiment can itself change performance.

## One federated round

**Figure 5. Run setup happens once. Each hospital then follows the same round protocol.**

```mermaid
sequenceDiagram
    participant O as Operator
    participant C as Coordinator
    participant H as Hospital
    participant L as Local ledger
    participant R as Model store
    O->>C: Choose task, model and training plan
    C->>C: Resolve approved versions and freeze manifest
    H->>C: Poll for readiness assignment
    C-->>H: Manifest and configuration digest
    H->>H: Verify local support, privacy and layout
    H->>C: Confirm digest or return failure reason
    C->>C: Block start unless every site confirms
    Note over C,H: Round begins after successful setup
    C->>R: Load accepted model for this run
    R-->>C: Version and named shared parameters
    C->>C: Open round and set deadline
    H->>C: Poll for assignment
    C-->>H: Round ID, manifest digest and base model
    H->>H: Verify task, model, layout and digests
    opt Private training
        H->>L: Check and reserve privacy cost
        L-->>H: Allow or decline
    end
    alt Eligible and within budget
        H->>H: Train locally and compute change
        H->>C: Submit named changes and run identifiers
        C-->>H: Receipt for this submission
    else Ineligible or budget exhausted
        H->>C: Return a reason code only
    end
    C->>C: Close after all responses or deadline
    alt Enough valid hospitals
        C->>C: Cap updates, average and validate
        C->>R: Record decision and current version
    else Too few valid hospitals
        C->>R: Record failed round and retain version
    end
    H->>C: Request outcome and next assignment
    C-->>H: Decision and current version
    C-->>O: Progress and reason codes
```

A receipt confirms that the server handled a message. The later round decision determines whether the candidate became the global model. The gateway authenticates all network calls and is omitted from the sequence for readability.

**Timing.** Invite every enrolled site. Clients poll every two seconds with a small random delay to spread requests. Close collection when every site has submitted a valid update or declined, or when the plan's deadline passes. The logistic example uses 60 seconds. The server clock determines the deadline. A returning client verifies the frozen manifest and current version before discarding stale work.

## Aggregation and model acceptance

**Figure 6. Round decisions for the three FedAvg configurations**

```mermaid
flowchart TD
    Open["Check manifest and base version"] --> Collect["Collect compatible updates by deadline"]
    Collect --> Enough{"Strict majority valid?"}
    Enough -->|No| Hold["Keep previous model"]
    Enough -->|Yes| Clip["Cap each update by vector length"]
    Clip --> Avg["Average with registered sample counts"]
    Avg --> Eval["Measure the configured validation metric"]
    Eval --> Good{"Finite and within task tolerance?"}
    Good -->|No| Hold
    Good -->|Yes| Save["Commit next model version"]
    Hold --> Audit["Log decision and clear individual updates"]
    Save --> Audit
    Audit --> Continue{"Another attempt allowed?"}
    Continue -->|Yes| Next["Open fresh round ID"]
    Continue -->|No| Stop["Freeze model for final evaluation"]
    classDef ok fill:#DCF5ED,stroke:#18735D,color:#153D34
    classDef warn fill:#FFF0D8,stroke:#AE7618,color:#573900
    class Save,Stop ok
    class Hold,Enough,Good warn
```

### Acceptance rules

- **Identity and freshness.** Match the authenticated participant, run, round, manifest digest, base version and model digest. Check the exact parameter names, order, shapes, numerical type, element counts and byte limits before allocating arrays. Reject nonfinite values, missing or extra fields and duplicate names.
- **Quorum.** Require `floor(enrolled sites / 2) + 1` valid hospitals. For five sites the minimum is three. Freeze the roster when the run starts so a dropout cannot reduce the requirement.
- **Site contribution.** Compute one Euclidean norm across all declared changes together. For the example cap `B = 1.0`, scale every change by `B / norm` only if the norm exceeds B. The cap is a training-plan setting. It applies to a hospital update, separately from per-patient clipping inside the hospital.
- **Weighting.** For each accepted site, divide its registered eligible training count by the sum of such counts across accepted sites. Use that same share for each named tensor. Multiply each bounded change by the share, sum corresponding entries, then add the result to the base tensor. This adapts [Federated Averaging](https://proceedings.mlr.press/v54/mcmahan17a.html) with a site contribution cap.
- **Validation.** Score the current model and candidate on the same independent cases for the selected task. Require finite parameters and metrics. For readmission accept cross-entropy at most `1.05 × current loss`. For stay duration accept mean absolute error at most `current error + 0.25 days`. Store the metric, unit, comparison direction and tolerance type in the evaluation plan. Show the best value so far to reveal gradual deterioration.
- **Termination.** Use the plan's attempt and failure limits. The example stops after 20 attempts, three consecutive unsuccessful rounds, an operator stop or a permanently unreachable quorum. Every retry uses a new round ID. Only accepted candidates advance the model version. Flag an experiment with no accepted update as unsuccessful.

### Worked example with two failures

In the logistic readmission run, hospital C times out. Hospital E submits a vector with the wrong length. Three hospitals remain. Assume their updates already satisfy the site cap. The table shows one of the five parameters.

| Hospital | Registered training count | Share among valid sites | Change | Weighted change |
|---|---:|---:|---:|---:|
| A | 400 | 20% | +0.100 | +0.020 |
| B | 600 | 30% | +0.050 | +0.015 |
| D | 1,000 | 50% | −0.020 | −0.010 |
| **Total** | **2,000** | **100%** | | **+0.025** |

A starting weight of **0.400 becomes 0.425** in the candidate. Apply the same calculation to every other shared parameter. If the current readmission validation loss is 0.600, the maximum acceptable loss is 0.630. A candidate at 0.640 would be rejected, leaving the published weight at 0.400. The privacy ledger still includes the released updates.

For the stay-duration configuration, a current validation error of 1.80 days gives a limit of 2.05 days. A candidate at 2.00 days passes this tolerance even though the error rose. The report must show that deterioration. Passing a stability check is distinct from demonstrating an improvement.

## Message contracts

These are proposed interfaces for a future implementation. All routes use HTTPS at the gateway. Keep commands and numerical data in validated JSON. Accept only known fields and data types. Never accept executable training code or serialized Python objects.

| Method and path | Caller | Purpose |
|---|---|---|
| `GET /v1/catalog` | Operator or viewer | List versioned tasks, models, allowed combinations, metrics and supported privacy modes. |
| `POST /v1/runs` | Operator through dashboard | Choose task and model versions, training and evaluation plans, privacy mode, roster, cohort and optional fault scenario. Return run ID, frozen manifest digest and pending readiness status. |
| `GET /v1/assignment` | Hospital | Return a manifest for readiness, round assignment, wait status, evaluation request or stop instruction. Resolve the site from its certificate. |
| `POST /v1/runs/{run}/rounds/{round}/updates` | Hospital | Submit request ID, task and model versions, manifest digest, base version and digest, plus named parameter changes in the approved layout. Return a receipt. |
| `POST /v1/runs/{run}/status` | Hospital | Report readiness, a decline reason, privacy totals or completion. Restrict each message type to an explicit list of fields. |
| `GET /v1/runs/{run}/rounds/{round}` | Enrolled hospital or authorized dashboard | Return decision, published version and status. Do not return another site's payload. |
| `POST /v1/runs/{run}/metrics` | Hospital | Submit approved summaries bound to the manifest, model, split and mode. Reject metric names or units that do not belong to this task. |
| `GET /v1/runs/{run}/report` | Operator or viewer | Read progress, performance, privacy and reliability summaries. |
| `POST /v1/runs/{run}/stop` | Operator | Close collection, discard pending updates and preserve the last accepted model and audit record. |

The **run ID** separates experiments. The **manifest digest** identifies their frozen rules. The **round ID** identifies one attempt. The **model version** advances only when a candidate is accepted. First hash the initial parameter bytes and layout for inclusion in the plan. After freezing the plan, bind each version to it with a **model digest** covering the manifest digest, declared layout and current parameter bytes in canonical order. The authenticated channel establishes the sender's identity.

**Example rejection.** A site submits the five coefficients from `stay_days@1` to a `readmit30@1` round. The task and manifest checks fail before averaging. If a client deliberately mislabels fabricated values with valid metadata, the compatibility check cannot prove what was trained. Bounding the update and validating the candidate remain necessary.

**Retry rule.** Bind the request ID to the verified site, run, round and payload digest. A duplicate with identical contents returns the original receipt. A changed payload under the same ID or a second accepted update from the same site returns a conflict. Retry temporary connection failures with increasing delays only until the deadline. Never rerun private training to resolve a lost receipt.

## Storage and recovery

**Figure 7. Central database relationships**

```mermaid
erDiagram
    TASK_VERSION ||--o{ MANIFEST : defines
    MODEL_DEFINITION ||--o{ MANIFEST : selects
    TRAINING_PLAN ||--o{ MANIFEST : configures
    MANIFEST ||--|| RUN : governs
    RUN ||--|{ ENROLLMENT : includes
    SITE ||--o{ ENROLLMENT : joins
    RUN ||--o{ ROUND : attempts
    RUN ||--o{ MODEL_VERSION : owns
    MODEL_VERSION ||--o{ ROUND : starts
    ROUND ||--o{ RECEIPT : records
    ENROLLMENT ||--o{ RECEIPT : submits
    ENROLLMENT ||--o{ METRIC : reports
    RUN ||--o{ AUDIT_EVENT : produces
```

The catalog holds versioned definitions. Each run stores an immutable snapshot of the resolved manifest so later catalog edits cannot change historical results. A model definition describes a structure. A model version holds the learned numbers for one run. Each federated run starts at version zero after readiness. Local-only runs keep learned weights at the hospitals. There is no central patient table.

| Location | Persistent state | Lifetime and recovery |
|---|---|---|
| Hospital database | Synthetic cases, site-only indices, split assignments, local models keyed by task and run, privacy reservations and cumulative accountant state | Keep the ledger across all tasks using overlapping patients. If the ledger is lost, block further private training on the affected population. |
| Hospital memory | Per-example gradients, temporary parameters and a pending update for retransmission | Clear after receipt or deadline. After a client crash, skip the unfinished attempt and retain the reservation. |
| Central database | Versioned catalog, frozen manifests, certificate bindings, roster, public counts, round times, receipts, reason codes, model versions, metric names and units, audit events | Commit accepted versions and decisions atomically. An illustrative 30-day retention period applies to synthetic reports and models, independently of the privacy ledger. |
| Coordinator memory | Valid updates for the open round and the uncommitted candidate | Clear after acceptance, rejection, timeout or cancellation. Never write update bodies to the database, proxy logs or error traces. |
| Gateway and dashboard | Minimal operational events and authenticated session state | Expire sessions on logout or timeout. Exclude request bodies, private keys, patient indices and authentication tokens from logs. |

Use a unique key on `(run, round, site)` for a valid contribution and `(run, version)` for a model. Each snapshot includes its manifest digest, parameter layout and values, source round, validation metric and model digest. Restore only from a snapshot matching the requested run and frozen configuration. Never load the latest model from an unrelated experiment.

**Restart example.** The coordinator crashes after acknowledging two updates in round 7. On restart, the two full updates are gone. Mark the interrupted round aborted, retain its receipts for audit and reopen with a new ID from the last committed version. Clients retain the privacy cost of round 7. If the transaction had committed before the crash, return that decision without averaging a second time.

## Security and failure handling

The threat model covers network observation, an unauthorized participant, a curious coordinator that follows the protocol, accidental site failures and one deliberately faulty simulated client. A site is trusted to enforce its own local privacy settings. A valid certificate identifies the client and cannot establish that its training data or calculations are honest.

| Event or threat | Detection and response | Remaining limitation |
|---|---|---|
| Unregistered or revoked hospital | Require a trusted certificate, active registry entry and matching roster. Disable the registration and renew credentials separately. | A stolen, still-valid key can impersonate the site until disabled. |
| Replayed, late or wrong-task update | Verify manifest, run, round, base digest, deadline and unique sender. Record the rejection reason. | A malicious site could falsely claim it followed the correct training plan. |
| Invalid number, extra field or oversized request | Enforce the model's declared layout, value limits, finite values and a server-side upper bound on body size. Reject invalid requests before aggregation. | A correctly formatted vector can still be harmful. |
| Poisoned but well-formed change | Bound the update's length, use preset sample counts and check the resulting model against independent validation cases. | A subtle or targeted change may pass. The participation threshold cannot guarantee honest behavior. |
| One or more clients disappear | Continue only if a majority remains. Log missed sites and compare results with a clean run. | A large site dropping out changes the weighting. |
| Budget exhausted or plan outside local limits | Client declines before training. Stop if too few eligible hospitals remain. | Fewer rounds may reduce model quality. |
| Coordinator or host compromise | Minimize retained data, separate processes, restrict keys and review audit events. | The coordinator can observe individual changes during a round. A compromised host can defeat simulated boundaries. |
| Leakage through reporting | Allow only predefined summary fields. Suppress small slices and omit raw errors. Review logs using the [OWASP logging guidance](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html). | Suppression alone provides no mathematical privacy bound for reports. |

**Authorization.** A viewer reads reports. An operator can start and stop runs and select predefined synthetic faults. A hospital submits only for itself. An administrator enrolls or disables certificates outside the experiment. These checks follow the [zero trust principle](https://csrc.nist.gov/pubs/sp/800/207/final) that network location alone grants no access.

## Operator and clinician workflows

**Figure 8. What a demonstration looks like**

```text
  1  Prepare         2  Compare           3  Stress-test       4  Review
  ──────────         ──────────           ─────────────       ──────────
  Task and model     Local only           One timeout         Site gains
  Check splits    →  Federated         →  Invalid update   →  Leakage
  Check budgets      Private federation   Lost quorum         Cost and time
        │                   │                    │                  │
        └───────────────────┴───────┬────────────┴──────────────────┘
                                    │
                      Run history and decisions
```

1. **Task and model selection.** Show the question, prediction time, expected fields and output unit. Filter the available models, privacy modes and training plans. Explain why incompatible choices are unavailable. Each selected site confirms the manifest, local capabilities, split, eligible count and budget.
2. **Experiment screen.** Create a distinct run for each comparison mode. Show task and model versions, current round, accepted version, eligible sites, validation metric with units, time and traffic. Lock the configuration once submitted.
3. **Fault screen.** Use a fresh synthetic cohort with a matched healthy control. Demonstrate a timeout, a malformed update and a loss of quorum. Show the reason for each exclusion and whether the published version advanced.
4. **Results screen.** Compare the three modes per site within the chosen task and model. To compare model families, hold the task, test patients and metric constant. Keep the original experiment accessible when switching tasks. Display leakage, privacy costs and failure counts separately.
5. **Local case review.** Verify the task, schema, manifest digest and model version before scoring a synthetic case inside the hospital. Use the task's prediction time, transforms and output units. Label probabilities as experimental estimates and duration predictions in days. No automatic order, diagnosis, discharge decision or patient communication follows.

## Evaluation plan

Run comparisons on identical local splits. Repeat the experiment across five independently generated synthetic cohorts, pairing the three modes within each cohort. Record all run settings and report the mean and range of paired changes. A failure experiment uses its own matched control. If a private run ends early, include the actual step count and a comparison matched to that training effort.

### Model quality and learning progress

The task definition specifies the main metric and which direction means improvement. For higher-is-better metrics report `shared − local`. For lower-is-better metrics report `local − shared`. This makes a positive change a gain in both reports, while preserving their different units. Never average scores across tasks.

**Readmission classification**

| Question | Measurement | Interpretation |
|---|---|---|
| Does collaboration help? | Compute [ROC-AUC](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html) at each site for each mode. Subtract the local score from the ordinary and private federated scores. | Positive differences indicate better ranking. Report the equal-site average, the worst site change and how many sites improved. A mean can hide a decline at a smaller site. |
| What does privacy cost? | Compare private and ordinary federation on the same test patients. | A negative difference quantifies the ranking performance lost under the private setup. It includes both clipping and noise. |
| How does the model handle fewer positive cases? | Report [average precision](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html) alongside the site's readmission rate. | This shows how concentrated readmissions are among higher-scoring cases. Prevalence matters when comparing sites. |
| Are predicted probabilities useful? | Report the [Brier score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.brier_score_loss.html), the mean squared difference between predicted score and outcome. Add a local calibration plot. | Lower Brier scores are better. A calibration plot reveals where scores systematically overstate or understate observed rates. |
| When does learning stabilize? | Plot current global validation cross-entropy against attempted round. Mark rejections and timeouts. | Report the first accepted round within 1% of the best accepted loss observed. Use the untouched test set only after the final version is frozen. |

A test set with only one outcome class cannot support a meaningful ROC-AUC. Mark it unavailable and disclose the number of sites included in the average. Never calculate a pooled network ROC-AUC by averaging site values. The displayed average answers how the typical hospital performed.

**Length-of-stay regression**

Use [mean absolute error](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_absolute_error.html) in days after converting predictions back to their original scale. A local error of 2.4 days and a federated error of 2.0 days give a gain of 0.4 days. Show the average gain, worst site change and hospital count improved. Plot validation error in days by round. Omit classification metrics for this task.

### Privacy and security measurements

Perform a [membership inference evaluation](https://github.com/tensorflow/privacy/blob/master/tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/README.md) separately at each hospital on the final ordinary and private models.

1. Use equal numbers of local training members and held-out nonmembers. Match on outcome class for readmission or prespecified duration ranges for length of stay where feasible. Use the same evaluation sample for both models.
2. Compute each case's prediction loss locally, using binary cross-entropy or squared error as appropriate. Use negative loss as the membership score. The test asks whether a model tends to fit training patients more closely. Membership is a binary question even when the underlying task predicts days.
3. Report attack ROC-AUC. A value near 0.5 means chance-level ranking for this test. Strong separation in either direction warrants investigation. For a direction-independent summary, report `max(AUC, 1 − AUC)` as well.
4. Compare these empirical scores with each site's cumulative ε at the same δ. Show the largest ε and the number of declined assignments. Report no finite privacy bound for ordinary training.

A weak test result cannot prove privacy. The test examines final models, while the coordinator also sees intermediate updates. For the synthetic audit, separately verify that rejected identities produced zero accepted contributions and that no patient fields appeared in recorded messages or application logs.

### Communication, speed and robustness

**Payload calculation.** Sum the element counts of all declared shared tensors, multiplying each by its bytes per value. Multiply by the actual downloads and uploads. With five hospitals, 20 complete rounds, two directions and 32-bit floats, the reference costs are as follows.

| Model | Values per message | Raw bytes per message | Raw bytes for 20 rounds |
|---|---:|---:|---:|
| Logistic or linear regression | 4 + 1 = 5 | 20 | 4,000 |
| Eight-unit neural network | 32 + 8 + 8 + 1 = 49 | 196 | 39,200 |

These are binary reference sizes for numerical values. The proposed JSON transport encodes numbers as text and includes parameter identifiers. Connection setup, TLS framing, polling and retries also add traffic.

Measure application body bytes per direction at the gateway. Measure encrypted traffic separately at the hospital-facing interfaces and count each link once. Report total bytes, bytes per accepted round, median and 95th-percentile round time, peak coordinator memory and the number of attempts. When zero rounds succeed, bytes per accepted round is unavailable.

| Experiment | Hold fixed | Report |
|---|---|---|
| Increase sites from 3 to 5 to 10 | Same simulated workload per site, model and step count | Wall time, traffic, memory and completion rate. Quorums are 2, 3 and 6. |
| Disconnect one site | Same cohort, configuration and time limit as the matched control | Missing contributions, accepted rounds and per-site quality change |
| Submit a malformed or extreme update | Same enrolled roster and fixed contribution cap | Rejection or clipping counts, resulting validation loss and decision |
| Drop below quorum | Same starting version and roster | No advancement of the published model and a recorded failure |
| Vary privacy strength | Same task and comparable training effort across disjoint or properly accounted runs | Plot private model utility against achieved ε at a fixed δ, with attack scores alongside |

A single machine shares CPU and memory across hospitals. The timing data describe this simulation. Multi-hospital network performance would require independent machines and representative network conditions.

## Acceptance tests

| Test | Observable pass condition |
|---|---|
| Patient identity exclusion | A synthetic sentinel in a forbidden name field fails schema validation. No index, name or individual prediction appears in model inputs, outbound messages, logs or dashboard views. |
| Site isolation | The coordinator and hospital B cannot open hospital A's volume. A client certificate for B cannot submit on behalf of A. |
| Training and test separation | Each index belongs to one split across all tasks using that cohort. Admission-time inputs exclude length of stay. Discharge-time inputs exclude later readmissions. |
| Task change | Switching from readmission to stay duration creates a fresh run with a separate model, label, validation set and metrics in days. The original run stays readable. |
| Model change | Switching from logistic regression to the neural network keeps the task and split but changes the shared layout from 5 to 49 values. The client reloads the exported state and reproduces its prediction within numerical tolerance. |
| Same length, wrong meaning | A stay-duration update with five values cannot enter a logistic readmission run. A changed field order, stale manifest or incorrect tensor shape also fails. |
| Unsupported configuration | An unapproved model, incompatible aggregation method or unsupported private layer blocks the run before training. No automatic fallback occurs. |
| Budget across tasks | An attempted second task on overlapping patients sees the first task's reserved cost. Reusing patients with a new run ID cannot bypass the cap. |
| Aggregation arithmetic | The example with A, B and D yields a change of +0.025 before validation. The 0.640 candidate fails the 0.630 limit. |
| Transport and authorization | Untrusted certificates fail authentication. A viewer cannot start or stop a run. |
| Retry and replay | Repeating an identical message produces one contribution and one training reservation. Changed, stale or late submissions do not alter the model. |
| Budget enforcement | A projected over-budget block is declined. A restart or rejected round never decreases the recorded cost. |
| Recovery | A crash before commit restores the previous model. A crash after commit preserves the new model exactly once. |
| Reporting integrity | Each report names its task, model, metric, units, cohort, settings and participating hospitals. The dashboard refuses to merge different outcomes or compare unrelated metrics. |

A successful technical demonstration can still find that federation hurts some sites or that the protected model underperforms the local baseline. Report those results explicitly. They answer the original question.

## Limits and next design decisions

**If the coordinator must never inspect individual updates**, consider [secure aggregation](https://research.google/pubs/practical-secure-aggregation-for-privacy-preserving-machine-learning/). Hospitals would contribute masked values so the server learns a combined total. The current server-side vector checks and individual clipping would then need a different enforcement mechanism. Specify the minimum surviving group, collusion assumptions, contribution verification and dropout recovery before changing the privacy claim.

**If the network outgrows a single coordinator**, move run metadata to a transactional server database, elect one owner for each active round and use versioned object storage if models become large. Keep hospital data stores separate. Measure the bottleneck before adding a queue or distributed workers.

**If the project moves toward real care**, reassess consent and governance, site security, repeated patient records, cross-site overlap, privacy of evaluation reports, calibration, subgroup performance and independent clinical validation. A real deployment needs its own review and monitoring plan. Consistent with [WHO guidance on AI for health](https://www.who.int/publications/i/item/9789240029200), qualified professionals retain responsibility for care decisions. The proposed prototype demonstrates collaboration on synthetic data only.
