# SecureCommerce Lab - Baseline Test Reconciliation

Version: 1.0
Date: 2026-12-08
Reference revision: 2c3e113
Status: Approved implementation plan pending validation

## 1. Existing Regression Baseline

- Collected test cases: 136.
- Previously executed test cases: 136.
- Previously passed test cases: 136.
- Repository-wide Ruff linting: PASS.
- Repository-wide Ruff formatting: 42/42.
- Formatting AST equivalence: 17/17.

## 2. Variant-sensitive Test Registry

| Test ID | Vulnerability | Decision |
|---|---|---|
| CAT-10 | V01 SQL Injection | Preserve known baseline limitation |
| REV-08 | V02 Stored XSS | Differentiate rendering expectations |
| SHP-06 | V03 Command Injection | Review selected input boundary |
| SHP-07 | V03 Command Injection | Preserve length restrictions where possible |
| ACC-07 | V04 CSRF | Differentiate missing-token expectations |
| ACC-08 | V04 CSRF | Differentiate invalid-token expectations |
| ACC-09 | V04 CSRF | Differentiate cross-session expectations |
| ORD-08 | V05 IDOR | Differentiate object-level authorisation expectations |

V06 authentication throttling requires additional tests
during secured application implementation.

## 3. Test Classification

Functional regression tests evaluate legitimate business
workflows and shared application invariants.

Security regression tests evaluate the expected behaviour
of implemented security controls.

Baseline characterization tests document the behaviour
of controlled vulnerable implementations.

A successful characterization test does not establish
that the vulnerable application is secure.

## 4. Mandatory Invariants

- Identical database schema and synthetic dataset.
- Equivalent legitimate business workflows.
- Consistent HTTP route contract.
- Independent runtime state and session signing keys.
- Authentication preserved outside the selected threat scope.
- Database integrity and transaction atomicity preserved.
- Environmental containment controls remain active.
- No public HTTP endpoints for changing security policies.

## 5. Measurement Rules

Existing functional tests must not be removed merely
because their expected security behaviour differs
between application variants.

Variant-specific expectations must be documented.

A passing baseline characterization test must not be
counted as a successful defense.

Application-level attack outcomes must be measured
separately from functional regression results.

Known legitimate-input failures must be reported rather
than excluded to artificially improve functional metrics.

## 6. Implementation Sequence

1. V01 SQL Injection characterization review.
2. V02 Stored XSS presentation policy.
3. V03 Shipping utility security design.
4. V04 CSRF policy differentiation.
5. V05 Object-level authorisation policy.
6. V06 Authentication baseline review.
7. Functional and security regression reconciliation.
8. Final root-controlled deployment and validation.

## 7. V02 Stored XSS Implementation Results

Date: 2026-12-08

Implementation:

- Variant-specific review presentation template.
- Shared review submission and persistence preserved.
- Secured output encoding preserved.
- REV-08 reconciled for variant-specific expectations.
- Independent guest rendering verification added.

Validation results:

| Test suite | Passed | Total | Duration |
|---|---:|---:|---:|
| Targeted REV-08 | 2 | 2 | 0.50 s |
| Review regression | 16 | 16 | 2.02 s |
| Full regression | 136 | 136 | 22.64 s |

The original review content is preserved in both databases.

The vulnerable variant returns the raw HTML marker, while
the secured variant returns the escaped representation.

These findings establish source-level differentiation
and HTTP response rendering behaviour through the Flask
test client.

Browser-level JavaScript execution and attack prevention
effectiveness remain pending experimental evaluation.

Guest network containment and final application shutdown
were verified. Host-side containment evidence was not
included in the submitted terminal output.

The full regression test summary confirmed 136 passed.
The explicit shell exit code was not recorded.

Evidence:

    evidence/functional/V02-regression.txt

## 8. V03 Bounded Command Interpretation Results

Implementation:

- Variant-specific tracking input resolver.
- Resolver registered through Flask application extensions.
- Shared shipping route and ownership checks preserved.
- Secured native Python processing and allowlisting preserved.
- Existing SHP-01 to SHP-10 tests retained.
- SHP-11 added for both application variants.
- No subprocess or operating system command execution.

Validation results:

