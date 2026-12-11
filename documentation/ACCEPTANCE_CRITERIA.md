# SecureCommerce Lab - Implementation Acceptance Criteria

Version: 1.0
Date: 2026-12-05
Status: Design baseline

## 1. Functional Completeness

- Implement FR-01 through FR-07 in both applications.
- Preserve equivalent legitimate workflows.
- Use independent application and database state.
- Maintain consistent route contracts.

## 2. Security Implementation

- Evaluate all six selected vulnerability categories.
- Implement the specified primary security controls.
- Evaluate relevant supporting defense layers.
- Distinguish prevention, detection and impact mitigation.
- Maintain baseline protections outside the experiment scope.

## 3. Automated Evaluation

Implement all five ADEF modules:

- Automated security verification.
- Functional regression testing.
- Performance benchmarking.
- Model-based defense-layer contribution analysis.
- Automated report generation.

Security outcomes must be supported by appropriate
test oracles and independent observations.

## 4. Experimental Reproducibility

- Version-controlled source code.
- Canonical schema and synthetic dataset.
- Independent database instances.
- Controlled database and runtime-state resets.
- Explicit experimental configurations.
- Structured raw results and reproducible analysis.

## 5. Quantitative Targets

Targets are not observed experimental results.

- Functional regression pass rate: 100%.
- Validated vulnerable positive-control scenarios: 100% ASR.
- Secured application ASR target: 0%.
- Attack prevention rate target: 100%.
- Legitimate false positive rate target: 0%.
- Unresolved experimental errors: 0.
- Three selected model-based defense-layer studies.

ASR and APR targets are historical design objectives.
They are applicable only where qualifying security
outcome evidence exists.

Unavailable or undefined measurements must be reported
as N/A rather than achieved or failed targets.

V03 simulation outcomes and control verification rates
must not be substituted for empirical ASR or APR.

Model-based layer studies must not be represented as
empirical application-level ablation.

All errors, inconclusive trials and unexpected outcomes
must be reported transparently.

Detailed evaluation requirements are maintained in
ADEF_EVALUATION_METHODOLOGY.md.

Failed targets require investigation and discussion.

## 6. Threat Modelling

- Produce a STRIDE-based threat model.
- Include relevant assets and data flows.
- Identify trust boundaries.
- Map threats to implemented security controls.
- Discuss residual risks and architectural limitations.

## 7. Runtime Security

- Dedicated unprivileged runtime accounts.
- Restricted deployed source and runtime permissions.
- Independent runtime data and logs.
- Verified process execution identity.
- Loopback-only application servers.
- Mandatory Mode 03 for security experiments.
- No real customer data or external targets.
- No ablation of environmental containment controls.

## 8. Code Quality

- Ruff linting and formatting checks.
- Automated regression testing.
- Reproducible dependency configuration.
- Meaningful source code documentation.
- Version-controlled implementation checkpoints.

## 9. Academic Deliverables

The latest assessment requirements supplied on
2026-12-11 supersede the earlier academic baseline.

Mandatory requirements:

- Python industry project addressing at least
  four specific security attacks.
- Industry and attack background.
- STRIDE-based attack analysis.
- Defense-in-Depth design with Python code.
- Critical discussion of design advantages
  and disadvantages.
- Written report of 8-10 pages.
- At least 13 references, with an academic majority.
- One-page guest speaker reflection based on
  actual attendance and participation.
- Source code link in the appendix.
- Presentation link in the appendix.
- Required AI and authorship declarations.

Internal quality targets:

- Nine pages of main report content, subject
  to confirmation of the page-count convention.
- 15-18 credible references with an academic majority.
- Evidence-driven quantitative discussion.
- Explicit residual risks and methodological limitations.

## 10. Presentation and Feedback

- Presentation duration: six to seven minutes.
- Presentation covers the Python project only.
- Guest speaker reflection is excluded from the video.
- Demonstrate actual Python code execution.
- Justify appropriate security services.
- Present supported findings and limitations.
- Use professional language and presentation.
- Submit weekly drafts and retain genuine feedback.
- Ask specific and critical feedback questions.
- Verify submission links and required declarations.

### 10.1. Current Assessment Rubric

| Criterion | Maximum marks | HD threshold |
|---|---:|---:|
| Python Project Design and Implementation | 40 | Above 32 |
| Virtual Demonstration and Presentation | 30 | Above 24 |
| Reflection | 20 | Above 16 |
| Iterative Feedback and Submission | 10 | Above 8 |
| Total | 100 | Overall HD: 80-100 |

The project owner targets at least 90 marks.
This is an academic objective, not a predicted grade.

Reflection credit depends on actual attendance
and participation.

The owner has confirmed attendance and participation.
Reflection materials are not yet available for review.

### 10.2. Academic Evidence Boundaries

Implementation and defensive verification must
not be represented as comprehensive empirical
attack effectiveness.

Synthetic model consistency must not be
represented as empirical ablation.

The original assignment requirements and additional
project research objectives remain distinct.

## 11. Acceptance Policy

Completion requires evidence appropriate to each
criterion.

Design completion does not establish implementation
completion or security effectiveness.

No fabricated results, references, feedback records
or experimental evidence are permitted.
