# SecureCommerce Lab - Defense-in-Depth Specification

Version: 1.0
Date: 2026-12-05
Status: Design baseline

## 1. Security Architecture

Seven architectural security layers:

- L01: Environment and network isolation.
- L02: Runtime and process security.
- L03: HTTP and browser security.
- L04: Identity and access control.
- L05: Input validation and business logic.
- L06: Data security.
- L07: Monitoring and evaluation.

Environment and runtime containment controls must remain
active during all security and ablation experiments.

## 2. Security Control Registry

| ID | Control | Vulnerability |
|---|---|---|
| SC-01 | Parameterised queries | V01 |
| SC-02 | Input validation | V01 |
| SC-03 | Restricted database access | V01 |
| SC-04 | Context-appropriate output encoding | V02 |
| SC-05 | Content Security Policy | V02 |
| SC-06 | HttpOnly session cookie | V02 |
| SC-07 | Shell elimination | V03 |
| SC-08 | Tracking identifier allowlisting | V03 |
| SC-09 | Runtime least privilege | V03 |
| SC-10 | CSRF token validation | V04 |
| SC-11 | SameSite cookie policy | V04 |
| SC-12 | Origin verification | V04 |
| SC-13 | Object-level authorisation | V05 |
| SC-14 | Centralised default-deny policy | V05 |
| SC-15 | Access violation logging | V05 |
| SC-16 | Login rate limiting | V06 |
| SC-17 | Account-based throttling | V06 |
| SC-18 | Authentication event logging | V06 |

Supporting controls are not necessarily independent
preventive mechanisms.

## 3. SQL Injection Defense

Primary: parameterised database queries.

Supporting controls:

- Search input limit of 120 characters.
- Literal substring search behaviour.
- Generic error responses.
- Restricted database access.

Input validation must not replace parameterisation.

## 4. Stored XSS Defense

Primary: context-appropriate output encoding.

Secondary: Content Security Policy.

Impact mitigation: HttpOnly session cookies.

Proposed CSP directives:

    default-src 'self';
    script-src 'self';
    style-src 'self';
    img-src 'self';
    object-src 'none';
    base-uri 'none';
    frame-ancestors 'none';
    form-action 'self';

Static assets are served locally.

Actual browser behaviour must be verified.

## 5. OS Command Injection Defense

Primary design principle: eliminate unnecessary shell
execution through Python-native shipping functionality.

V03 is represented by a bounded simulation.
Actual OS command execution is absent from both
laboratory implementations.

The simulation does not establish actual CWE-78
exploitability or empirical shell-elimination effectiveness.

Supporting controls:

- Tracking identifier allowlisting.
- Maximum tracking identifier length of 32.
- Mandatory shipment ownership verification.
- Dedicated unprivileged runtime.
- Restricted filesystem access.
- No external network access.

Only harmless local indicators are permitted during
authorised experiments.

## 6. CSRF Defense

Primary: CSRF token validation using Flask-WTF.

Proposed configuration:

- Token lifetime: 3600 seconds.
- SameSite: Lax.
- HttpOnly: True.
- Cookie Domain: unset.
- Origin verification: exact trusted origin.
- Invalid token response: HTTP 400.

Cross-origin and cross-site behaviour must be
distinguished during browser experiments.

HTTP loopback is a laboratory limitation.
Production deployment requires HTTPS and Secure cookies.

Protection for unrelated state-changing endpoints
must remain consistent across comparative conditions.

## 7. IDOR Defense

- Derive identity from the authenticated session.
- Verify ownership for each protected resource.
- Enforce server-side authorisation.
- Apply a centralised default-deny policy.
- Return HTTP 404 for missing or unauthorised resources.
- Record access violations.

Authentication does not replace authorisation.

## 8. Brute-force Defense

Proposed experimental configuration:

- Login POST rate limit: 10 requests per minute per IP.
- Account failure threshold: 5 consecutive failures.
- Initial temporary cooldown: 30 seconds.
- Maximum cooldown: 120 seconds.
- Permanent lockout: disabled.
- Limited request response: HTTP 429.
- Limiter storage: local memory.
- Password hashing: existing scrypt configuration.

The thresholds are laboratory design choices, not
mandatory OWASP values.

Evaluate bounded synthetic authentication scenarios,
legitimate access and throttling behaviour.

In-memory state must be reset between independent trials.

## 9. Common Baseline Controls

Both application versions retain:

- Consistent password hashing.
- Independent session signing keys.
- Independent database instances.
- Equivalent initial logical records.
- Shared database integrity constraints.
- Server-side business calculations.
- Environment and runtime containment.
- Basic experimental event collection.

Unrelated security controls should remain consistent.

## 10. Defense Layer Ablation

Selected studies:

- ABL-01: Stored XSS defense layers.
- ABL-02: CSRF defense layers.
- ABL-03: Authentication limiting policies.

Conceptual synthetic comparison conditions:

- Individual primary-control properties.
- Individual supporting-control properties.
- Combined defensive properties.

Each independent model must identify the controls
and assumptions represented.

These comparisons do not establish empirical
application-level attack prevention.

Application runtime protections remain enabled.
Ordinary HTTP endpoints must never expose
experimental security-control switches.

Containment controls must never be ablated.

## 11. Quantitative Evaluation

Measures include:

- Attack Success Rate.
- Attack Prevention Rate.
- Functional Test Pass Rate.
- False Positive Rate.
- Response Latency.
- Security Overhead.
- Marginal Defense Layer Contribution.

Report inconclusive outcomes and infrastructure errors
separately.

Security logging alone does not constitute prevention.

Control contributions may interact and are not
necessarily additive.

Metric definitions, evidence eligibility and
model-based contribution rules are maintained in
ADEF_EVALUATION_METHODOLOGY.md.

## 12. Security Event Logging

Structured events should contain:

- UTC timestamp.
- Event identifier.
- Request identifier.
- Application version.
- Event type.
- Associated control identifier.
- Synthetic user identifier, when available.
- Endpoint.
- Outcome.
- HTTP status.

Never log passwords, password hashes, session cookies,
CSRF tokens or signing keys.

Application-generated logs must be corroborated with
independent observations where appropriate.

## 13. Limitations

The system is an academic security research testbed.

Local runtime isolation is not equivalent to complete
sandboxing.

In-memory rate limiting is unsuitable for distributed
production deployments without additional coordination.

Local HTTP testing does not evaluate production TLS.

The selected controls do not establish comprehensive
web application security.

Security effectiveness remains unverified until
implementation and controlled experiments are complete.
