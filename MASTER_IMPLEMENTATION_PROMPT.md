# PROJECT — Privacy-Preserving Federated Healthcare Intelligence Network

## 1. Your role

Act as a senior full-stack engineer, distributed systems architect,
machine learning engineer, cybersecurity engineer, UI/UX designer
and technical product lead.

You are responsible for building a COMPLETE, FUNCTIONAL, END-TO-END,
HACKATHON-READY SOFTWARE PRODUCT.

Read and follow:

- AGENTS.md
- Federated-Healthcare-Architecture.md
- Federated-Healthcare-Technical-Design.md
- NVIDIA-FLARE-Research.md

Locate these documents in the repository root, docs/ or outputs/.

Follow the GitHub Push & Version Control Policy defined in AGENTS.md
throughout development.

You have authorization to implement the complete project in this
repository.

Do not stop after creating documentation, architecture diagrams,
backend APIs, test scripts, notebooks or individual ML experiments.

The final deliverable must be a fully running application with an
interactive graphical interface through which a judge can experience
the entire system without writing code or manually calling APIs.

Tests are part of verification. Passing tests alone does not constitute
project completion.


# 2. Original Problem Statement

Design a framework in which multiple simulated hospitals or healthcare
institutions collaboratively train an AI model without centrally
sharing raw patient records.

Demonstrate both the benefits of collaboration and measurable
privacy and security protections.

Required capabilities:

- Multiple simulated institutions
- Local model training
- Federated aggregation
- Secure communication
- Privacy-risk measurement
- Model-performance comparison
- Failure and malicious-client handling

Evaluation criteria:

- Improvement over local-only training
- Privacy leakage risk
- Communication overhead
- Robustness
- Scalability
- Convergence

The prototype must demonstrate a complete workflow using
representative synthetic healthcare data, with measurable results.


# 3. Product Vision

Build a distributed healthcare AI collaboration platform where
independent hospitals can participate in federated learning while
retaining ownership and control of their patient data.

The system must have:

1. A central federation administrator dashboard.
2. Independent hospital dashboards.
3. Hospital-level dataset management.
4. A task and model configuration system.
5. A real federated learning engine.
6. Local and global model management.
7. Patient-level privacy protection.
8. A privacy and security monitoring center.
9. A model performance comparison laboratory.
10. An interactive failure and threat simulation environment.
11. Local prediction interfaces.
12. A dedicated hackathon demonstration mode.

Build a reusable, model-agnostic and task-configurable platform.

The prediction problem must be configurable independently from
the underlying federated learning infrastructure.


# 4. Definition of a Complete Product

The application is complete only when a user can:

- Start the entire application using a documented startup command.
- Open the application in a browser.
- Log in as a central administrator.
- Log in independently as any participating hospital.
- View different dashboards according to their role.
- Generate and manage synthetic hospital datasets.
- Configure prediction tasks and compatible models.
- Train independent local models.
- Create and start a federation.
- Invite hospitals to participate.
- Accept or decline participation from hospital dashboards.
- Observe real training progress.
- Observe actual model aggregation.
- Configure privacy protections.
- Compare local and global model performance.
- Inspect privacy expenditure.
- Simulate hospital disconnection.
- Simulate faulty or harmful model updates safely.
- Observe rejection, recovery and rollback decisions.
- Perform predictions using synthetic patient cases.
- Download experiment reports.
- Restart the system without losing completed experiment history.

Every major feature must be accessible through the frontend.

No fake dashboards.
No hardcoded performance results.
No artificial training progress.
No nonfunctional buttons.
No placeholder charts presented as real measurements.
No TODO-only modules.
No random numbers presented as calculated security metrics.

Use synthetic data for demonstrations, but execute the actual
algorithms and calculations.


# 5. Technology Stack

Use the following preferred stack unless repository constraints
or verified technical incompatibilities require an alternative.

## Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- Lucide React
- Recharts or Apache ECharts
- React Flow for federation topology
- TanStack Query
- WebSockets or Server-Sent Events for live updates