| Test suite | Passed | Total | Duration | Exit code |
|---|---:|---:|---:|---:|
| Utility validation | 8 | 8 | Not recorded | Not recorded |
| Targeted SHP-11 | 2 | 2 | 0.54 s | 0 |
| Shipping regression | 22 | 22 | 2.52 s | 0 |
| Full regression | 138 | 138 | 20.42 s | 0 |

The vulnerable variant recognises a fixed laboratory
marker through a bounded command-interpretation model.

The secured variant rejects the corresponding malformed
tracking identifier using strict input allowlisting.

Both variants preserve shipment ownership verification,
tracking identifier length restrictions and business
database integrity.

The observable response marker represents simulated
command interpretation rather than OS command execution.

### Methodological Limitation

This implementation is a bounded simulation and does not
establish an actual CWE-78 operating system command
injection vulnerability.

Simulation outcomes must be reported separately from
actual attack success and prevention measurements.

SC-07 shell elimination and SC-08 input allowlisting are
present in the secured implementation. Their effectiveness
against actual OS command execution has not been established
by this simulation.

Guest network containment and final application shutdown
were verified. Host-side containment evidence was not
included in the submitted terminal output.

Evidence:

    evidence/functional/V03-regression.txt

## 9. V04 CSRF Baseline Differentiation

### 9.1 Scope and traceability

- Vulnerability: V04 - Cross-Site Request Forgery
- Weakness: CWE-352
- Threat: T04 - Tampering
- Target process: P05 - Account
- Target route: R11 - GET/POST /account
- Primary control: SC-10 - CSRF Token Validation
- Supporting controls: SC-11 and SC-12
- Implementation date: 2026-12-09

### 9.2 Implementation approach

The shared account blueprint was refactored into a
blueprint factory with explicit CSRF policy binding.

The secured application retains the default CSRF
enforcement function, including signed token validation
and a token lifetime of 3600 seconds.

The vulnerable application uses a deliberately
differentiated policy exclusively for the isolated
synthetic laboratory baseline.

Policy binding occurs during application creation.
No public endpoint or HTTP-controlled policy selector
was introduced.

### 9.3 Preserved application invariants

The following components remain unchanged in scope
and intended business behavior:

- Account route and endpoint contract.
- Authentication requirements.
- Session-derived customer identity.
- CSRF token generation and account form structure.
- Email format and duplicate-address validation.
- Parameterized SQL and transaction handling.
- Independent application databases.
- Database schema and synthetic data model.
- Runtime containment configuration.

### 9.4 Test contract reconciliation

ACC-07, ACC-08 and ACC-09 were reconciled to reflect
the intended variant-specific CSRF policies.

A shared independent database-state oracle verifies
the expected HTTP response and complete customer
records in the users table.

| Test ID | Scenario | Vulnerable | Secured |
|---|---|---|---|
| ACC-07 | Missing token | 303; target email changed | 400; users unchanged |
| ACC-08 | Invalid token | 303; target email changed | 400; users unchanged |
| ACC-09 | Cross-session token | 303; target email changed | 400; users unchanged |

For the vulnerable baseline, the oracle verifies
that only the intended synthetic customer email
changes and that unrelated customer fields and
records remain unchanged.

For the secured variant, all customer records must
remain unchanged.

ACC-09 additionally verifies that independently
created sessions receive different CSRF tokens.

All ten original account test functions were retained.
AST comparison confirmed that the seven unaffected
account tests, original fixtures and existing helpers
were structurally preserved.

### 9.5 Static verification

| Verification | Result |
|---|---|
| Repository-wide Ruff lint | PASS |
| Ruff formatting | 44 files compliant |
| Modified Python file AST validation | 4/4 PASS |
| Original account test functions | 10/10 preserved |
| Unaffected account tests | 7/7 preserved |
| Git diff whitespace validation | PASS |

### 9.6 Regression verification

Testing date: 2026-12-09.

Testing was conducted using the isolated laboratory
Mode 03, as confirmed by the operator.

| Test group | Passed | Duration | Exit code |
|---|---:|---:|---:|
| Targeted CSRF tests | 6/6 | 1.25 s | 0 |
| Account regression | 20/20 | 3.34 s | 0 |
| Full regression | 138/138 | 19.91 s | 0 |

Full test collection: 138 cases.
Account test collection: 20 cases.

