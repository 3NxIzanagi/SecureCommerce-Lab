# SecureCommerce Lab - Phase 07 Evaluation

Date: 2026-12-11
Development baseline: a0b870c

## 1. Evaluation Baseline

### 1.1. Evidence Reconciliation

Seven existing evidence artifacts passed SHA-256
reference comparison.

The Phase 06 JSON and Markdown reports were
reproduced from the original selected evidence.

Historical source provenance remains unchanged.

### 1.2. Evidence Inventory

| Evidence type | Observations |
|---|---:|
| FUNCTIONAL | 126 |
| CONTROL | 9 |
| SIMULATION | 10 |
| PERFORMANCE | 180 |
| SECURITY | 0 |
| Total | 325 |

The combined inventory is heterogeneous and does
not represent independent security experiments.

### 1.3. Evaluation Coverage

| Coverage indicator | Represented | Inventory |
|---|---:|---:|
| Functional cases imported | 126 | 144 |
| Dedicated control cases imported | 9 | 62 |
| Control identifiers in CONTROL evidence | 4 | 18 |
| Primary threat categories with empirical outcomes | 0 | 6 |

These are evidence representation indicators,
not percentages of application security.

Existing test results outside the imported
inventory must not be interpreted as failures.

### 1.4. Control Evidence Representation

| Control | Imported observations |
|---|---:|
| SC-01 | 2 |
| SC-02 | 0 |
| SC-03 | 5 |
| SC-04 | 0 |
| SC-05 | 0 |
| SC-06 | 0 |
| SC-07 | 0 |
| SC-08 | 0 |
| SC-09 | 0 |
| SC-10 | 0 |
| SC-11 | 0 |
| SC-12 | 0 |
| SC-13 | 0 |
| SC-14 | 0 |
| SC-15 | 1 |
| SC-16 | 0 |
| SC-17 | 0 |
| SC-18 | 1 |

Unrepresented control identifiers:

SC-02, SC-04, SC-05, SC-06, SC-07, SC-08, SC-09, SC-10, SC-11, SC-12, SC-13, SC-14, SC-16, SC-17

Zero imported observations does not establish
that a control is absent or ineffective.

### 1.5. Quantitative Baseline

| Metric | Result |
|---|---:|
| FTPR | 100 percent (126/126) |
| CVPR | 100 percent (9/9) |
| SOR | 100 percent (10/10) |
| ASR | N/A |
| APR | N/A |
| FPR | N/A |

The synthetic model rate represents agreement
with declared model properties.

Performance observations represent one
in-process benchmark with three workloads.

### 1.6. Remaining Evaluation Requirements

- Extend justified defensive component evidence.
- Preserve source and fixture provenance.
- Produce descriptive results and figures.
- Assess performance trade-offs.
- Document residual risks and unresolved requirements.
- Distinguish demonstrated properties from assumptions.

No empirical attack effectiveness claim is supported
by the current consolidated evidence.

Checksums support artifact integrity comparison
but do not establish independent authenticity.

## 2. Extended Defensive Verification

Task: 70
Reference revision: 03c5173
Date: 2026-12-11

### 2.1. Selected Component Evidence

| Control | Verified component property | Cases |
|---|---|---:|
| SC-05 | CSP header properties | 6 |
| SC-06 | HttpOnly configuration and attributes | 2 |
| SC-11 | SameSite configuration and attributes | 2 |
| SC-12 | Trusted-origin policy assertions | 5 |
| SC-15 | Centralised authorisation helpers | 10 |
| Total | Selected defensive verification | 25 |

Selected CVPR: 100 percent (25/25).

The existing classification adapter was reused.

The Phase 07 registry adds 25 unique control test
identities without duplicating the previous nine cases.

### 2.2. Updated Evidence Representation

| Indicator | Previous | Updated |
|---|---:|---:|
| Imported dedicated control cases | 9/62 | 34/62 |
| Represented control identifiers | 4/18 | 8/18 |
| Heterogeneous evidence inventory | 325 | 350 |

The Phase 06 report is preserved unchanged.
The updated inventory describes separate evidence batches.

### 2.3. Evidence Artifacts

Raw JUnit evidence:

    evidence/phase07/cp70-control-assurance.xml