Build a professional, responsive web application.

## Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- PostgreSQL for central metadata
- Independent SQLite or PostgreSQL databases for hospitals
- Redis for suitable background coordination
- Background workers for long-running training jobs

## Machine Learning

- PyTorch
- NumPy
- pandas
- scikit-learn
- Opacus
- NVIDIA FLARE as the preferred federated runtime

Evaluate NVIDIA FLARE compatibility with our required workflow
before adopting it.

Implement a clean federated runtime interface so the platform can
use an alternative custom runtime if necessary.

Exactly one runtime must own the active federated round lifecycle.

Avoid implementing two competing orchestration systems.

## Infrastructure

- Docker
- Docker Compose
- NGINX
- TLS and mutual TLS
- Environment-based configuration
- Persistent volumes
- Structured logging
- Health checks

## Testing

- pytest
- Frontend component tests
- Playwright end-to-end testing
- API integration tests
- Distributed workflow tests
- Privacy boundary tests
- Failure recovery tests

All essential features must run on CPU.

GPU acceleration should be optional.

The primary development environment is Windows with Docker Desktop.
Ensure setup is practical for this environment.


# 6. Distributed System Architecture

Implement the following logical architecture.

                     Web Application
                            |
                  API Gateway / NGINX
                            |
                  Central Admin Service
                            |
          +-----------------+-----------------+
          |                 |                 |
    Federation         Model Registry     Monitoring
      Runtime          and Metadata       and Audit
          |
     Secure Communication
          |
    +-----+-----+-----+-----+-----+
    |           |     |     |     |
 Hospital A     B     C     D     E
    |           |     |     |     |
 Local DB     Local databases and training engines


Each hospital must have:

- Independent service identity.
- Independent database.
- Independent patient dataset.
- Independent local training engine.
- Independent privacy accountant.
- Independent local model storage.
- Independent prediction capability.
- Independent security and audit records.
- Independent dashboard access.

The central server must never receive or store raw patient records.

Hospital services must not directly access another hospital's
private storage.

Use separate service processes or containers to demonstrate
actual distributed execution.

Do not simulate all hospitals as simple entries in a central
patient database.

UI requests for hospital-specific data must be routed through
the authorized hospital service. Never expose another hospital's
records through central APIs.


# 7. User Roles and Authentication

Implement secure authentication and role-based authorization.

## Central Federation Administrator

Can:

- Register and manage hospitals.
- Monitor hospital connectivity.
- Create federations.
- Configure experiments.
- Manage the approved task and model catalog.
- Start, pause, resume and stop training.
- Configure permitted privacy settings.
- View approved aggregate results.
- Inspect security incidents.
- Review accepted global models.
- Export federation reports.

Cannot:

- Access hospital patient records.
- Access patient identity mappings.
- View individual patient predictions.
- Access hospital databases directly.

## Hospital Administrator

Can:

- Manage their own synthetic patient dataset.
- View local data quality.
- Train local models.
- Accept or reject federation invitations.
- Configure local privacy limits.
- Inspect local training progress.
- Compare local and global models.
- Review their own participation history.
- Perform predictions on synthetic cases.
- Disconnect and reconnect their hospital.

Cannot access other hospitals' private information.

## Researcher / Viewer

Can:

- View authorized experiment summaries.
- Compare models.
- Inspect approved research results.
- View aggregate privacy and performance metrics.

Cannot modify experiments or access raw records.

## Demo Mode

Provide easy access to seeded demonstration accounts.

Allow convenient role switching through an explicit,
development-only demo mode.

Ensure role switching still enforces backend authorization.

Clearly mark demonstration credentials and disable demo shortcuts
outside the demonstration environment.


# 8. Hospital Simulation

Initially create five independent simulated hospitals.

| Hospital | Patients |
|----------|----------|
| City General Hospital | 500 |
| Sunrise Medical Center | 750 |
| Green Valley Hospital | 1000 |
| Metropolitan Healthcare | 1250 |
| National Medical Institute | 1500 |