The initial full regression also passed 138 cases
in 20.47 seconds. It was repeated to capture the
pytest exit code correctly after a shell syntax error.

Final regression evidence:

- evidence/functional/V04-regression.txt
- Recorded pytest exit code: 0

Evidence is retained locally and excluded from Git.

### 9.7 Containment verification

Guest-side checks before and after testing confirmed:

- Only the loopback interface was active.
- IPv4 and IPv6 routing tables were empty.
- Both application services were inactive.
- The runtime guard was active.
- No application listeners remained on ports 5000
  or 5001.

Host-side operating mode was operator-confirmed.
Guest-side checks do not independently establish
every VirtualBox containment setting.

### 9.8 Experimental limitations

These results establish component-level policy
differentiation and regression behavior using the
Flask test client and temporary synthetic databases.

They do not independently demonstrate browser-based
CSRF, deployed runtime behavior, or the combined
effectiveness of SC-10, SC-11 and SC-12.

The independent database-state oracle covers the
users table rather than every database table.

SC-11 and SC-12 remain pending for Phase 05.

Browser-based evaluation, actual attack outcome
classification and quantitative ASR/APR measurements
remain pending for subsequent evaluation phases.

A passing vulnerable characterization test indicates
that the intended baseline behavior was observed.
It does not indicate that an attack was prevented.

The deployed application revision remains 900e94c.
The updated development source has not been deployed.

## 10. V05 Object-level Authorization Results

### 10.1 Scope and traceability

- Vulnerability: V05 - Insecure Direct Object Reference
- Weakness: CWE-639
- Threat: T05 - Information Disclosure
- Target process: P04 - Order
- Target route: R10 - Order Detail
- Primary control: SC-13 - Object-level Authorization
- Supporting controls: SC-14 and SC-15
- Implementation date: 2026-12-09

### 10.2 Implementation architecture

The existing order blueprint factory was adapted
to support explicit order detail policy binding.

The secured application retains the original
ownership enforcement mechanism as its default
authorization policy.

Authentication, session-derived customer identity,
parameterized SQL, identifier validation and shared
order management behavior were preserved.

Order history authorization and shipment ownership
verification remain unchanged.

The application factory configuration is established
during application creation.

### 10.3 Preserved application invariants

AST comparison confirmed structural preservation
of the following functions:

- parse_product_id()
- list_customer_orders()
- get_owned_order()
- place_order()
- history()

The shared order function inventory was preserved.

Authentication, account management, shipment
ownership, database schema and runtime containment
configuration were not modified.

### 10.4 Order security test reconciliation

ORD-08 was strengthened to verify object-level
authorization in the secured application using
two independent synthetic customer cases.

The security assertions verify:

- Legitimate access to customer-owned orders.
- Rejection of access to unowned orders.
- Absence of protected order information in
  rejected responses.
- Absence of protected tracking information in
  rejected responses.
- Preservation of order and shipment records.

The existing independent database-state helper
was retained.

All twelve original order test functions remain
present. AST comparison confirmed that all eleven
unaffected order tests, existing fixtures and
original helpers were structurally preserved.

The revised ORD-08 cases are both associated with
the secured application.

### 10.5 Static verification

| Verification | Result |
|---|---|
| Repository-wide Ruff lint | PASS |
| Ruff formatting | 44 files compliant |
| Modified Python file AST validation | 3/3 PASS |
| Original order test functions | 12/12 preserved |
| Unaffected order tests | 11/11 preserved |
| Git diff whitespace validation | PASS |

### 10.6 Regression verification

Testing date: 2026-12-09.

| Test group | Passed | Duration | Exit code |
|---|---:|---:|---:|
| Targeted secured ORD-08 | 2/2 | 0.36 s | 0 |
| Order regression | 24/24 | 2.55 s | 0 |
| Full regression | 138/138 | 19.70 s | 0 |

Full test collection: 138 cases.
Order test collection: 24 cases.

The targeted execution selected both secured
ORD-08 cases and deselected 22 other order cases.

Regression evidence:

- evidence/functional/V05-regression.txt
- Recorded pytest exit code: 0
- Evidence size: 195 bytes

Evidence is retained locally and excluded from Git.

### 10.7 Containment verification