SHA-256:

    7b051d3b6c888e4ba999dcbb30cc897a7a1488d6314d3d98ed00ed2b23524a43

Processed CONTROL evidence:

    evidence/phase07/cp70-control-records.json

SHA-256:

    26bcef288a436dea6424b137d8e2be6bb3083d3194f8845d842028038c0270fa

### 2.4. Limitations

Header assertions do not prove browser enforcement.

Isolated authorisation helpers do not independently
prove end-to-end resource ownership enforcement.

The selected control cases do not establish complete
defense effectiveness or production security.

Results from different historical revisions are
retained with their respective provenance.

ASR, APR and FPR remain undefined.

No application protection or runtime configuration
was modified.

## 3. Mapping Reconciliation and Results Analysis

Tasks: 70R and 71
Date: 2026-12-11
Reference revision: 7a4bb6b

### 3.1. Control Mapping Correction

Ten centralised authorisation helper observations
were incorrectly associated with SC-15.

The authoritative control register identifies SC-14
as the centralised default-deny policy.

SC-15 remains associated with access violation logging.

The corrected registry replaces SC-15 with SC-14
for these ten observations only.

The original JUnit evidence and original processed
records remain unchanged.

The corrected JSON artifact supersedes the incorrect
control associations documented in Section 2.

No additional measurements were collected during
this correction.

Historical provenance and test outcomes were preserved.

### 3.2. Corrected Evidence Inventory

| Category | Observations |
|---|---:|
| FUNCTIONAL | 126 |
| CONTROL | 34 |
| SIMULATION | 10 |
| PERFORMANCE | 180 |
| SECURITY | 0 |
| Total | 350 |

| Indicator | Result |
|---|---:|
| Functional case representation | 126/144 |
| Control case representation | 34/62 |
| Control identifier representation | 9/18 |
| Threat categories with empirical outcomes | 0/6 |

The corrected control distribution includes ten SC-14
observations and one SC-15 observation.

### 3.3. Descriptive Metrics

| Metric | Result |
|---|---:|
| FTPR | 100 percent (126/126) |
| CVPR | 100 percent (34/34) |
| SOR | 100 percent (10/10) |
| ASR | N/A |
| APR | N/A |
| FPR | N/A |

The combined CVPR summarizes selected component
assertions across two historical evidence batches.

It does not establish comprehensive control effectiveness.

### 3.4. Performance Trade-offs

The secured variant exhibited median overhead between
16.06 and 42.29 percent across three catalogue workloads.

Absolute median latency increased by approximately
0.09 to 0.22 milliseconds.

These results characterize the measured in-process
configuration only.

No causal attribution to individual controls or
inferential significance is claimed.

### 3.5. Visualization

The results analysis module generates CSV tables,
a consolidated JSON summary and two 300-DPI PNG figures.

The figures describe imported control evidence counts
and measured median catalogue latency.

Source module:

    evaluation/adef/results_analysis.py

### 3.6. Artifact Traceability

- evidence/phase07/cp70r-control-records.json: 26b5846a38c29517f3a7d991d60c98dc7c94a4157a935fadb9d0cca6bc6c8d18
- evidence/phase07/cp71-results/analysis.json: fd73c1837f467b820047804da9fa352c6d2fbfb443e5fabb32619fad517fdfa0
- evidence/phase07/cp71-results/control-coverage.csv: 32b74401b7b519f60f0728b93facf0117de5a6a849dbcd96e255e1f42cf75c4c
- evidence/phase07/cp71-results/control-coverage.png: e4b58cdd702c79bb8101132ffa289384c732f4c25f0af5b444c0ebee42145f07
- evidence/phase07/cp71-results/performance.csv: 715994a22f4c7647227a0ec08b29d267eba41de6d9cec5695209ffaacd69bc20
- evidence/phase07/cp71-results/performance.png: 7dc7dac9daeea0a01150d46eecd75c00a22fbd41a5dd40024edccc86ef8f700e

### 3.7. Limitations

The corrected mapping improves evidence attribution,
not measured security effectiveness.

The 350 observations are heterogeneous and do not
represent independent attack experiments.

The generated figures must retain their evaluation scope.