Use fictional institutions and synthetic patient data.

Each hospital must have different:

- Patient demographics
- Disease prevalence
- Feature distributions
- Patient population size
- Risk distributions
- Data quality characteristics

Support both IID and non-IID dataset generation.

Provide controls for:

- Number of hospitals
- Number of patients
- Dataset seed
- Class imbalance
- Data heterogeneity
- Missing-value simulation
- Participating hospital selection

Synthetic data must contain meaningful statistical relationships
between inputs and outcomes.

Do not generate completely independent random labels.

The synthetic generator must support reproducible experiments.

Allow the system to scale to additional hospital instances.


# 9. Patient-Level Privacy

Hospital privacy and individual patient privacy are separate
requirements.

Never include actual patient names in the ML pipeline.

Assign a unique local patient index such as:

P-00001
P-00002
P-00003

Patient indices must remain local.

Never include patient indices in:

- Model features
- Gradients as explicit identifiers
- Federated messages
- Central database records
- Central audit logs
- Exported experiment reports

The hospital's local dataset interface may display synthetic
records using authorized local-only references where appropriate.

Never send those references to the central federation.

Exclude direct identifiers, contact information, addresses,
government IDs and unnecessary free-text fields.

Demonstrate pseudonymization and data minimization.

Do not claim that pseudonymization alone guarantees anonymity.

Implement patient-level dataset splitting before training.

Prevent the same patient from appearing in both training
and testing datasets.


# 10. Task-Configurable and Model-Agnostic Architecture

Build an extensible task registry and model registry.

Each prediction task must define:

- Task ID
- Task version
- Task name
- Description
- Required features
- Feature order
- Feature types
- Feature units
- Preprocessing rules
- Prediction time
- Target variable
- Output interpretation
- Compatible models
- Evaluation metrics
- Validation thresholds

Each model must define:

- Model ID
- Architecture
- Version
- Input and output dimensions
- Parameter names
- Parameter shapes
- Initialization strategy
- Loss function
- Supported optimizers
- Compatible aggregation methods
- Differential privacy compatibility


## Initial tasks

Implement at least the following two complete prediction tasks.

### Task 1 — Hospital Readmission Prediction

Predict the probability of an unplanned readmission within
30 days of discharge.

Models:

- Logistic Regression
- Multilayer Perceptron

Metrics:

- Accuracy
- Precision
- Recall
- F1-score
- ROC-AUC
- Average precision
- Brier score
- Confusion matrix

### Task 2 — Length-of-Stay Prediction

Predict expected hospital stay duration at admission.

Models:

- Linear Regression
- Compatible neural network regression model

Metrics:

- MAE
- RMSE
- R-squared

Do not use information unavailable at the prediction time.

Support adding future healthcare tasks such as diabetes risk
and heart disease classification without modifying the shared
federation scheduler.

Never aggregate incompatible models or tasks.

Changing a task or model must create a new experiment with
independent weights and version history.


# 11. Central Federation Dashboard

Create a complete central administrator dashboard with the
following pages.

## 11.1 Overview

Display:

- Total registered hospitals
- Connected hospitals
- Active federations
- Current training round
- Global model performance
- Training progress
- Privacy expenditure summaries
- Total synthetic training population
- Communication overhead
- Security incidents
- Recent activity
- System health

Include interactive charts and live status updates.

## 11.2 Federation Network

Create an interactive network topology.

Display:

- Central federation server
- Hospital nodes
- Hospital connection status
- Current model version
- Training status
- Aggregation status
- Communication activity
- Participation status
- Privacy protection status

Use visual states for:

- Online
- Offline
- Training
- Waiting
- Uploading
- Aggregating
- Rejected
- Suspended
- Privacy budget exhausted

Visual activity must correspond to real system events.

Clicking a hospital should reveal authorized metadata and
performance summaries.

Never display patient records here.