Guest-side checks before and after testing confirmed:

- Only the loopback interface was active.
- IPv4 and IPv6 routing tables were empty.
- Both application services were inactive.
- No application listeners were present on ports
  5000 or 5001.

The initial runtime guard status command contained
a service name typographical error.

Subsequent evidence recovery confirmed:

- Runtime guard activation: 2026-12-09 13:02:59 ICT.
- Successful service execution with exit status 0.
- No service deactivation recorded in the current
  boot journal.
- Active service state during post-execution checks.
- Expected nftables table and rules present during
  recovery verification.

The regression evidence file was created at
13:51:36 ICT and finalized at 13:52:41 ICT.

The service history supports the conclusion that
the runtime guard service was active during testing.

Continuous firewall rule integrity was not
independently monitored.

Complete host-side VirtualBox containment evidence
was not included in the submitted terminal output.

### 10.8 Experimental limitations

The results establish component-level verification
of secured object-level authorization using the
Flask test client and temporary synthetic databases.

The revised ORD-08 test inventory contains two
secured authorization cases rather than one case
for each application variant.

Consequently, preservation of the total regression
test count does not establish preservation of
comparative security coverage.

Vulnerable baseline characterization has not
been independently verified by ORD-08.

Actual attack outcome classification and
quantitative ASR/APR measurements remain pending.

The independent database-state oracle covers
orders and shipments rather than every database
table.

SC-14 and SC-15 remain pending for Phase 05.

Regression execution durations are not controlled
performance benchmarks.

The deployed application revision remains 900e94c.
The updated development source has not been deployed.

## 11. V06 Authentication Rate-limiting Results

### 11.1 Scope and traceability

- Vulnerability: V06 - Brute-force Authentication
- Weakness: CWE-307
- STRIDE category: Spoofing
- Threat: T06
- Related threat: T08 - Resource Exhaustion
- Target process: P01 - Authentication
- Target route: R02 - Login
- Primary control: SC-16 - IP-based Rate Limiting
- Supporting controls: SC-17 and SC-18
- Implementation date: 2026-12-09

### 11.2 Implementation architecture

Flask-Limiter was integrated into the secured
application factory without modifying the shared
authentication implementation.

The implementation follows the previously
documented laboratory configuration.

| Parameter | Configuration |
|---|---|
| Login POST limit | 10 requests per minute per IP |
| Rate-limiting strategy | Fixed window |
| Storage | Local memory |
| Client identity | Flask remote address |
| Global default limits | None |
| Rate-limit response | HTTP 429 |
| Response headers | Enabled |
| Permanent account lockout | Disabled |
| Flask-Limiter version | 4.1.1 |
| limits version | 5.8.0 |

The selected threshold is a laboratory design
decision rather than a mandatory OWASP value.

Limiter instances are initialized independently
during secured application creation.

No additional dependencies or database schema
changes were required.

### 11.3 Preserved application invariants

The following shared mechanisms were preserved:

- Password hashing and verification.
- Parameterized authentication queries.
- Dummy password hash handling.
- Username and password length validation.
- Generic authentication failure responses.
- Session creation and clearing.
- Stale session handling.
- Logout behavior.
- Independent application signing keys.

The vulnerable application factory and shared
authentication source were not modified.

### 11.4 Defensive test expansion

Six secured authentication tests were added.

| Test ID | Verification objective |
|---|---|
| AUTH-09 | Rate-limit enforcement and response headers |
| AUTH-10 | Legitimate authentication within policy |
| AUTH-11 | Application-instance state isolation |
| AUTH-12 | Controlled fixed-window expiry recovery |
| AUTH-13 | Login GET and health availability |
| AUTH-14 | Unauthenticated session-state preservation |

The original eight authentication test functions,
existing fixtures and helpers were preserved.

The authentication test inventory increased from
eight to fourteen functions and from sixteen to
twenty-two collected cases.

The full regression inventory increased from
138 to 144 collected cases.

The new tests use bounded synthetic forms and
known synthetic credentials to verify defensive
policy behavior.

AUTH-12 uses a test-scoped controlled clock
without modifying the operating system clock.

AUTH-11 uses independent application instances
and signing keys with a shared synthetic database
to isolate limiter-state behavior.

### 11.5 Static verification