The original Phase 06 reports remain unchanged.

No empirical attack outcome is claimed.

Residual risk assessment and final evaluation
acceptance remain pending.

## 4. Residual Risk and Evaluation Closure

Task: 72
Date: 2026-12-11
Reference revision: c05d46e

### 4.1. Final Evidence Reconciliation

Fifteen evidence artifacts passed SHA-256
reference comparison.

The corrected control records preserve the
original outcomes and historical provenance.

Ten authorisation observations were reassigned
from SC-15 to SC-14 without new measurements.

The consolidated inventory contains 350
heterogeneous observations.

| Evidence type | Observations |
|---|---:|
| FUNCTIONAL | 126 |
| CONTROL | 34 |
| SIMULATION | 10 |
| PERFORMANCE | 180 |
| SECURITY | 0 |
| Total | 350 |

### 4.2. Final Quantitative Results

| Metric | Result | Scope |
|---|---|---|
| FTPR | 100 percent (126/126) | Selected historical regression |
| CVPR | 100 percent (34/34) | Selected component assertions |
| SOR | 100 percent (10/10) | Synthetic property model consistency |
| ASR | N/A | No eligible empirical observations |
| APR | N/A | No eligible empirical observations |
| FPR | N/A | No eligible empirical observations |

The performance evaluation contains 180 measured
observations across three legitimate workloads.

Observed median overhead ranges from 16.06
to 42.29 percent.

Absolute median latency increases range from
approximately 0.09 to 0.22 milliseconds.

No inferential statistical significance or causal
attribution to individual controls is claimed.

### 4.3. Evaluation Coverage

| Indicator | Result |
|---|---:|
| Imported functional cases | 126/144 |
| Imported dedicated control cases | 34/62 |
| Represented control identifiers | 9/18 |
| Primary threat categories with empirical outcomes | 0/6 |

Evidence representation is not a measure of
security effectiveness or risk reduction.

Historical results outside the consolidated
inventory are not automatically classified
as failed observations.

### 4.4. Residual Evaluation Limitations

| Threat category | Remaining evaluation limitation |
|---|---|
| V01 - SQL Injection | No empirical attack outcomes |
| V02 - XSS | Browser-level enforcement not established |
| V03 - OS Command Injection | No dedicated outcome in consolidated report |
| V04 - CSRF | Complete browser-level behaviour not established |
| V05 - IDOR | Comprehensive end-to-end effectiveness not established |
| V06 - Brute-force | Empirical prevention effectiveness not measured |

Additional limitations include:

- Local HTTP does not establish transport confidentiality.
- Process-local authentication throttling is not distributed enforcement.
- Logging response preservation does not prove durable event delivery.
- Historical working-tree provenance is incomplete.
- Synthetic property coverage does not establish causal defense effectiveness.
- Performance results are limited to one in-process VM benchmark.

### 4.5. Risk Acceptance Boundary

The operational risk register remains authoritative
for threat descriptions and original risk priorities.

Component verification does not independently justify
reducing likelihood, impact or residual risk scores.

Formal residual risk acceptance is not established.

No risk owner approval is asserted.

Reference:

    documentation/OPERATIONAL_RISK_ASSESSMENT.md

### 4.6. Evaluation Acceptance Status

| Evaluation area | Status |
|---|---|
| Evidence integrity | Verified |
| Selected functional regression | Verified |
| Selected defensive component assertions | Verified |
| Synthetic model consistency | Verified |
| Descriptive performance measurement | Verified |
| Automated reporting | Verified within selected scope |
| Empirical attack effectiveness | Not established |
| Comprehensive experimental ablation | Not established |
| Formal residual risk acceptance | Pending |

The existing evaluation scope is closed with
documented limitations.

This closure does not signify full achievement
of every original experimental requirement.

### 4.7. Academic Submission Handover

Phase 08 will use the validated evidence to prepare
the written report, demonstration and reflection.

The academic submission must distinguish implemented
controls, verified properties, synthetic models and
empirical outcomes.

The generated figures require visual inspection
before inclusion in the final report.

Unfulfilled requirements must remain explicitly
identified rather than being represented as passed.

Application source and runtime containment remain
unchanged.

## 5. Phase 07 Closure