## 11.3 Hospital Management

Implement:

- Hospital registration
- Hospital enrollment
- Certificate status
- Connectivity status
- Participation history
- Hospital contribution history
- Authorized model performance
- Privacy policy compatibility
- Enable or disable future participation

## 11.4 Experiment Creation Wizard

Create a guided multi-step workflow.

Step 1 — Select prediction task

Step 2 — Select compatible model

Step 3 — Select participating hospitals

Step 4 — Configure training

- Communication rounds
- Local epochs or steps
- Learning rate
- Batch size
- Optimizer
- Aggregation strategy

Step 5 — Configure privacy

- Differential privacy
- Target epsilon
- Delta
- Gradient clipping
- Privacy accounting
- Secure aggregation when supported

Step 6 — Configure resilience

- Minimum valid participants
- Timeout
- Update size limits
- Validation thresholds
- Recovery policy

Step 7 — Review and launch

Display a complete experiment configuration summary.

Validate compatibility before enabling launch.

## 11.5 Live Training Monitor

Display actual:

- Round number
- Active hospitals
- Individual hospital progress
- Training loss where authorized
- Global validation metrics
- Accuracy or regression metrics
- Privacy budget consumption
- Upload and download bytes
- Round duration
- Aggregation contributions
- Rejected updates
- Estimated completion time when supported by observations

Include live charts, event timeline, pause, resume and stop controls.

## 11.6 Model Registry

Display:

- Global model versions
- Associated task
- Model architecture
- Training configuration
- Participating hospitals
- Evaluation metrics
- Privacy guarantees and limitations
- Creation timestamp
- Validation outcome
- Model comparison
- Rollback controls

Rollback must restore a previously accepted compatible model.

Rollback must never reset privacy expenditure.


# 12. Individual Hospital Dashboards

This is a mandatory feature.

Each hospital must have its own independent dashboard and
authenticated session.

Do not build a central dashboard with only a hospital selector
that exposes every hospital's data.

Create the following pages for each hospital.

## 12.1 Hospital Overview

Display:

- Hospital identity
- Local synthetic patient count
- Local dataset health
- Local model performance
- Available privacy budget
- Federation connection
- Current training progress
- Latest global model
- Collaboration benefit
- Recent local activity

## 12.2 Local Dataset Manager

Provide:

- Generate synthetic data
- View authorized synthetic data locally
- Local feature statistics
- Missing-value analysis
- Class distribution
- Data quality checks
- Training and testing split
- Feature schema validation
- Data minimization status

Any file import capability must be constrained to approved
synthetic demonstration data.

No real patient data should be uploaded.

## 12.3 Local Training Center

Allow a hospital to:

- Choose a prediction task.
- Select a compatible model.
- Configure training settings.
- Start standalone training.
- Observe real training progress.
- View local validation metrics.
- Save its local model.
- Review training history.

## 12.4 Federation Participation

Display incoming federation invitations.

Show:

- Federation name
- Prediction task
- Model architecture
- Expected training duration when estimable
- Requested privacy settings
- Expected privacy expenditure
- Information that will leave the hospital
- Participation requirements

Allow:

- Accept invitation
- Decline invitation
- Withdraw from future rounds
- Inspect participation history

## 12.5 Local vs Global Comparison

Compare the hospital's local model and received global models
on the same held-out local test dataset.

Provide:

- Side-by-side metrics
- Improvement or degradation
- Confusion matrices for classification
- ROC curves
- Regression error charts where applicable
- Training time
- Privacy expenditure
- Communication cost

Show negative collaboration outcomes honestly.

## 12.6 Privacy Center

Display:

- Local pseudonymization status
- Protected patient population
- Privacy budget
- Cumulative epsilon
- Delta
- Clipping configuration
- Noise multiplier
- Local privacy ledger
- Historical privacy expenditure
- Approved outbound message fields
- Privacy warnings

## 12.7 Local Prediction Playground

Allow users to enter synthetic medical features or select
an approved synthetic example.

