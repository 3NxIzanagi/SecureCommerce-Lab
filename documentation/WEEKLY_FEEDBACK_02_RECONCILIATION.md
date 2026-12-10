# SecureCommerce Lab - Weekly Feedback 02 Reconciliation

Date: 2026-12-10
Reference revision: 73908c0
Feedback period: Week 7
Student: John Hoang
Student ID: S4113609
Lecturer: Joshua Dwight

## 1. Purpose

This document records the interpretation of
Weekly Feedback 02, the approved project
decisions and the associated change requests.

The feedback was requested on 2026-12-08
at 23:34 UTC+07:00.

The feedback was reviewed and the resulting
project decisions were approved by the owner
on 2026-12-10.

The purpose of reconciliation is to improve
business relevance, methodological clarity
and technical traceability without unnecessarily
expanding the project scope.

## 2. Lecturer Feedback

### FB-02-01 - Operational Threat Model Scope

Lecturer response:

> You do not need to include information about
> an ad-hoc system for test/experimental
> evidence that a security person would use.
> We want to treat this like a real-world
> system, we want to focus on the protection
> of the operational aspects of the company.

Interpretation:

The operational threat model should focus on
the assets, processes and information flows
that support the SME's business operations.

Experimental evidence collection and research
evaluation infrastructure should be described
separately in the experimental methodology.

### FB-02-02 - Risk Prioritisation

Lecturer response:

> You should just have a method for risk
> priority. Risk analysis and priority is
> typically subjective and criticality depends
> on the company.

Interpretation:

A transparent and consistently applied
risk-prioritisation method is appropriate.

Risk ratings should reflect the hypothetical
SME's business context and operational impact.

Ordinal risk scores must not be presented as
statistically measured probabilities.

### FB-02-03 - Command Injection Simulation

Lecturer response:

> It is ok to use a simulation, but it is
> typically better to show in a virtualized
> environment to illustrate the impact.

Interpretation:

Simulation is acceptable in principle.

A virtualized demonstration is preferred
for illustrating potential security impact.

The existing bounded simulation does not
establish an actual CWE-78 vulnerability
or actual operating system compromise.

Simulation acceptance does not constitute
certification of the complete implementation.

### FB-02-04 - Automated Evaluation

Lecturer response:

> Sounds appropriate for this assignment

Interpretation:

The proposed automated evaluation direction
is appropriate in principle.

The feedback does not independently approve
every metric threshold, experimental
configuration or implementation result.

## 3. Approved Decision Register

### D10 - Operational STRIDE Scope

Status: Approved by project owner.
Approval date: 2026-12-10.
Source: FB-02-01.

Decision:

Remove experimental-only components from
the operational STRIDE model.

Retain business processes, operational data,
customer-facing interactions and operational
security logging.

Preserve the original model as a historical
design baseline.

### D11 - Risk Prioritisation

Status: Approved by project owner.
Approval date: 2026-12-10.
Source: FB-02-02.

Decision:

Retain the existing ordinal likelihood-impact
risk prioritisation matrix.

Strengthen the justification of risk ratings
using business assets, operational exposure
and potential business consequences.

Distinguish business risk, laboratory risk
and residual risk.

### D12 - V03 Methodology

Status: Approved by project owner.
Approval date: 2026-12-10.
Source: FB-02-03.

Decision:

Retain the bounded command-interpretation
simulation within the isolated laboratory.

Do not classify simulated outcomes as actual
operating system command execution or
empirical CWE-78 prevention evidence.

Report simulation findings separately from
actual observed security outcomes.

### D13 - ADEF Scope

Status: Approved by project owner.
Approval date: 2026-12-10.
Source: FB-02-04.

Decision:

Retain the four proposed technical
contributions:

- Automated defensive security verification.
- Quantitative evaluation.
- Defense-layer contribution analysis.
- Automated security reporting.

Prioritise meaningful and reproducible
evaluation over unnecessary scope expansion.

All experimental containment controls
must remain active.

### D14 - Roadmap Revision

Status: Approved by project owner.
Approval date: 2026-12-10.
Source: FB-02-01 to FB-02-04.

Decision:

Complete Weekly Feedback 02 reconciliation
before starting Phase 05.

Preserve the existing implementation baseline
and avoid unnecessary application or
infrastructure changes.

Prioritise assignment deliverables and
evidence quality within the remaining time.

## 4. Change Request Register

| ID | Feedback | Decision | Priority | Status |
|---|---|---|---|---|
| CR-WF2-01 | FB-02-01 | D10 | High | Approved, pending implementation |
| CR-WF2-02 | FB-02-02 | D11 | Medium | Approved, pending implementation |
| CR-WF2-03 | FB-02-03 | D12 | High | Approved, pending reconciliation |
| CR-WF2-04 | FB-02-04 | D13 | High | Approved, pending reconciliation |

D14 governs the implementation sequence
for all four change requests.

## 5. Change Impact Assessment