| Verification | Result |
|---|---|
| Repository-wide Ruff lint | PASS |
| Ruff formatting | 44 files compliant |
| Python AST validation | PASS |
| Original authentication functions | 8/8 preserved |
| New defensive test functions | 6 |
| Total authentication functions | 14 |
| Git diff whitespace validation | PASS |

Before documentation, two source and test files
were modified with 134 insertions and no deletions.

### 11.6 Regression verification

Testing date: 2026-12-09.

| Test group | Passed | Duration | Exit code |
|---|---:|---:|---:|
| Targeted V06 defensive regression | 6/6 | 1.14 s | 0 |
| Authentication regression | 22/22 | 3.36 s | 0 |
| Full regression | 144/144 | 21.96 s | 0 |

Full test collection: 144 cases.
Authentication test collection: 22 cases.

All six new defensive tests passed. The targeted
execution deselected sixteen existing cases.

Controlled expiry recovery was successfully
verified with limits version 5.8.0.

Regression evidence:

- evidence/functional/V06-regression.txt
- Recorded pytest exit code: 0
- Evidence size: 195 bytes

Evidence is retained locally and excluded from Git.

### 11.7 Containment verification

Guest-side checks before and after testing confirmed:

- Only the loopback interface was active.
- IPv4 and IPv6 routing tables were empty.
- Both application services were inactive.
- The runtime guard service was active.
- No application listeners were present on ports
  5000 or 5001.

Testing used the in-process Flask test client.

Host-side operating mode was operator-confirmed.
Complete independent VirtualBox configuration
evidence was not included in the terminal output.

Continuous firewall rule integrity was not
independently monitored.

The runtime guard applies to service accounts.
Its active status does not establish sandboxing
of the development-user pytest process.

### 11.8 Experimental limitations

These results establish component-level
verification of SC-16 defensive behavior.

Independent per-IP counter behavior was not
explicitly verified by the new test suite.

Application-instance state isolation does not
establish client-address state isolation.

Local-memory storage is unsuitable for distributed
production deployments without shared coordination.

Fixed-window enforcement does not provide the
same guarantees as rolling-window enforcement.

Controlled clock recovery verifies expiry logic
rather than real-world timing accuracy.

SC-17 account-based throttling and SC-18
authentication event logging remain pending
for Phase 05.

Actual credential-guessing attack outcomes,
comparative security effectiveness and quantitative
ASR/APR measurements have not been established.

Regression execution durations are not controlled
performance benchmarks.

The deployed application revision remains 900e94c.
The updated development source has not been deployed.

## 12. Consolidated Regression and Security Control Reconciliation

### 12.1 Reconciliation scope

Date: 2026-12-09
Reference revision: f1c1525

This section consolidates the functional regression,
security control traceability and experimental readiness
reviews performed after the six vulnerability
implementation milestones.

Completion of these milestones does not establish
complete security effectiveness.

### 12.2 Final functional test inventory

| Module | Functions | Collected cases |
|---|---:|---:|
| Account | 10 | 20 |
| Application factory | 10 | 10 |
| Authentication | 14 | 22 |
| Catalogue | 10 | 20 |
| Database | 10 | 10 |
| Orders | 12 | 24 |
| Reviews | 8 | 16 |
| Shipping | 11 | 22 |
| Total | 85 | 144 |

The initial reconciliation baseline contained 136 cases.

The final inventory contains 144 cases, representing
a net increase of eight cases.

The increase results from two V03 characterization
cases and six V06 defensive regression cases.

The latest full regression returned 144 passed
in 21.96 seconds with exit code 0.

A passing regression suite does not establish
complete source code coverage or attack prevention.

### 12.3 Historical regression evidence

| Milestone | Passed | Duration | Exit code in evidence file |
|---|---:|---:|---|
| Post-formatting | 136/136 | 24.62 s | Not recorded |
| V02 | 136/136 | 22.64 s | Not recorded |
| V03 | 138/138 | 20.42 s | Not recorded |
| V04 | 138/138 | 19.91 s | 0 |
| V05 | 138/138 | 19.70 s | 0 |
| V06 | 144/144 | 21.96 s | 0 |

All six regression evidence files were inspected.

SHA-256 checksums were calculated for all six files
during the consolidated evidence audit.