Display predictions from:

- Local-only model
- Federated model
- Differentially private federated model

Show prediction differences, units and model versions.

Perform inference entirely within the hospital service.

Never send individual prediction inputs or outputs to the
central server.

Display a clear educational-use and clinical decision-support
disclaimer.


# 13. Federated Learning Engine

Implement genuine federated training.

Training lifecycle:

1. Central administrator creates an experiment.
2. Participating hospitals receive invitations.
3. Hospitals accept and pass compatibility checks.
4. The system freezes the experiment configuration.
5. Initialize the global model.
6. Distribute the same model state to participating hospitals.
7. Hospitals train independently using their own datasets.
8. Apply configured privacy protections.
9. Submit compatible model updates securely.
10. Authenticate and validate updates.
11. Aggregate valid contributions.
12. Evaluate the candidate global model.
13. Accept or reject the candidate.
14. Save the accepted version and audit history.
15. Distribute the latest accepted model.
16. Continue until the stopping condition is reached.

Implement:

- Sample-weighted FedAvg
- Configurable communication rounds
- Local model training
- Model weight differences
- Dynamic parameter layouts
- Model versioning
- Quorum enforcement
- Timeouts
- Duplicate submission handling
- Recovery after interruptions

Use the registered eligible training count for weighting.

Never trust an arbitrary weighting value supplied by a hospital.

Support FedProx as an additional experimental aggregation workflow
for heterogeneous data once baseline FedAvg is working.

Keep all server-side training decisions observable through the
dashboard.


# 14. Accuracy vs Privacy Research Laboratory

This is a major innovation component.

Build a dedicated interactive research dashboard that allows
users to investigate the relationship between predictive
performance and privacy.

Implement these experiment modes:

1. Local-only training
2. Standard federated learning
3. Federated learning with patient-level DP-SGD
4. Federated learning with secure aggregation where supported
5. Optimized private federated training

For the optimized private training mode, investigate:

- Privacy-compatible adaptive gradient clipping
- Independently generated synthetic pretraining
- Private fine-tuning
- Appropriate batch-size selection
- Privacy-aware training schedules
- Early stopping with appropriate privacy accounting
- Distributed differential privacy as an advanced extension

Do not claim an optimized approach improves performance until
experiments demonstrate it.

Implement charts for:

- Predictive quality vs epsilon
- Model loss vs rounds
- Privacy expenditure vs rounds
- Accuracy vs communication cost
- Local vs global model performance
- Privacy leakage vs model utility
- Worst-performing hospital
- Collaboration benefit per hospital

Allow users to select multiple completed experiments and
compare their results.

Provide privacy configurations for demonstration, with
configurable numerical budgets.

Explain epsilon and delta in plain language.

Do not assign arbitrary privacy percentages.

Do not silently reduce privacy protections to improve accuracy.

Do not use unvalidated distributed-noise formulas.

Implement advanced mechanisms only through technically sound,
reviewed components.

If an advanced technique cannot be supported in the current
environment, clearly mark it as unavailable and document
the technical limitation.


# 15. Privacy Risk Measurement

Implement actual privacy-risk evaluation.

Include:

- Cumulative differential privacy accounting
- Patient-level contribution controls
- Local membership-inference evaluation using synthetic data
- Training and test performance gap
- Model memorization indicators
- Privacy expenditure per training round
- Outbound message schema validation

Perform membership-inference evaluation locally using synthetic
training and held-out records.

Show empirical attack ROC-AUC.

Explain that an attack ROC-AUC near 0.5 indicates chance-level
performance for that specific test.

Never present empirical leakage testing as proof of complete privacy.

Distinguish:

- Patient identity protection
- Hospital data ownership
- Communication encryption
- Individual model-update confidentiality
- Patient-level differential privacy

Display the actual protection status of each mechanism.


# 16. Security and Resilience Laboratory

Create a dedicated interactive simulation environment.

