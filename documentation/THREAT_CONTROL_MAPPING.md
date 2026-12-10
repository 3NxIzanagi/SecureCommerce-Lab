# SecureCommerce Lab - Threat-Control Traceability Matrix

Version: 2.0
Date: 2026-12-10
Status: Revised operational design baseline; pending final acceptance

## 1. Business Context

SecureCommerce Lab represents a hypothetical SME operating
an online computer accessories retail business with limited
security personnel and resources.

Security controls are selected to protect customer privacy,
transaction integrity, operational continuity and customer
trust while preserving legitimate business functionality.

## 2. Primary Threat-Control Mapping

| Threat | Vulnerability | Primary Control | Supporting Controls |
|---|---|---|---|
| T01 | V01 | SC-01 | SC-02, SC-03 |
| T02 | V02 | SC-04 | SC-05, SC-06 |
| T03 | V03 | SC-07 | SC-08, SC-09 |
| T04 | V04 | SC-10 | SC-11, SC-12 |
| T05 | V05 | SC-13 | SC-14, SC-15 |
| T06 | V06 | SC-16 | SC-17, SC-18 |

Control definitions are maintained in DEFENSE_IN_DEPTH.md.

## 3. Security Validation Matrix

| Threat | Security Outcome | Functional Regression |
|---|---|---|
| T01 | No unauthorised data disclosure | Legitimate product search succeeds |
| T02 | Untrusted content remains inert | Legitimate reviews render correctly |
| T03 | Assess defensive behaviour within the bounded simulation scope; actual CWE-78 effectiveness is not established | Shipment lookup succeeds |
| T04 | No unintended account modification | Legitimate email update succeeds |
| T05 | Cross-account access denied | Owned orders remain accessible |
| T06 | Repeated login attempts restricted | Legitimate authentication succeeds |

The validation matrix describes expected security
and functional outcomes, not completed experimental results.

HTTP status codes alone are insufficient to establish
security effectiveness.

## 4. Supplementary Threat Mapping

| Threat | Related Controls | Additional Measures |
|---|---|---|
| T07 | SC-15, SC-18 (related logging controls) | Structured transaction logging |
| T08 | SC-16, SC-17 | Bounded requests and resource protection |
| T09 | SC-06, SC-11 | Independent session keys and lifecycle management |
| T10 | SC-09, SC-15, SC-18 | Structured operational logs, restricted access and protected log storage considerations |
| T12 | Additional production requirement | HTTPS, appropriate TLS configuration and Secure session cookies |

T11 is excluded from the operational threat inventory
following decision D10. Its historical record remains
available in STRIDE v1.0. Experimental evidence integrity
is addressed separately in the ADEF methodology.

T12 represents a production transport security requirement.
Laboratory loopback isolation and synthetic data reduce
laboratory exposure but do not provide transport encryption.

Supplementary measures do not introduce additional SC IDs.
Their implementation and verification status must be
documented independently.

## 5. Business Justification and Trade-offs

- SC-01: Protects customer records without requiring
  expensive external security infrastructure.
- SC-04: Protects customer-facing review functionality
  while preserving legitimate review content.
- SC-07: Native Python shipping functionality avoids
  unnecessary operating system execution interfaces.
  The bounded simulation does not demonstrate empirical
  removal of an actual exploitable shell interface.
- SC-10: Protects customer account integrity but adds
  state-changing request validation requirements.
- SC-13: Protects transaction privacy but requires
  consistent resource ownership verification.
- SC-16: Reduces password guessing risk but may restrict
  legitimate customers if configured too aggressively.

## 6. Defense Layer Interpretation

Preventive controls address attack mechanisms.

Detective controls record security-relevant activities
but do not necessarily prevent attacks.

Impact-limiting controls restrict the consequences of
successful attacks without eliminating their root causes.

## 7. Risk Assessment Methodology

Risk Score = Likelihood x Impact.

Both dimensions use a five-point ordinal scale.

- Low: 1-4.
- Medium: 5-9.
- High: 10-16.
- Critical: 17-25.

Scores represent design-stage estimates, not measured
attack probabilities or CVSS scores.

Detailed likelihood and impact definitions, business asset
priorities and individual threat justifications are recorded
in OPERATIONAL_RISK_ASSESSMENT.md.

Operational STRIDE prioritisation uses business risk.
Laboratory containment and residual risk are assessed
separately.

T12 is reassessed from Low (4/25) to High (12/25)
under the hypothetical Internet-facing business scenario.
The revised rating remains a design judgement.

## 8. Residual Risks and Limitations

- SQLite filesystem permissions do not provide
  table-level privilege separation within one runtime.
- HttpOnly cookies do not prevent all XSS consequences.
- Least privilege does not eliminate command injection.
- Different ports establish different origins but do
  not necessarily establish different browser sites.
- SameSite policies alone may not prevent same-site CSRF.
- Origin verification requires a defined handling policy.
- Account throttling may restrict legitimate customers.
- Runtime logs may be modified by compromised processes.
- Experimental evidence integrity requires trusted reference
  checksums and is addressed separately in the ADEF methodology.
- Local HTTP traffic does not provide transport encryption.
- Production HTTPS and large-scale DDoS protection
  remain outside the laboratory implementation scope.

## 9. Acceptance Policy

All threats remain open at the design stage.

Security effectiveness must be supported by reproducible
implementation and experimental evidence.

Residual risks must be reassessed after testing.