These checksums establish reference values at the
time of inspection, not proof of historical authenticity.

The V03 exit code is separately documented in
Section 8 but is absent from its raw regression file.

Historical regression durations are not controlled
application performance benchmarks.

### 12.4 Primary threat traceability

| Threat | Vulnerability | Primary control | Existing test evidence |
|---|---|---|---|
| T01 | V01 | SC-01 | CAT-02 to CAT-06, CAT-10 |
| T02 | V02 | SC-04 | REV-08 |
| T03 | V03 | SC-07 | SHP-06, SHP-07, SHP-11 |
| T04 | V04 | SC-10 | ACC-07 to ACC-09 |
| T05 | V05 | SC-13 | ORD-06 to ORD-09 |
| T06 | V06 | SC-16 | AUTH-09 to AUTH-14 |

These mappings identify relevant regression evidence.
They do not imply complete verification of every
security property associated with each control.

### 12.5 Security control status

| Control | Classification | Remaining work |
|---|---|---|
| SC-01 | Implemented | Security effectiveness evaluation |
| SC-02 | Verified | Extended legitimate-input coverage |
| SC-03 | Partial | Database access assurance |
| SC-04 | Verified | Browser-level verification |
| SC-05 | Pending | CSP implementation |
| SC-06 | Framework default | Explicit cookie policy and verification |
| SC-07 | Verified with limitations | Simulation limitation retained |
| SC-08 | Verified | Input boundary review |
| SC-09 | Verified with limitations | Runtime containment assurance |
| SC-10 | Verified | Browser-level verification |
| SC-11 | Pending | SameSite policy |
| SC-12 | Pending | Origin verification |
| SC-13 | Verified | Consolidated authorization review |
| SC-14 | Partial | Centralised default-deny policy |
| SC-15 | Pending | Access violation logging |
| SC-16 | Verified with limitations | Independent per-IP verification |
| SC-17 | Pending | Account-based throttling |
| SC-18 | Pending | Authentication event logging |

Status distribution:

- Verified: 5.
- Verified with limitations: 3.
- Implemented: 1.
- Partial: 2.
- Framework default, explicitly unverified: 1.
- Pending: 6.

All eighteen controls have been classified.

Verification refers to the relevant component-level
evidence rather than comprehensive security assurance.

### 12.6 Supplementary threat reconciliation

| Threat | Current disposition |
|---|---|
| T07 | Structured event logging pending |
| T08 | SC-16 component verified; SC-17 pending |
| T09 | Independent sessions present; cookie policy review pending |
| T10 | Runtime isolation present; logging assurance pending |
| T11 | Evidence checksums calculated; trusted manifest pending |
| T12 | Local isolation verified at checkpoints; production TLS excluded |

No threat is classified as fully mitigated.

Residual risks must be reassessed after the
remaining implementation and evaluation phases.

### 12.7 Outstanding limitations register

| ID | Limitation | Disposition |
|---|---|---|
| LIM-01 | V03 bounded simulation | Retained by owner decision; lecturer acceptance pending |
| LIM-02 | V01 legitimate apostrophe limitation | Retain and disclose |
| LIM-03 | Socket binding enforcement limitation | Compensating network control retained |
| LIM-04 | Incomplete independent host-side evidence | Verify before runtime testing |
| LIM-05 | Firewall reboot and continuous integrity assurance | Further review required |
| LIM-06 | Deployed revision remains 900e94c | Runtime readiness review |
| LIM-07 | Deployed business workflows not fully verified | Runtime verification pending |
| LIM-08 | Missing historical exit codes in raw files | Historical limitation retained |
| LIM-09 | V05 comparative characterization incomplete | Separate evaluation required |
| LIM-10 | Independent per-IP behavior unverified | Phase 05 verification |
| LIM-11 | Quantitative security measurements unavailable | Phases 06 and 07 |
| LIM-12 | Weekly Feedback 2 status unconfirmed | Lecturer feedback pending |

V03 does not establish an actual CWE-78 vulnerability.

Simulated outcomes must remain separate from actual
attack success and prevention measurements.

The owner confirmed retention of the bounded
simulation on 2026-12-09.

### 12.8 Data security and session policy limitations

SQLite remains the selected database architecture.