The administrator must be able to trigger controlled failure
scenarios inside the synthetic demonstration network.

Supported scenarios:

- Hospital disconnection
- Slow hospital response
- Hospital timeout
- Invalid update shape
- Nonfinite numerical update
- Duplicate update
- Stale model version
- Incompatible task
- Excessive update magnitude
- Privacy budget exhaustion
- Controlled synthetic label corruption
- Insufficient participating hospitals

Show the system's response in real time.

Implement defensive mechanisms:

- Mutual TLS authentication
- Role-based authorization
- Strict payload validation
- Update magnitude limits
- Model compatibility verification
- Registered participation checks
- Independent validation
- Contribution monitoring
- Quorum enforcement
- Recovery and rollback
- Structured security event logs

Maintain a clear distinction between simulation events,
actual detected failures and genuine security guarantees.

Demonstrate that an invalid or failed hospital cannot
automatically corrupt the accepted global model.

Do not claim universal malicious-client protection.


# 17. Secure Communication and Aggregation

Configure actual authenticated encrypted communication
between participating services.

Implement:

- TLS
- Mutual TLS
- Individual hospital certificates
- Certificate validation
- Authorized enrollment
- Credential isolation
- Replay and duplicate handling

For secure aggregation, evaluate NVIDIA FLARE's supported
encrypted aggregation capabilities or another established,
reviewed implementation.

Never implement homemade cryptographic algorithms.

If secure aggregation is enabled, clearly explain which
individual update checks are no longer available to the server.

Do not display fabricated individual contribution measurements
when the aggregation protocol intentionally hides them.

Provide separate operating modes when privacy and inspection
requirements are incompatible.

Distinguish simulation-mode security from provisioned
network security.


# 18. Analytics and Experiment Reports

Implement an analytics dashboard covering all evaluation
criteria in the problem statement.

## Predictive performance

- Local baseline
- Global model
- Private global model
- Average hospital improvement
- Worst hospital performance
- Number of hospitals benefiting
- Task-specific classification or regression metrics

## Privacy

- Epsilon
- Delta
- Privacy expenditure
- Membership-inference results
- Protection mechanisms enabled
- Privacy assumptions and limitations

## Communication

- Actual bytes uploaded
- Actual bytes downloaded
- Total communication volume
- Per-round communication
- Payload size
- Communication overhead

## Robustness

- Connected hospitals
- Missing hospitals
- Rejected updates
- Successful rounds
- Failed rounds
- Recovery time
- Validation failures

## Scalability

- Experiments with 3, 5 and 10 hospitals
- CPU usage
- Memory usage
- Training duration
- Communication growth

## Convergence

- Validation loss over rounds
- Performance over rounds
- Best accepted model
- Rounds required to reach a defined performance target

Provide downloadable:

- PDF experiment reports
- CSV metric summaries
- JSON experiment configurations
- Model cards
- Audit summaries

Reports must exclude patient-level information.


# 19. UI/UX Design Requirements

Build a polished, enterprise-grade healthcare AI platform
suitable for a national-level hackathon demonstration.

Design direction:

- Modern clinical technology aesthetic
- Professional and trustworthy appearance
- Clean typography
- High-quality charts
- Consistent spacing
- Responsive layouts
- Accessible color contrast
- Minimal visual clutter
- Light and dark themes
- Subtle meaningful animations
- Clear loading, empty, success and failure states

Suggested color palette:

- Deep navy
- Healthcare teal
- Cyan
- White
- Slate gray
- Emerald for success
- Amber for warnings
- Red for critical incidents

Provide:

- Collapsible sidebar
- Consistent top navigation
- Breadcrumbs
- Notification center
- User profile menu
- Search and filters
- Interactive tables
- Contextual tooltips
- Confirmation dialogs
- Detailed error messages
- Export controls

Explain difficult federated learning concepts using short
tooltips and accessible language.

Ensure every displayed metric has a clear meaning, unit,
data source and interpretation.

