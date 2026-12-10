# SecureCommerce Lab - ADEF Evaluation Methodology

Version: 2.0
Date: 2026-12-10
Reference revision: 73908c0
Decisions: D12, D13
Change requests: CR-WF2-03, CR-WF2-04
Status: Design specification; implementation pending

## 1. Purpose

The Automated Defense-in-Depth Evaluation Framework
(ADEF) evaluates defensive behaviour, legitimate
business functionality, performance overhead and
security control traceability.

Operational threat modelling and experimental
evaluation are maintained as separate concerns.

## 2. Technical Contributions

- Automated security verification.
- Quantitative evaluation.
- Defense-layer contribution analysis.
- Automated security reporting.

The project retains its six primary threat categories
and eighteen security control identifiers.

## 3. Evidence Classification

| Type | Meaning |
|---|---|
| FUNCTIONAL | Legitimate application functionality |
| CONTROL | Specific defensive control behaviour |
| SIMULATION | Behaviour within a bounded synthetic model |
| SECURITY | Independently supported security outcomes |
| PERFORMANCE | Measured legitimate-workload performance |

Evidence categories must not be treated as
interchangeable.

Functional regression success does not independently
establish attack prevention or production security.

## 4. V03 Methodological Scope

V03 represents the hypothetical business risk
associated with OS command injection (CWE-78).

The laboratory implementation uses bounded command
interpretation simulation and native Python behaviour.

Actual OS command execution and CWE-78 exploitability
have not been demonstrated.

Shell elimination remains the primary design principle.

Simulation findings must be reported separately from
observed security outcomes.

Lecturer feedback accepted simulation in principle,
while expressing a preference for virtualised impact
demonstration. This does not establish actual
CWE-78 validation or complete assignment compliance.

## 5. Outcome Classification

| Outcome | Definition |
|---|---|
| ATTACK_SUCCEEDED | Qualifying security evidence establishes the defined adverse outcome |
| ATTACK_PREVENTED | Qualifying security evidence establishes prevention of the defined adverse outcome |
| LEGITIMATE_ALLOWED | Expected legitimate operation completes correctly |
| LEGITIMATE_BLOCKED | A valid legitimate operation is incorrectly restricted by a security control |
| FUNCTIONAL_PASS | A functional test meets its expected result |
| FUNCTIONAL_FAIL | A functional test fails its expected result |
| PERFORMANCE_RECORDED | A valid performance measurement is recorded |
| CONTROL_PASS | A specified defensive property satisfies its verification requirements |
| CONTROL_FAIL | A specified defensive property fails its verification requirements |
| SIMULATION_MATCH | A bounded simulation satisfies its expected outcome |
| SIMULATION_MISMATCH | A bounded simulation differs from its expected outcome |
| INCONCLUSIVE | Available evidence cannot establish the outcome |
| ERROR | Infrastructure or evaluation failure invalidates the observation |

Outcome classifications require appropriate evidence.

HTTP status codes and application logs alone
may be insufficient to establish security outcomes.

Infrastructure failures must not be classified as
successful prevention or legitimate blocking.

## 6. Quantitative Metrics

### 6.1. Security Outcome Metrics

ASR = succeeded / (succeeded + prevented) x 100.

APR = prevented / (succeeded + prevented) x 100.

Only qualifying conclusive SECURITY observations
are eligible for these calculations.

Simulation, functional regression and control checks
must not enter ASR or APR denominators.

### 6.2. Functional Compatibility

FTPR = functional_pass /
       (functional_pass + functional_fail) x 100.

Functional test results and dedicated legitimate-request
observations must be distinguished.

FPR uses eligible legitimate-request observations,
not the entire functional regression suite.

FPR = legitimate_blocked /
      (legitimate_allowed + legitimate_blocked) x 100.

False positives must be attributable to security
control decisions rather than unrelated errors.

### 6.3. Control Verification

CVPR = control_pass /
       (control_pass + control_fail) x 100.

CVPR measures specified defensive properties.
It does not represent empirical attack prevention.

### 6.4. Simulation Metrics

SOR = simulation_match /
      (simulation_match + simulation_mismatch) x 100.

Simulation metrics must remain separately labelled.

### 6.5. Result Completeness

CRR = conclusive_observations /
      total_attempted_observations x 100.

Report conclusive counts, inconclusive counts and
errors alongside calculated outcome rates.

Undefined denominators must produce N/A.

Report completeness separately for each evidence
category and evaluation condition.

Not-executed observations are not counted as
attempted observations.

Record excluded observations and their reasons.

### 6.6. Performance Metrics

Use legitimate business workloads under comparable
application and environment conditions.

Record durations using a monotonic clock.

Report sample size, median, mean, standard deviation
and P95 latency where sufficient observations exist.

Security Overhead =
(secured_median - baseline_median) /
baseline_median x 100.

Report overhead only for comparable observations
with a positive baseline duration.

Statistical procedures must reflect the experimental
design and relevant assumptions.

## 7. Experimental Scale

The historical planning estimate was:

- Security evaluation: 216 observations.
- Functional evaluation: 72 observations.
- Performance evaluation: 360 observations.

Total provisional observations: 648.

These quantities remain historical planning estimates,
not mandatory sample sizes or collected results.

Final observation budgets must be justified during
evaluation design.

Repeated observations are not automatically independent.

## 8. Defense-Layer Contribution

Retained studies:

| ID | Study | Primary control | Supporting controls |
|---|---|---|---|
| ABL-01 | XSS defense layers | SC-04 | SC-05 |
| ABL-02 | CSRF defense layers | SC-10 | SC-11, SC-12 |
| ABL-03 | Authentication limiting policies | SC-16 | SC-17 |

Use independent synthetic models and component-level
verification to assess individual and combined
defensive properties.

Application runtime protections and environmental
containment controls must remain enabled.

Model-based comparison must not be represented as
empirical application-level attack prevention.

Marginal contribution may be reported as the
percentage-point difference between comparable
synthetic evaluation conditions.

Control contributions are not necessarily additive.

## 9. Evidence Record Requirements

Each observation should record:

- Run and test identifiers.
- Evidence type.
- Application revision or model revision.
- Threat and control identifiers.
- Evaluation condition.
- Repetition number.
- Expected outcome.
- Observed outcome.
- Outcome classification.
- Duration and measurement unit, when applicable.
- Seed or fixture version.
- Git commit.
- Evidence reference.
- Limitation or error reason, when applicable.

Records must not contain real customer data,
passwords, session secrets or signing keys.

## 10. Containment and Integrity

Maintain authorised scope and existing environmental
containment throughout evaluation.

Do not expose evaluation configuration switches
through ordinary application endpoints.

Do not disable network containment, runtime least
privilege or other environmental safeguards.

Preserve raw observations and maintain separate
processed results, figures and generated reports.

Checksums support integrity comparison against
trusted reference values but do not independently
establish evidence authenticity.

## 11. Reporting Requirements

Reports must distinguish:

- Planned evaluation targets.
- Executed observations.
- Verified defensive properties.
- Simulation outcomes.
- Functional compatibility results.
- Performance measurements.
- Inconclusive observations and errors.
- Outstanding implementation limitations.

No unsupported empirical security claims are permitted.

Business risk and residual risk must remain distinct.

## 12. Current Evidence Baseline

Historical functional regression: 144/144 passed.

Comprehensive empirical security outcome measurements
have not yet been established.

Production TLS remains outside the current
laboratory implementation scope.

The methodology defines future evaluation requirements,
not completed experimental results.