Separate database files and runtime filesystem
permissions restrict access between variants.

SQLite read-write connection mode does not provide
table-level database privilege separation.

HttpOnly currently relies on framework defaults
rather than an explicit application policy.

SameSite and origin verification require further
implementation and verification.

Production HTTPS and Secure-cookie enforcement
remain outside the local HTTP experimental scope.

### 12.9 Evaluation framework readiness

The functional regression package contains eight
test modules with 85 functions and 144 cases.

The following tracked packages currently contain
initial package structure only:

- evaluation/security_tests
- evaluation/ablation_tests
- evaluation/performance_tests
- evaluation/report_generator

Their substantive implementation remains scheduled
for the ADEF framework development phase.

No actual attack success or prevention rates,
false-positive rates or controlled performance
measurements have been established.

### 12.10 Proposed Phase 05 work packages

| Work package | Scope | Controls |
|---|---|---|
| WP-05.01 | HTTP and browser security | SC-05, SC-06 |
| WP-05.02 | CSRF defense-in-depth | SC-11, SC-12 |
| WP-05.03 | Centralised authorization | SC-14 |
| WP-05.04 | Authentication protection | SC-16, SC-17 |
| WP-05.05 | Structured security logging | SC-15, SC-18 |
| WP-05.06 | Data and runtime assurance | SC-03, SC-09 |
| WP-05.07 | Integrated defensive regression | SC-01 to SC-18 |

The proposed work packages consolidate related
controls without changing the approved research scope.

Final sequencing remains subject to Phase 05
planning and outstanding lecturer feedback.

### 12.11 Readiness conclusion

The development source and functional regression
suite are ready for the runtime readiness review.

This conclusion does not authorize unrestricted
execution or establish complete containment.

Environmental containment must remain active
throughout all subsequent experiments.

Existing implementation evidence, historical
failures and methodological limitations must
be retained.

The current development revision is not the
currently deployed runtime revision.

Final Phase 04 closure remains conditional on
runtime readiness verification and evidence review.

## 13. Weekly Feedback 02 Reconciliation Addendum

Date: 2026-12-10
Decisions: D10-D14
Reference: WEEKLY_FEEDBACK_02_RECONCILIATION.md

### 13.1. Historical Record Preservation

Sections 1-12 remain historical checkpoint records.
Their original observations and limitations are retained.

This addendum records subsequent developments without
rewriting earlier evidence.

### 13.2. Updated Limitation Dispositions

| ID | Updated disposition |
|---|---|
| LIM-01 | Simulation accepted in principle by lecturer; actual CWE-78 limitation retained |
| LIM-02 | Legitimate apostrophe limitation retained |
| LIM-03 | Socket binding enforcement limitation retained |
| LIM-04 | Host-side evidence partially addressed; complete verification still required |
| LIM-05 | Reboot and continuous firewall assurance remain outstanding |
| LIM-06 | Secured runtime synchronised to 9b5e4d3; vulnerable deployed revision remains 900e94c |
| LIM-07 | Full deployed business workflow verification remains outstanding |
| LIM-08 | Historical missing exit codes retained |
| LIM-09 | Comparative evidence remains incomplete |
| LIM-10 | Independent per-IP behaviour remains unverified |
| LIM-11 | Quantitative empirical security measurements remain unavailable |
| LIM-12 | Lecturer feedback received and reviewed; feedback receipt issue closed |

Closure of LIM-12 does not establish completion
of all resulting change requests.

### 13.3. Operational Threat Model

STRIDE v2.0 retains eleven operational threats.

T11 is excluded from the operational threat inventory
but remains preserved in the historical model.

Experimental evidence integrity remains an ADEF
methodological requirement.

### 13.4. Evaluation Methodology

ADEF_EVALUATION_METHODOLOGY.md defines the revised
evidence classification, quantitative metrics,
model-based contribution studies and reporting rules.

Historical regression results remain unchanged.

The 144/144 functional regression result must not
be interpreted as empirical attack prevention.

### 13.5. Outstanding Artifact Review

STRIDE v2.0 PNG, SVG and PDF exports were generated.

File formats and checksums were verified through
terminal evidence.

Direct PNG and PDF content review is deferred at
the project owner's request.

Formal owner approval of revised risk ratings
remains outstanding.
