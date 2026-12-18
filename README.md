# SecureCommerce Lab (SCL)

## Academic Information

- Institution: RMIT University
- Course: Security in Computing and IT
- Course Code: COSC2539 | COSC2716
- Assessment: Assignment 2 - Programming-based Security Project
- Assessment Type: Individual

## Project Overview

SecureCommerce Lab is a Python-based e-commerce security
laboratory representing a resource-constrained SME.

The project compares reference and secured Flask application
variants within an isolated educational environment. It
integrates operational STRIDE threat modelling, defense-in-depth
implementation and evidence-based evaluation.

The technical implementation is frozen at:

`61d974ffecc0d54d2b360ffe26fa30de65dcb28e`

Subsequent submission preparation preserves this implementation
while organising documentation and supplementary evidence.

## Security Scope

The project addresses six selected vulnerability categories:

1. SQL Injection (SQLi)
2. Cross-Site Scripting (XSS)
3. OS Command Injection
4. Cross-Site Request Forgery (CSRF)
5. Insecure Direct Object Reference (IDOR)
6. Brute-force Authentication Abuse

The final operational threat model contains 11 threats
and 18 mapped security controls across the defense-in-depth
architecture.

The OS command injection study uses a bounded simulation
and native Python processing. It does not constitute an
empirical demonstration of an exploitable shell vulnerability.

## Novel Contribution

The Automated Defense-in-Depth Evaluation Framework (ADEF)
integrates:

- Structured evidence ingestion and validation.
- Functional and defensive outcome classification.
- Quantitative descriptive analysis.
- Synthetic defense-layer contribution studies.
- Catalogue performance and latency distribution analysis.
- Automated generation of evaluation reports and figures.
- Evidence provenance and limitation tracking.

ADEF provides a reproducible evaluation workflow within
its declared scope. Synthetic model consistency is not
equivalent to empirical attack prevention or causal
experimental ablation.

## Academic Review and Supplementary Materials

The following materials provide the primary entry points
for assessment and technical inspection.

| Material | Description |
|---|---|
| [Evidence Index](submission_evidence/EVIDENCE_INDEX.md) | Navigation, evaluation scope and artifact traceability |
| [Final STRIDE Report](threat_model/SCL_STRIDE_Report_v2.0.pdf) | Authoritative operational threat assessment |
| [Final Threat Dragon Model](threat_model/SCL_STRIDE_Threat_Model_v2.0.json) | Editable threat modelling artifact |
| [Final Data Flow Diagram](threat_model/SCL_DFD_v2.0.png) | System processes, data flows and trust boundaries |
| [Final Quality Review](documentation/FINAL_QUALITY_REVIEW.md) | Consolidated technical assurance and residual limitations |
| [Defense-in-Depth Design](documentation/DEFENSE_IN_DEPTH.md) | Security architecture and control rationale |
| [Threat-Control Mapping](documentation/THREAT_CONTROL_MAPPING.md) | Traceability between threats and controls |
| [Operational Risk Assessment](documentation/OPERATIONAL_RISK_ASSESSMENT.md) | Design-stage likelihood-impact assessment |
| [Evaluation Methodology](documentation/ADEF_EVALUATION_METHODOLOGY.md) | Evidence classification and evaluation boundaries |
| [Phase 07 Evaluation](documentation/PHASE_07_EVALUATION.md) | Historical evaluation and supplemental analysis |
| [Runtime Security](documentation/RUNTIME_SECURITY.md) | Laboratory containment and runtime hardening |

Threat model version 1.0 remains preserved for historical
traceability. Version 2.0 is the authoritative model
for the final academic report.

## Evaluation Summary

| Evidence category | Result |
|---|---:|
| Historical functional regression | 126/126 passed |
| Historical defensive component assertions | 34/34 passed |
| Synthetic model observations | 10/10 matched |
| Historical performance measurements | 180 |
| Historical consolidated observations | 350 |
| Supplemental component assertions | 13/13 passed |
| Control identifiers represented across collections | 13/18 |

The 13 supplemental assertions remain separate from
the historical consolidated inventory. Ten supplement
existing account policy tests through repeated verification,
while three represent additional component assertions.

Evidence representation does not establish comprehensive
control effectiveness or numerical risk reduction.

Empirical attack success, prevention and false positive rates
are not available. No causal ablation result is claimed.

The secured runtime was historically verified within
the documented source-integrity, hardening and legitimate
smoke-test scope.

## Repository Structure

| Directory | Purpose |
|---|---|
| [apps/](apps/) | Reference, secured and shared Flask implementation |
| [data/](data/) | Database schema and laboratory data resources |
| [deployment/](deployment/) | Laboratory deployment configuration |
| [documentation/](documentation/) | Design, methodology and assurance documentation |
| [evaluation/](evaluation/) | Automated tests, ADEF and analytical modules |
| [scripts/](scripts/) | Laboratory support utilities |
| [threat_model/](threat_model/) | Historical and final Threat Dragon artifacts |
| [submission_evidence/](submission_evidence/) | Selected, verified academic evidence |

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12.3 |
| Web Framework | Flask 3.1.3 |
| Database | SQLite 3.45.1 |
| Operating System | Ubuntu Desktop 24.04.5 LTS |
| Automated Testing | pytest 9.2.0 |
| Browser Testing | Playwright 1.65.3 |
| Data Analysis | pandas, NumPy, SciPy |
| Visualisation | Matplotlib |
| Threat Modelling | OWASP Threat Dragon |

The versions above describe the recorded development
environment, not minimum supported versions.

## Evidence Integrity Verification

The original fingerprints of 25 selected evidence artifacts
are recorded in the [SHA-256 manifest](submission_evidence/SHA256SUMS.txt).

From the repository root:

    cd submission_evidence
    sha256sum -c SHA256SUMS.txt

All 25 entries should pass.

Checksum agreement establishes content consistency with
recorded reference fingerprints, not independent evidence
authenticity or comprehensive experimental validity.

## Environment Setup

Review the runtime security documentation before attempting
execution. The source code and historical evidence can be
inspected without starting either application.

For development setup in an authorised environment:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements-dev.txt
    python -m pip check

Chromium installation for browser-based verification,
if required in the authorised setup environment:

    python -m playwright install chromium

The documented laboratory containment requirements must be
established before executing security experiments.

Dependency installation may require approved network access.
Do not enable networking on an active vulnerable laboratory
to install dependencies.

Use the recorded dependency manifests and runtime security
documentation for the appropriate development and deployment
procedures.

## Security and Ethical Notice

SecureCommerce Lab is intended exclusively for authorised
educational security experiments with synthetic data.

The reference application must not be exposed to external
networks or production environments.

Before runtime execution, verify the required containment
controls, restricted runtime identities and service
configuration. Stop if the containment conditions cannot
be established.

This project is not a production security certification.
Production TLS, distributed authentication abuse protection,
comprehensive empirical assurance and formal residual risk
acceptance remain subject to further work.