| Component | Expected disposition |
|---|---|
| Flask application architecture | Retain |
| SQLite schema | Retain |
| Runtime infrastructure | Retain |
| Functional regression suite | Retain |
| Security control registry | Retain 18 controls |
| Initial STRIDE model | Preserve as historical baseline |
| Operational STRIDE model | Revise |
| Data Flow Diagram | Revise |
| Threat-control traceability | Reconcile |
| Risk prioritisation | Refine justification |
| V03 simulation | Retain with explicit limitations |
| ADEF methodology | Reconcile |
| Experimental evidence | Preserve |
| Final report | Strengthen business relevance |

The proposed revised operational threat
inventory contains 11 threats, subject
to model-level verification.

T11 is proposed for exclusion from the
operational threat inventory because it
concerns experimental evidence integrity.

Existing threat identifiers should be
preserved for historical traceability.

## 6. Change Request Acceptance Criteria

### CR-WF2-01

- Operational model scope is explicitly defined.
- Experimental-only components are excluded.
- Remaining data flows are internally consistent.
- Operational threats retain stable identifiers.
- Historical model remains recoverable.
- Revised model and report agree.

### CR-WF2-02

- Likelihood-impact method is retained.
- Rating definitions and assumptions are explicit.
- Business consequences justify prioritisation.
- Laboratory containment is not confused
  with production security assurance.
- Residual risks are not reduced without evidence.

### CR-WF2-03

- Simulation acceptance is recorded accurately.
- V03 remains identified as a bounded simulation.
- Actual CWE-78 execution is not claimed.
- Simulation outcomes are reported separately.
- Methodological limitations remain visible.

### CR-WF2-04

- ADEF objectives remain business-oriented.
- Metric definitions and exclusions are explicit.
- Results are derived from verified evidence.
- Simulation and observed outcomes are separated.
- Environmental containment remains mandatory.

## 7. Implementation Roadmap

| Task | Description |
|---|---|
| 48 | Formal decision register |
| 49 | Operational STRIDE scope revision |
| 50 | Risk and threat-control reconciliation |
| 51 | STRIDE v2.0 report and DFD export |
| 52 | Experimental methodology reconciliation |
| 53 | Feedback implementation verification |

The project will proceed to Phase 05
after reconciliation acceptance.

## 8. Academic Traceability

The lecturer's feedback and the owner's
resulting decisions demonstrate iterative
project refinement.

The final report should explain the actual
changes introduced following the feedback.

Approval of a decision is not evidence that
the associated change has been implemented.

Implementation completion and verification
must be recorded separately.

## 9. Current Status

Weekly Feedback 02 has been received,
reviewed and translated into approved
project decisions.

The associated implementation changes remain
pending at the start of Task 48.

No new experimental result or complete
security effectiveness claim is established
by this document.

## 10. Feedback Implementation Status

Date: 2026-12-10
Reference revision: 73908c0

### 10.1. Decision Reconciliation

| Decision | Status | Evidence |
|---|---|---|
| D10 | Technical implementation complete | Operational STRIDE v2.0 and revised architecture |
| D11 | Technical implementation complete; owner approval pending | OPERATIONAL_RISK_ASSESSMENT.md |
| D12 | Methodology reconciliation complete | Revised V03 documentation and ADEF specification |
| D13 | Design reconciliation complete | ADEF_EVALUATION_METHODOLOGY.md |
| D14 | Reconciliation checkpoint being finalised | Tasks 48-53 |

### 10.2. Change Request Dispositions

| Change request | Disposition |
|---|---|
| CR-WF2-01 | Implemented; direct artifact content review deferred |
| CR-WF2-02 | Implemented; formal owner approval pending |
| CR-WF2-03 | Methodology reconciliation complete |
| CR-WF2-04 | Design reconciliation complete; implementation pending |

### 10.3. Verification Summary

- Operational STRIDE components: 30.
- Operational data flows: 16.
- Formal trust boundaries: 2.
- Operational threat records: 11.
- Security control identifiers: 18.
- Risk distribution: 1 Critical, 6 High, 4 Medium.
- All operational threats remain Open.
- ADEF evidence classifications: 5.
- ADEF outcome classifications: 13.
- Model-based defense-layer studies: 3.
- Historical functional regression: 144/144 passed.

These figures describe verified design records
and historical functional evidence.

They do not establish empirical attack prevention
or complete implementation effectiveness.

### 10.4. Outstanding Items

| ID | Outstanding item | Resolution milestone |
|---|---|---|
| OI-01 | Direct PNG content review | Before final submission |
| OI-02 | Direct PDF content review | Before final submission |
| OI-03 | Formal owner approval of revised risk ratings | Owner review |
| OI-04 | Defense-in-Depth implementation | Phase 05 |
| OI-05 | ADEF implementation | Phase 06 |
| OI-06 | Quantitative evaluation | Phase 07 |
| OI-07 | Residual risk reassessment | After Phase 07 |
| OI-08 | Academic disclosure of methodological limitations | Phase 08 |

The project owner deferred direct artifact review
on 2026-12-10.

Deferred review does not establish artifact
content acceptance.

### 10.5. Subsequent Phase Readiness

The revised operational threat model and
evaluation methodology provide the design basis
for subsequent implementation work.

Application runtime protections and environmental
containment requirements remain mandatory.

The reconciliation checkpoint does not certify
production readiness, empirical security
effectiveness or complete academic compliance.