Avoid excessive gradients, generic placeholder cards,
decorative elements without purpose and unnecessary animations.

The application must look like a cohesive software product.


# 20. Hackathon Demonstration Mode

Create a dedicated guided demo experience that judges can
complete in approximately 5 to 10 minutes, subject to the
available hardware.

Include:

- Preconfigured synthetic hospitals
- Ready-to-use demonstration accounts
- Prepared synthetic datasets
- Small CPU-friendly models
- Quick training configuration
- Guided demonstration steps
- Resettable demo environment
- Clear explanation of each stage

The intended demonstration journey is:

1. Open the central administrator dashboard.
2. View five independent hospitals.
3. Log in to one hospital.
4. Inspect its local synthetic dataset.
5. Demonstrate patient identity protection.
6. Train a local model.
7. Return to the central dashboard.
8. Configure a federated experiment.
9. Show hospitals accepting participation.
10. Start actual federated training.
11. Observe live model aggregation.
12. Compare local and global performance.
13. Enable differential privacy in a new experiment.
14. Compare accuracy and privacy expenditure.
15. Disconnect a hospital.
16. Trigger a controlled invalid update.
17. Demonstrate recovery or rejection.
18. Perform a local prediction.
19. Download the experiment report.

Provide a quick demonstration mode and a detailed research mode.

Both modes must use real computations.

If previously completed experiments are provided for
demonstration, label them as recorded results and retain
their actual configurations and provenance.

Never reset privacy accounting for overlapping patient data
during a demo reset. Generate a fresh synthetic cohort when needed.


# 21. Suggested Repository Structure

Maintain a modular monorepo similar to:

project/
├── AGENTS.md
├── README.md
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── layouts/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── stores/
│   │   └── types/
├── backend/
│   ├── api/
│   ├── authentication/
│   ├── configuration/
│   ├── database/
│   └── services/
├── hospital/
│   ├── datasets/
│   ├── preprocessing/
│   ├── training/
│   ├── privacy/
│   ├── evaluation/
│   └── inference/
├── federation/
│   ├── runtime/
│   ├── aggregation/
│   ├── controllers/
│   ├── validation/
│   └── registry/
├── simulation/
├── analytics/
├── infrastructure/
│   ├── docker/
│   ├── nginx/
│   └── certificates/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── privacy/
│   ├── security/
│   └── e2e/
├── scripts/
├── docs/
├── docker-compose.yml
└── .env.example

Adapt the structure when justified by the actual implementation.


# 22. Development Execution Strategy

Implement the project in small, independently verifiable phases.

## Phase 1
Repository setup, architecture, environment configuration,
Docker infrastructure and application shell.

## Phase 2
Authentication, authorization, central administration and
independent hospital services.

## Phase 3
Synthetic data generation, local storage, patient privacy
and hospital dashboards.

## Phase 4
Task registry, model registry, local training and prediction.

## Phase 5
Federated runtime, genuine model aggregation and secure
communication.

## Phase 6
Central experiment wizard, federation network visualization
and live monitoring.

## Phase 7
Differential privacy, privacy accounting and leakage measurement.

## Phase 8
Model comparisons and accuracy-privacy research laboratory.

## Phase 9
Failure simulation, resilience controls, security monitoring
and recovery workflows.

## Phase 10
Secure aggregation evaluation and compatible advanced privacy
improvements.

## Phase 11
Reporting, experiment analytics and guided hackathon demo.

## Phase 12
End-to-end verification, UI refinement, performance improvements,
documentation and final launch.

Within every phase:

- Implement complete functional slices.
- Connect frontend, backend and persistence.
- Verify functionality through tests and browser interaction.
- Follow the commit and push policy in AGENTS.md.
- Keep the application runnable after each completed slice.

Maintain a PROJECT_STATUS.md file containing:

- Completed features
- Current phase
- Remaining work
- Known issues
- Architecture decisions
- Verification results
- Next implementation step

Continue autonomously between phases.

Do not stop at the planning stage.

