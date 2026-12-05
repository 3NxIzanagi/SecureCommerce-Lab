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

- Automated security testing.
- Functional regression testing.
- Performance benchmarking.
- Defense layer ablation.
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
- Three selected defense ablation studies.

All errors, inconclusive trials and unexpected outcomes
must be reported transparently.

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

- Industry and vulnerability background.
- STRIDE threat analysis and diagram.
- Defense-in-Depth design and Python implementation.
- Quantitative evaluation and critical discussion.
- Security trade-offs and limitations.
- Main report target: nine pages.
- Reference target: 15-18, majority academic.
- One-page authentic reflection.
- Required AI usage and authorship declarations.

## 10. Presentation and Feedback

- Presentation duration: six to seven minutes.
- Demonstrate actual Python application execution.
- Present comparative security outcomes.
- Explain the novelty and limitations of ADEF.
- Record weekly drafts, feedback and resulting changes.
- Complete final submission verification.

## 11. Acceptance Policy

Completion requires evidence appropriate to each
criterion.

Design completion does not establish implementation
completion or security effectiveness.

No fabricated results, references, feedback records
or experimental evidence are permitted.