The following work packages are completed
within the documented evaluation scope:

- Task 69: Evaluation baseline and coverage audit.
- Task 70: Extended defensive verification.
- Task 70R: Control attribution correction.
- Task 71: Results analysis and visualization.
- Task 72: Residual risk and evaluation closure.

The project is ready to proceed to academic
submission preparation, subject to the final
repository checkpoint.

Outstanding empirical evaluation requirements
and formal risk acceptance remain unresolved.

## 6. Supplemental Quality Assurance

Checkpoint: CP-73E
Application reference revision: 36a3772

The following additional component observations
were collected during the final quality audit.

| Control | Observations | Verified scope |
|---|---:|---|
| SC-04 | 1 | Ordinary text encoding |
| SC-08 | 1 | Supported identifier acceptance |
| SC-10 | 1 | Legitimate token validation |
| SC-17 | 10 | Synthetic account policy |
| Total | 13 | Selected component assertions |

All thirteen selected assertions passed.

The original Phase 07 inventory of 350
observations remains unchanged.

The supplemental evidence is maintained separately
from the historical ADEF consolidated dataset.

Positive validation checks establish compatibility
within their declared component scope, not
comprehensive attack prevention effectiveness.

SC-07, SC-13 and SC-16 remain subject to
source-based assurance and documented limitations.

No empirical attack outcome or causal defense
effectiveness is claimed.

### 6.1. Evidence Artifacts

- evidence/quality/cp73e-component-assurance.xml: 8cda9ff134f6fc215c48612f156ebfd44f6c01a48c582c4bcb2bc798294e9f23
- evidence/quality/cp73e-primary-assurance.xml: 94977a85a679bb5818156ec8c5bbb9b88d6693a38cc55423984f68ce9aafe728
- evidence/quality/cp73e-supplemental-control.json: 85e245f7571c6422b1d0e9e2a67e54b69f3eae157a4874e5f4050b9326d1a1da

## 7. Supplemental Performance Distribution Analysis

Checkpoint: CP-73F
Analysis reference revision: 94c8d4f

The original CP-67 benchmark was independently
reconciled using all 180 retained latency measurements.

No additional performance measurements were collected.

The analysis reproduces the original descriptive
statistics and introduces quartile-based distribution
visualisation and tail-latency comparisons.

### 7.1. Analytical Methods

- Inclusive linear interpolation for quartiles.
- Interquartile range calculated as Q3 minus Q1.
- Box plot whiskers based on the 1.5-IQR rule.
- Outlying measurements retained and displayed.
- Nearest-rank P95.
- Relative and absolute tail-latency overhead.

### 7.2. Comparative Findings

| Workload | Median overhead | P95 overhead |
|---|---:|---:|
| Catalogue listing | 42.29 percent | 31.79 percent |
| Product search | 26.52 percent | 14.42 percent |
| Product detail | 16.06 percent | 42.18 percent |

Product detail exhibited the lowest relative median
overhead but the highest relative P95 overhead.

This illustrates the importance of reporting
typical latency, variability and tail latency.

### 7.3. Interpretation Boundaries

The dataset represents one sequential in-process
benchmark on a single virtual machine.

Measurement independence and generalisability
to production traffic have not been established.

No hypothesis test, causal attribution or
statistical significance is claimed.

The original evidence and Phase 07 consolidated
inventory remain unchanged.

### 7.4. Reproduction

Run the following module from the repository root
with the original evidence available and a new
output directory:

    python -m evaluation.adef.latency_distribution

### 7.5. Supplemental Artifacts

- evidence/quality/cp73f-performance/latency-comparison.csv: ab3a50a48dbd54f6a5399fab003b9acf237f21bd7afe903699e83a6853580ada
- evidence/quality/cp73f-performance/latency-distribution.csv: be69f68025016cdbfc8f4527b960fc72f92b84a023219cb34d0d33a37355bca4
- evidence/quality/cp73f-performance/latency-distribution.png: 54921fdb89e666c4feed028e6a37debd3f2a3ab8ca8c47853f08eecbe4910ab8
- evidence/quality/cp73f-performance/manifest.json: e2f1480326e69d8a1c1e7fa858328893877759b7525f55a02bf69f71e0147878