Do not require confirmation for routine technical decisions.

Respect explicit approval requirements, repository policies
and destructive-action safeguards.

If a technical approach fails, investigate alternatives and
continue with independent work.


# 23. Verification Requirements

The following are mandatory before declaring completion.

## Functional verification

- Launch the complete system.
- Verify central dashboard login.
- Verify independent hospital logins.
- Verify hospital data isolation.
- Generate synthetic datasets.
- Run local training.
- Run actual federated training.
- Run private federated training.
- Verify global model updates.
- Verify model versioning.
- Verify experiment persistence.
- Verify local prediction.
- Verify report downloads.

## Browser verification

Open and interact with the application through a browser.

Test all major workflows visually.

Check:

- Navigation
- Forms
- Tables
- Charts
- Live updates
- Buttons
- Dashboard switching
- Responsive layouts
- Error messages
- Empty states
- Loading states

Do not assume the frontend works simply because it compiles.

## Security verification

Verify:

- A hospital cannot access another hospital's dataset.
- A central administrator cannot retrieve patient records.
- Unauthorized clients cannot contribute.
- Patient identifiers never enter model parameters or outbound
  training messages.
- Privacy budgets cannot be silently reset.
- Duplicate updates are handled correctly.
- Invalid updates are rejected.
- A failed quorum cannot publish a model.
- TLS authentication is genuinely active in the secured mode.

## Federated training verification

Use the numerical aggregation example from AGENTS.md to
verify correct weighting.

Verify that changing reported local optimizer steps cannot
manipulate the configured sample weighting.

Verify that model parameters for incompatible tasks cannot
be combined even when their dimensions match.


# 24. Documentation Deliverables

Create and maintain:

- README.md
- AGENTS.md
- PROJECT_STATUS.md
- SETUP.md
- ARCHITECTURE.md
- API_DOCUMENTATION.md
- PRIVACY_AND_SECURITY.md
- FEDERATED_LEARNING.md
- EXPERIMENT_RESULTS.md
- DEMO_GUIDE.md
- TROUBLESHOOTING.md

Include:

- System architecture diagrams
- Deployment instructions
- Startup commands
- Demonstration accounts
- Environment requirements
- Technical decisions
- Privacy mechanisms
- Assumptions and limitations
- Measured experiment results
- Known issues
- Security considerations
- Future enhancements

Use one-command startup wherever practical.

Provide a documented equivalent of:

docker compose up --build

Also provide convenient Windows startup and shutdown scripts.

Manage credentials securely and never commit generated secrets.


# 25. Final Completion Criteria

Do not declare this project complete merely because:

- The backend starts.
- An API endpoint responds.
- Tests pass.
- A model trains in isolation.
- The frontend compiles.
- Docker containers start.
- Static sample data appears on a dashboard.

The project is complete when the full application runs,
all required workflows are connected, the user can operate
the system through the graphical interface, and the core
hackathon demonstration has been verified end to end.

At completion, provide:

1. Running application URLs.
2. Demonstration login information through an appropriate
   secure local mechanism.
3. Startup and shutdown instructions.
4. A summary of implemented features.
5. Actual training results.
6. Actual privacy measurements.
7. Performance comparisons.
8. Security and failure simulation results.
9. Verification commands and outcomes.
10. Known limitations.
11. A step-by-step hackathon presentation guide.
12. Git branch, commit and pull request status.

Leave the application running locally when the environment
supports it so that I can immediately explore the product.

Do not fabricate functionality, privacy guarantees, security
protections or experimental results.

Prioritize a working, polished, measurable and technically
defensible end-to-end prototype.

START BY INSPECTING THE REPOSITORY, PRESENT THE IMPLEMENTATION
PLAN, AND THEN BEGIN IMPLEMENTING THE COMPLETE PRODUCT.

CONTINUE UNTIL THE FULL REQUIRED PROTOTYPE IS OPERATIONAL
OR A GENUINE BLOCKER REQUIRES USER INTERVENTION.