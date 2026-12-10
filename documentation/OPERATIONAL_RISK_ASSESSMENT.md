# SecureCommerce Lab - Operational Risk Assessment

Version: 2.0
Date: 2026-12-10
Reference revision: 73908c0
Decision: D11
Change request: CR-WF2-02

## 1. Business Context

SecureCommerce Lab represents a hypothetical SME
operating an online computer accessories retail
business with limited security personnel,
financial resources and incident response capacity.

Risk prioritisation focuses on customer privacy,
transaction integrity, operational continuity,
accountability and customer confidence.

No actual customer volumes, revenue figures or
incident loss estimates are assumed.

## 2. Protected Business Assets

| Asset | Primary security objectives |
|---|---|
| Customer identities | Confidentiality |
| Customer accounts | Integrity and authenticity |
| Order records | Confidentiality and integrity |
| Product catalogue | Integrity and availability |
| Customer reviews | Integrity |
| Shipment information | Confidentiality and integrity |
| Application services | Availability |
| Operational logs | Integrity and accountability |

## 3. Risk Assessment Method

Risk Score = Likelihood x Impact.

Both dimensions use five-point ordinal scales.
Scores represent context-dependent design
judgements rather than measured probabilities
or CVSS scores.

### 3.1. Likelihood Scale

| Score | Rating | Definition |
|---|---|---|
| 1 | Rare | Exceptional conditions and very limited exposure |
| 2 | Unlikely | Several restrictive prerequisites |
| 3 | Possible | Credible under realistic operating conditions |
| 4 | Likely | Common threat with regularly exposed functionality |
| 5 | Almost Certain | Persistent exposure and minimal prerequisites |

### 3.2. Impact Scale

| Score | Rating | Definition |
|---|---|---|
| 1 | Negligible | No material business consequence |
| 2 | Minor | Localised impact and limited recovery effort |
| 3 | Moderate | Meaningful customer or operational disruption |
| 4 | Major | Significant privacy, service, financial or reputational consequences |
| 5 | Severe | Extensive compromise or prolonged disruption threatening business continuity |

### 3.3. Risk Classification

| Score | Severity |
|---|---|
| 1-4 | Low |
| 5-9 | Medium |
| 10-16 | High |
| 17-25 | Critical |

The original risk classification thresholds
are retained.

## 4. Assessment Perspectives

### 4.1. Business Risk

Business risk represents the hypothetical SME's
operational exposure under the assessed design
weaknesses, before effective mitigation is
established.

This is the basis for operational STRIDE
prioritisation.

### 4.2. Laboratory Risk

Laboratory risk concerns the isolated research
environment, synthetic data, loopback traffic
and runtime containment.

Laboratory safeguards do not establish
production security assurance.

### 4.3. Residual Risk

Residual risk represents the remaining exposure
after controls are implemented and evaluated.

No numerical residual risk reduction is claimed
without sufficient supporting evidence.

## 5. Operational Risk Register

| Threat | L | I | Score | Severity | Business justification |
|---|---:|---:|---:|---|---|
| T01 | 4 | 5 | 20 | Critical | Public catalogue search and shared application data create significant customer privacy exposure. |
| T02 | 4 | 4 | 16 | High | Customer-generated reviews are repeatedly displayed and may undermine customer trust and interface integrity. |
| T03 | 3 | 5 | 15 | High | A hypothetical unsafe OS execution interface could compromise runtime resources and disrupt fulfilment. |
| T04 | 3 | 3 | 9 | Medium | Unintended account changes may disrupt customer communications and increase support workload. |
| T05 | 4 | 4 | 16 | High | Frequently accessed order records require consistent ownership enforcement to protect customer privacy. |
| T06 | 4 | 4 | 16 | High | Public authentication functionality creates credible account impersonation exposure and recovery costs. |
| T07 | 3 | 3 | 9 | Medium | Insufficient transaction records may hinder dispute investigation and accountability. |
| T08 | 3 | 4 | 12 | High | Authentication resource exhaustion may prevent legitimate purchases in a resource-constrained SME. |
| T09 | 2 | 4 | 8 | Medium | Session impersonation requires relevant compromise conditions but may expose customer accounts and records. |
| T10 | 3 | 3 | 9 | Medium | Unreliable operational logs may delay detection and incident recovery. |
| T12 | 3 | 4 | 12 | High | Unencrypted customer traffic creates credible confidentiality exposure where network observation is possible. |

## 6. Risk Reassessment Rationale

Ten historical numerical ratings are retained.

T12 is revised from 4/25 (Low) to
12/25 (High).

The previous likelihood reflected restricted
laboratory exposure. The revised likelihood
represents a hypothetical business deployment
without effective transport encryption.

Likelihood remains conditional on realistic
traffic observation opportunities.

The impact rating remains unchanged.

All revised ratings are design judgements
pending project owner review. They do not
constitute measured attack probabilities.

## 7. Methodological Qualifications

T03 represents a hypothetical OS command
injection threat.

The laboratory uses a bounded simulation.
Simulation outcomes do not demonstrate actual
CWE-78 exploitability or operating system
command execution.

T10 concerns operational security logging.
Independent experimental evidence management
is addressed separately in the ADEF methodology.

T12 requires production HTTPS and appropriate
TLS configuration. Loopback binding and offline
containment apply to laboratory operation only.

Production TLS implementation remains outside
the current laboratory scope.

## 8. Scope and Traceability

T11 is excluded from the operational risk
register following decision D10.

The original T11 record remains recoverable
from STRIDE v1.0.

All 11 operational threat identifiers and
18 security control identifiers are retained.

## 9. Acceptance and Residual Risk Policy

All operational threats remain Open.

Security control implementation, component
verification and demonstrated security
effectiveness must be distinguished.

Residual risk must be reassessed using relevant
evaluation evidence.

Functional regression results alone do not
establish complete security effectiveness.
