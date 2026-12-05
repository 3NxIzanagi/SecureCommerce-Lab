# SecureCommerce Lab — Architecture Specification

Version: 1.0
Date: 2026-12-05
Status: Design baseline

## 1. Project Overview

SecureCommerce Lab (SCL) is a controlled e-commerce
security research testbed developed using Python, Flask,
SQLite, HTML, CSS and JavaScript.

The project compares functionally equivalent vulnerable
and secured applications through reproducible security
experiments and quantitative evaluation.

## 2. Functional Requirements

| ID | Requirement | Security Focus |
|---|---|---|
| FR-01 | User Authentication | Brute-force |
| FR-02 | Product Catalogue and Search | SQL Injection |
| FR-03 | Product Review System | Stored XSS |
| FR-04 | Order Placement | Business Workflow |
| FR-05 | Order History and Details | IDOR |
| FR-06 | Account Settings | CSRF |
| FR-07 | Shipping Status Lookup | OS Command Injection |

The system supports two actor types:

- Guest
- Authenticated Customer

Synthetic accounts:

- alice
- bob
- charlie
- testuser

## 3. Scope Exclusions

- Real payment processing
- Full shopping cart
- User registration
- Email verification and password recovery
- Administrative dashboard
- Inventory management
- External shipping APIs
- Public deployment

## 4. Architectural Style

The application follows a layered monolithic architecture.

Layers:

1. Presentation layer
2. Application and security layer
3. Data access layer
4. Data storage layer

An independent evaluation framework performs controlled
experiments against both application versions.

## 5. Application Architecture

Two independent Flask application factories are used:

- apps.vulnerable.create_app
- apps.secured.create_app

Shared components include:

- Common HTML layouts and static assets
- Non-security-sensitive business logic
- Database schema
- Canonical synthetic dataset
- Common functional requirements

Independent components include:

- Security-sensitive route handlers
- Application security configurations
- Review rendering policies
- Database instances
- Session signing keys and cookie names
- Runtime state and application logs

Security-sensitive shared components must be reviewed
to prevent unintended vulnerability propagation.

## 6. Data Architecture

Both applications use the same SQLite database schema
and equivalent initial logical records.

Separate database files:

- vulnerable.db
- secured.db

Database files must not be shared between applications.

A trusted reset mechanism restores deterministic initial
data before state-changing experiments.

Database reset operations must occur while the target
application is stopped.

Runtime filesystem permissions will be designed separately
to restrict cross-application data access.

## 7. Runtime Architecture

Application endpoint:

    http://127.0.0.1:5000

The vulnerable and secured applications run sequentially
during comparative experiments.

A local auxiliary origin may be used for CSRF evaluation.

Cross-origin and cross-site behaviour must be distinguished
when evaluating browser security controls.

All application servers bind exclusively to loopback.

Flask debugging and automatic reloading are disabled
during experiments.

Dedicated unprivileged runtime accounts are required
before vulnerable application experiments.

Runtime processes must not access development credentials
or modify trusted source code and evaluation evidence.

## 8. Security Requirements

| ID | Threat | Primary Defense |
|---|---|---|
| V01 | SQL Injection | Parameterised Queries |
| V02 | Stored XSS | Context-appropriate Output Encoding |
| V03 | OS Command Injection | Shell Elimination |
| V04 | CSRF | CSRF Token Validation |
| V05 | IDOR | Object-level Authorisation |
| V06 | Brute-force | Rate Limiting |

Secondary defenses will be defined in the Defense-in-Depth
design.

Basic security controls outside the experimental variables
should remain consistent across both application versions.

## 9. Trust Boundaries

- TB-01: Host and Guest boundary
- TB-02: Client and Application boundary
- TB-03: Authentication and Authorisation boundary
- TB-04: Application and Database boundary
- TB-05: Application and Operating System boundary
- TB-06: Evaluation and Evidence boundary

These conceptual boundaries will be refined in the
STRIDE threat model.

## 10. Automated Evaluation Framework

The Automated Defense-in-Depth Evaluation Framework
(ADEF) consists of five modules:

1. Automated Security Testing
2. Functional Regression Testing
3. Performance Benchmarking
4. Defense Layer Ablation
5. Automated Report Generation

The evaluation workflow:

1. Prepare controlled initial state.
2. Start the selected application.
3. Execute the selected experimental scenario.
4. Record outcomes and measurements.
5. Stop the application.
6. Repeat under equivalent conditions.
7. Analyse and report the observed differences.

Security testing and defense ablation are restricted
to authorised local experiments.

Ablation configurations must not be exposed through
normal application endpoints.

## 11. Quantitative Evaluation

Proposed metrics:

- Attack Success Rate
- Attack Prevention Rate
- Functional Test Pass Rate
- False Positive Rate
- Response Latency
- Security Overhead
- Defense Layer Contribution

Proposed experimental scale:

- Security: 36 scenarios, 2 versions, 3 repetitions.
- Functional: 12 scenarios, 2 versions, 3 repetitions.
- Performance: 6 scenarios, 2 versions, 30 repetitions.

Total planned observations before ablation: 648.

These quantities are provisional experimental targets,
not collected results.

Repeated observations are not automatically independent.
Statistical methods must reflect the experimental design.

Performance durations use a monotonic clock.

## 12. Result Management

- results/raw: Original experimental observations
- results/processed: Calculated metrics
- results/figures: Generated visualisations
- results/reports: Automated evaluation reports
- evidence/experiments: Supporting experimental evidence

Each experimental record should include:

- Run identifier
- Test identifier
- Application version
- Vulnerability category
- Defense profile
- Repetition number
- Expected outcome
- Observed outcome
- Duration
- Seed version
- Git commit
- Evidence reference

## 13. Operating Modes

Mode 01: Online Development

Mode 02: Offline Development

Mode 03: Security Testing

Mode 02 is the default development mode.

Mode 03 is mandatory for vulnerable application
experiments and requires verified runtime isolation.

See Security Operating Procedures v1.2.

## 14. Architectural Limitations

The application is an academic research testbed,
not a production-ready e-commerce platform.

Local network isolation does not provide complete
process-level sandboxing.

The architecture does not establish security effectiveness
until implementation and experimental validation have
been completed.

Results should not be generalised to all production
e-commerce systems.

## 15. Architecture Acceptance Criteria

- Seven functional modules implemented in both versions.
- Six vulnerability categories evaluated.
- Independent application and database state.
- Functionally equivalent legitimate workflows.
- Reproducible synthetic datasets.
- Controlled runtime permissions.
- Automated evaluation and structured results.
- Documented security controls and limitations.

