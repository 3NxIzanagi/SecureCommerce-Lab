# SecureCommerce Lab - Phase 05 Control Verification

Version: 1.0
Started: 2026-12-10
Reference revision: bddbe69
Phase: Defense-in-Depth Implementation

## 1. Purpose

This document records security control implementation,
component verification, functional regression results
and outstanding limitations during Phase 05.

Evidence classification follows
ADEF_EVALUATION_METHODOLOGY.md.

Component verification does not independently
establish empirical attack prevention.

## 2. WP-05.01 - HTTP and Browser Security

Task: 54
Date: 2026-12-10
Threat: T02
Vulnerability category: V02
Controls: SC-05, SC-06

### 2.1. Implementation

SC-05 introduces a central Content Security Policy
response handler in the secured application factory.

The policy includes eight directives:

- default-src 'self'
- script-src 'self'
- style-src 'self'
- img-src 'self'
- object-src 'none'
- base-uri 'none'
- frame-ancestors 'none'
- form-action 'self'

SC-06 introduces explicit HttpOnly configuration
for both application variants.

The shared application factory enforces this policy
after configuration overrides are applied.

Existing output encoding, session isolation and
application functionality remain unchanged.

### 2.2. Source Traceability

| File | Purpose |
|---|---|
| apps/common/config.py | Explicit HttpOnly default |
| apps/common/factory.py | Shared HttpOnly enforcement |
| apps/secured/__init__.py | CSP response policy |
| evaluation/security_tests/test_browser_security.py | Dedicated defensive verification |

### 2.3. Control Verification Results

| Test ID | Verification objective | Result |
|---|---|---|
| BRS-01 | CSP response header presence | 3/3 PASS |
| BRS-02 | Exact CSP directives | 1/1 PASS |
| BRS-03 | Representative error responses | 2/2 PASS |
| BRS-04 | Local stylesheet compatibility | 1/1 PASS |
| BRS-05 | Explicit HttpOnly configuration | 1/1 PASS |
| BRS-06 | Issued secured session cookie attribute | 1/1 PASS |
| BRS-07 | Legitimate authentication and session | 1/1 PASS |
| BRS-08 | Configuration isolation through AFT-03 | Existing regression PASS |

Ten dedicated browser security cases were collected
and passed.

BRS-08 is covered by the existing functional
regression suite and is not counted again.

### 2.4. Regression and Code Quality

| Test suite | Passed | Total | Duration | Exit code |
|---|---:|---:|---:|---:|
| Browser security | 10 | 10 | 1.44 s | 0 |
| Functional regression | 144 | 144 | 22.35 s | 0 |
| Consolidated evaluation | 154 | 154 | 22.49 s | 0 |

Additional verification:

- Ruff linting: PASS.
- Ruff formatting: 49 files already formatted.
- Python compilation: PASS.
- Git whitespace verification: PASS.

Results are transcribed from the observed terminal
output. These records are not independent raw
test output files.

Repeated suite executions must not be counted
as independent security observations.

### 2.5. Updated Control Status

| Control | Previous status | Updated status |
|---|---|---|
| SC-04 | Component verified | Preserved |
| SC-05 | Pending | HTTP response policy verified |
| SC-06 | Default; unverified | Component verified |

### 2.6. Methodological Limitations

Flask test-client verification establishes response
properties and application behaviour.

It does not establish actual browser-level CSP
enforcement.

The local stylesheet test establishes resource
availability, not complete visual compatibility.

The issued HttpOnly cookie attribute was verified
for the secured application.

Explicit HttpOnly defaults were checked for both
application variants. Override resistance and
browser-level cookie isolation were not independently
tested.

HttpOnly does not prevent all consequences of XSS.

CSP remains a supporting defense and does not
replace context-appropriate output encoding.

Production HTTPS and Secure-cookie enforcement
remain outside the current laboratory scope.

No empirical ASR or APR measurements are claimed.

### 2.7. Deployment Status

The changes apply to development source.

Deployment to the isolated runtime directories
has not been performed or verified in Task 54.

Environmental containment requirements remain
unchanged.

## 3. WP-05.02 - CSRF Defense-in-Depth

Task: 55
Date: 2026-12-10
Reference revision: ecfdbaf
Threat: T04
Vulnerability category: V04
Controls: SC-11, SC-12
Primary control retained: SC-10

### 3.1. Implementation

SC-11 introduces an explicit SameSite=Lax
session cookie policy for both application variants.

The shared application factory applies the policy
after configuration overrides.

Existing HttpOnly protection remains enabled.

SC-12 introduces exact trusted origin validation
for authenticated account updates in the secured
application.

The laboratory trusted origin is:

    http://127.0.0.1:5000

Missing, opaque, invalid and untrusted origin
metadata are rejected with HTTP 400.

Existing Flask-WTF token validation remains active,
with a token lifetime of 3600 seconds.

The account route, database schema and business
operations remain unchanged.

### 3.2. Source Traceability

| File | Purpose |
|---|---|
| apps/common/config.py | Explicit SameSite default |
| apps/common/factory.py | Shared SameSite enforcement |
| apps/secured/__init__.py | Trusted origin and existing token policy integration |
| evaluation/functional_tests/test_account.py | Synthetic trusted-origin environment |
| evaluation/security_tests/test_csrf_security.py | Dedicated defensive verification |

### 3.3. Control Verification Results

| Test ID | Verification objective | Result |
|---|---|---|
| CSF-01 | Explicit SameSite configuration | 1/1 PASS |
| CSF-02 | Issued secured session cookie attributes | 1/1 PASS |
| CSF-03 | Legitimate account update | 1/1 PASS |
| CSF-04 | Defensive origin validation | 4/4 PASS |
| CSF-05 | Legitimate account read | 1/1 PASS |

Eight dedicated CSRF security cases passed.

Existing account regression assertions were
preserved. Synthetic request environment metadata
was updated to reflect the trusted laboratory origin.

### 3.4. Regression and Code Quality

| Test suite | Passed | Total | Duration | Exit code |
|---|---:|---:|---:|---:|
| CSRF security | 8 | 8 | 1.53 s | 0 |
| Combined security verification | 18 | 18 | 2.54 s | 0 |
| Functional regression | 144 | 144 | 20.17 s | 0 |
| Consolidated evaluation | 162 | 162 | 22.43 s | 0 |

Additional verification:

- Ruff linting: PASS.
- Ruff formatting: 51 files already formatted.
- Python compilation: PASS.
- Git whitespace verification: PASS.

The reported Ruff inventory exceeds the expected
count by one file. Reconcile the inventory during
the integrated Phase 05 verification.

Results are transcribed from observed terminal
output rather than independent raw result files.

Repeated suite executions are not independent
security observations.

### 3.5. Updated Control Status

| Control | Previous status | Updated status |
|---|---|---|
| SC-05 | HTTP response policy verified | Preserved |
| SC-06 | Component verified | Preserved |
| SC-10 | Component verified | Preserved |
| SC-11 | Pending | Cookie attribute verified |
| SC-12 | Pending | Component verified |

### 3.6. Methodological Limitations

Flask test-client verification establishes cookie
attributes, request validation behaviour and
synthetic account-state preservation.

Actual browser SameSite enforcement has not
been independently verified.

The issued session cookie was checked for the
secured application.

SameSite is not equivalent to same-origin
validation and does not replace CSRF tokens.

Origin verification is restricted to authenticated
account updates. Application-wide CSRF protection
has not been established.

The fail-closed origin policy may restrict legitimate
clients that omit Origin metadata.

The canonical trusted origin is specific to the
current laboratory environment.

Independent execution-path instrumentation for
SC-10 and SC-12 remains outstanding.

Production HTTPS and Secure cookies remain
outside the current implementation scope.

No empirical ASR or APR measurements are claimed.

### 3.7. Deployment Status

The changes apply to development source only.

Runtime deployment synchronisation has not
been performed or verified in Task 55.

Environmental containment requirements remain
unchanged.

## 4. WP-05.03 - Centralised Authorisation

Task: 56
Date: 2026-12-10
Reference revision: 092a372
Threat: T05
Vulnerability category: V05
Control: SC-14
Primary control retained: SC-13

### 4.1. Implementation

SC-14 introduces a shared customer authorisation
module for consistent scope validation and
unavailable-resource handling.

The module contains three functions:

- valid_customer_id
- require_customer_scope
- require_resource

Customer scope must match the authenticated
server-side identity.

Missing, invalid or inconsistent customer scopes
are rejected with HTTP 404.

Existing ownership-scoped queries remain responsible
for object-level authorisation.

The shared policy is integrated into order history,
owned order retrieval and shipment lookup.

Existing authentication decorators, parameterised
queries and database relationships are retained.

### 4.2. Source Traceability

| File | Purpose |
|---|---|
| apps/common/authorization.py | Centralised authorisation policy |
| apps/common/orders.py | Order retrieval policy integration |
| apps/common/shipping.py | Shipment retrieval policy integration |
| evaluation/security_tests/test_authorization.py | Dedicated component verification |

### 4.3. Control Verification Results

| Test ID | Verification objective | Result |
|---|---|---|
| AZ-01 | Valid authenticated customer scope | 1/1 PASS |
| AZ-02 | Default-deny scope decisions | 7/7 PASS |
| AZ-03 | Available resource preservation | 1/1 PASS |
| AZ-04 | Unavailable resource handling | 1/1 PASS |

Ten dedicated authorisation verification cases
were collected and passed.

Component tests use isolated synthetic identities
and mocked identity retrieval.

### 4.4. Regression and Code Quality

| Test suite | Passed | Selected | Deselected | Duration | Exit code |
|---|---:|---:|---:|---:|---:|
| Authorisation verification | 10 | 10 | 0 | 0.16 s | 0 |
| Combined security verification | 28 | 28 | 0 | 2.53 s | 0 |
| Selected functional regression | 86 | 86 | 58 | 15.63 s | 0 |

The selected functional regression used the
pytest expression "not vulnerable".

A total of 114 distinct selected verification
cases passed across the combined security
and functional suites.

The full 144-case functional regression suite
was not rerun at this checkpoint.

The current combined test inventory is 172 cases,
of which 58 remain unexecuted at this revision.

Additional verification:

- Ruff linting: PASS.
- Ruff formatting: 53 files already formatted.
- Python compilation: PASS.
- Git whitespace verification: PASS.

Results are transcribed from observed terminal
output rather than independent raw result files.

Repeated suite executions are not independent
security observations.

### 4.5. Updated Control Status

| Control | Previous status | Updated status |
|---|---|---|
| SC-13 | Component verified | Ownership protections retained |
| SC-14 | Partially implemented | Component verified |
| SC-15 | Pending | Scheduled for Task 58 |

### 4.6. Methodological Limitations

The centralised policy does not constitute a
complete application-wide authorisation framework.

The resource availability helper does not
independently verify object ownership.

Ownership enforcement remains dependent on
the corresponding scoped database queries.

Mocked identity verification establishes component
behaviour rather than complete runtime effectiveness.

The functional selection is based on pytest
test identifiers and is not an independent
certification of variant coverage.

Deselected tests must not be reported as passed.

No empirical IDOR attack success or prevention
measurements are claimed.

Structured access violation logging remains
scheduled for WP-05.05.

### 4.7. Deployment Status

The changes apply to development source only.

Runtime deployment synchronisation has not
been performed or verified in Task 56.

Environmental containment requirements remain
unchanged.

## 5. WP-05.04 - Authentication Protection

Task: 57
Reference revision: a135d4e
Primary threat: T06
Related threat: T08
Vulnerability category: V06
Controls: SC-16, SC-17

### 5.1. Implementation

SC-17 introduces bounded, temporary account-based
authentication throttling.

The policy uses independent in-memory state,
a monotonic clock and synchronised individual
state operations.

The implementation supports temporary cooldowns,
automatic recovery, successful authentication
state reset and idle state expiration.

Permanent account lockout is not implemented.

Existing SC-16 rate limiting, password verification,
generic credential failure responses and session
management are retained in the development source.

### 5.2. Source Traceability

| File | Purpose |
|---|---|
| apps/common/throttling.py | Bounded account throttling policy |
| apps/common/auth.py | Authentication lifecycle integration |
| apps/secured/__init__.py | Independent secured application state |
| evaluation/security_tests/test_account_throttling.py | Deterministic component verification |

### 5.3. Control Verification Results

| Test ID | Verification objective | Result |
|---|---|---|
| THR-01 | Initial state | PASS |
| THR-02 | Failure threshold | PASS |
| THR-03 | Cooldown recovery | PASS |
| THR-04 | Maximum cooldown | PASS |
| THR-05 | Active cooldown non-extension | PASS |
| THR-06 | Successful authentication reset | PASS |
| THR-07 | Independent states | PASS |
| THR-08 | Instance isolation | PASS |
| THR-09 | Bounded capacity | PASS |
| THR-10 | Idle state expiration | PASS |

Ten dedicated component verification cases passed.

The tests use synthetic policy states and a
deterministic simulated clock.

### 5.4. Regression and Code Quality

| Test suite | Passed | Selected | Deselected | Duration |
|---|---:|---:|---:|---:|
| Account throttling | 10 | 10 | 0 | 0.03 s |
| Combined security verification | 38 | 38 | 0 | 2.58 s |
| Selected authentication regression | 6 | 6 | 16 | 0.96 s |

All three executions reported successful results.

The targeted test exit status was displayed as
0q due to an additional character in the echo
command. This indicates an exit status of zero.

The selected authentication regression verified:

- Login page availability.
- Valid login.
- Logout.
- Logout method restriction.
- Anonymous logout handling.
- Stale session handling.

A total of 44 distinct selected verification
cases passed across the combined security suite
and selected authentication regression.

The expected combined inventory is 182 cases.
The full inventory was not executed during Task 57.

Additional verification:

- Ruff linting: PASS.
- Ruff formatting: 55 files already formatted.
- Python compilation: PASS.
- Git whitespace verification: PASS.

Results are transcribed from observed terminal
output rather than independent raw result files.

Repeated suite executions are not independent
security observations.

### 5.5. Updated Control Status

| Control | Previous status | Updated status |
|---|---|---|
| SC-16 | Verified with limitations | Existing implementation retained |
| SC-17 | Pending | Component verified with limitations |
| SC-18 | Pending | Scheduled for Task 58 |

### 5.6. Methodological Limitations

The deterministic tests establish defensive
state-machine behaviour, not empirical
authentication attack prevention.

Complete HTTP-level cooldown integration and
final Retry-After response behaviour have not
been independently verified.

Independent per-IP limiter behaviour remains
unverified under LIM-10.

Throttling state is process-local and is lost
when the application restarts.

Individual state operations are synchronised,
but the entire concurrent authentication
lifecycle is not atomic.

Storage saturation may restrict legitimate
authentication and must be considered in
residual availability risk assessment.

The full historical functional regression
suite was not rerun at this checkpoint.

Production distributed state management and
availability assurance remain outside the
verified implementation scope.

No empirical ASR or APR measurements are claimed.

### 5.7. Deployment Status

The changes apply to development source only.

Runtime deployment synchronisation has not
been performed or verified in Task 57.

Environmental containment requirements remain
unchanged.

## 6. WP-05.05 - Structured Security Logging

Task: 58
Reference revision: afc79f6
Primary threats: T05, T06
Related threats: T07, T08, T10
Controls: SC-15, SC-18

### 6.1. Implementation

SC-15 introduces structured logging of selected
authorisation denial and resource availability
decisions.

SC-18 introduces structured authentication and
logout event recording.

A centralised security logging module constructs
allowlisted JSON records using twelve fields:

- schema_version
- event_id
- timestamp
- request_id
- app_version
- app_variant
- event_type
- control_id
- user_id
- endpoint
- outcome
- http_status

Request and event identifiers are generated
server-side using UUIDs.

Timestamps use UTC.

Application version metadata currently uses the
development label phase05-wp05.05-dev.

The logger uses Python standard logging with the
system journal as the intended runtime destination.

Existing authentication and authorisation decisions
remain unchanged.

No deployment configuration changes were required.

### 6.2. Source Traceability

| File | Purpose |
|---|---|
| apps/common/security_logging.py | Structured operational security logging |
| apps/common/authorization.py | Authorisation decision event marking |
| apps/secured/__init__.py | Secured application logging lifecycle |
| evaluation/security_tests/test_security_logging.py | Dedicated logging verification |

### 6.3. Control Verification Results

| Test ID | Verification objective | Result |
|---|---|---|
| LOG-01 | Authentication event schema | 4/4 PASS |
| LOG-02 | Authorisation decision recording | 2/2 PASS |
| LOG-03 | Unrelated response classification | 2/2 PASS |
| LOG-04 | Event and request ID independence | 1/1 PASS |
| LOG-05 | Legitimate authentication integration | 1/1 PASS |

Ten dedicated logging verification cases passed.

LOG-01 and LOG-02 use isolated synthetic fixtures.

LOG-05 verifies legitimate login and logout logging
using the secured application and a temporary
synthetic customer database.

Selected sensitive-data exclusion assertions passed.

These assertions apply to the dedicated structured
event records rather than all application logs.

### 6.4. Regression and Code Quality

| Test suite | Passed | Selected | Deselected | Duration | Exit code |
|---|---:|---:|---:|---:|---:|
| Logging verification | 10 | 10 | 0 | 0.41 s | 0 |
| Combined security verification | 48 | 48 | 0 | 2.63 s | 0 |
| Selected functional regression | 11 | 11 | 57 | 1.51 s | 0 |

The selected functional regression collected
68 authentication, order and shipping cases.

Eleven selected secured application cases passed.

A total of 59 distinct verification cases passed
across the combined security suite and selected
functional regression.

The expected combined inventory is 192 cases.

The full inventory was not executed during Task 58.
A total of 133 inventory cases remain unexecuted
at this checkpoint.

Additional verification:

- Ruff linting: PASS.
- Ruff formatting: 57 files already formatted.
- Python compilation: PASS.
- Git whitespace verification: PASS.

Results are transcribed from observed terminal
output rather than independent raw result files.

Repeated suite executions are not independent
security observations.

### 6.5. Updated Control Status

| Control | Previous status | Updated status |
|---|---|---|
| SC-13 | Component verified | Existing ownership protections retained |
| SC-14 | Component verified | Existing default-deny policy retained |
| SC-15 | Pending | Component verified with limitations |
| SC-16 | Verified with limitations | Existing implementation retained |
| SC-17 | Verified with limitations | Existing implementation retained |
| SC-18 | Pending | Component verified with limitations |

### 6.6. Methodological Limitations

Structured event serialization and captured
Python logging records have been verified.

Actual journal ingestion, persistence, retention
and protected storage have not been independently
verified.

The application version field is a development
label rather than an exact deployed revision.

HTTP status-based authentication event classification
does not independently establish which defensive
control caused a restriction.

Unavailable-resource events do not establish
that an IDOR attack occurred.

Authorisation event verification uses synthetic
fixtures. Actual secured route-level denial-event
delivery remains outstanding.

The logger does not cover all business transactions,
infrastructure errors or application routes.

Sensitive-data exclusion verification is limited
to the selected structured event records.

Logging failure handling and application response
preservation during logging failures remain
unverified.

Application-generated events require independent
corroboration where appropriate.

Tamper-proof logging is not claimed.

No empirical ASR or APR measurements are claimed.

### 6.7. Deployment Status

The changes apply to development source only.

Runtime deployment synchronisation has not
been performed or verified in Task 58.

Environmental containment requirements remain
unchanged.

## 7. WP-05.06 - Data and Runtime Assurance

Task: 59
Date: 2026-12-11
Reference revision: d0bdd64
Primary threats: T01, T03
Related threat: T10
Controls: SC-03, SC-09

### 7.1. Implementation

SC-03 introduces explicit SQLite connection hardening
through three mandatory configuration options:

| Configuration | Required value |
|---|---|
| SQLITE_DBCONFIG_DEFENSIVE | True |
| SQLITE_DBCONFIG_TRUSTED_SCHEMA | False |
| SQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION | False |

The development environment provides Python 3.12.3
and SQLite 3.45.1.

All three required configuration interfaces were
confirmed available.

Each application database connection applies
the required settings and verifies their
effective values.

Configuration failures close the connection
and propagate the corresponding error.

Existing database access mode, foreign-key
enforcement, row factory and busy timeout
remain unchanged.

The shared connection hardening applies to
both application variants as a common baseline
protection.

Database schema and initialisation scripts
remain unchanged.

SC-09 assurance reconciles existing service
configuration and filesystem metadata without
modifying deployment containment controls.

### 7.2. Source Traceability

| File | Purpose |
|---|---|
| apps/common/database.py | Mandatory SQLite connection configuration |
| evaluation/security_tests/test_data_protection.py | Dedicated data protection verification |
| deployment/systemd/scl-secured.service | Existing least-privilege configuration |
| documentation/RUNTIME_SECURITY.md | Historical runtime assurance evidence |

The deployment and historical runtime evidence
files are references rather than modified files
in this work package.

### 7.3. Control Verification Results

| Test ID | Verification objective | Result |
|---|---|---|
| DAT-01 | Defensive configuration readback | PASS |
| DAT-02 | Trusted schema configuration readback | PASS |
| DAT-03 | Extension loading configuration readback | PASS |
| DAT-04 | Missing database creation prevention | PASS |
| DAT-05 | Existing connection settings | PASS |
| DAT-06 | Legitimate database read | PASS |
| DAT-07 | Legitimate committed write | PASS |
| DAT-08 | Transaction rollback | PASS |

Eight dedicated data protection cases passed.

The verification uses disposable synthetic
databases rather than deployed runtime data.

The first three test cases verify effective
configuration values on two independent
connections per case.

### 7.4. Regression and Code Quality

| Test suite | Passed | Selected | Deselected | Duration | Exit code |
|---|---:|---:|---:|---:|---:|
| Data protection verification | 8 | 8 | 0 | 0.16 s | 0 |
| Combined security verification | 56 | 56 | 0 | 2.87 s | 0 |
| Database foundation | 10 | 10 | 0 | 7.29 s | 0 |
| Application foundation | 10 | 10 | 0 | 0.51 s | 0 |
| Selected secured workflows | 8 | 8 | 60 | 1.23 s | 0 |

A total of 84 distinct selected verification
cases passed.

The eight targeted data protection cases are
already included in the combined security suite
and must not be counted twice.

The expected combined inventory is 200 cases.
The full inventory was not executed during
Task 59.

A total of 116 expected inventory cases were
not executed at this checkpoint.

Additional verification:

- Ruff linting: PASS.
- Ruff formatting: 58 files already formatted.
- Python compilation: PASS.
- Git whitespace verification: PASS.

Results are transcribed from observed terminal
output rather than independent raw result files.

Repeated executions are not independent
security observations.

### 7.5. Runtime Configuration Assurance

| Property | Observed result |
|---|---|
| Service identity | scl-secure |
| Service UID | 994 |
| Service GID | 981 |
| Runtime directory | root:scl-secure, mode 750 |
| Source directory | root:scl-secure, mode 750 |
| Representative database source file | root:scl-secure, mode 640 |
| Secured database file | scl-secure:scl-secure, mode 600 |
| Secured data directory | scl-secure:scl-secure, mode 700 |
| Secured log directory | scl-secure:scl-secure, mode 700 |
| UMask | 0077 |
| NoNewPrivileges | yes |
| ProtectSystem | strict |
| ProtectHome | yes |
| PrivateTmp | yes |
| PrivateDevices | yes |
| CapabilityBoundingSet | Empty |
| AmbientCapabilities | Empty |
| InaccessiblePaths | Four expected restricted paths |
| Runtime guard dependency | Configured |
| Application service conflict | Configured |
| Service drop-ins | None reported |
| NeedDaemonReload | no |
| Installed service file comparison | Identical, exit code 0 |

These observations establish configuration
and representative filesystem metadata assurance.

The application services remained inactive,
the runtime guard remained active and no SCL
application listeners were observed.

The external guest interface was down and
the IPv4 routing table was empty.

### 7.6. Updated Control Status

| Control | Previous status | Updated status |
|---|---|---|
| SC-03 | Partial implementation | Verified with limitations |
| SC-09 | Verified with limitations | Configuration assurance reinforced |

### 7.7. Methodological Limitations

SQLite connection hardening does not provide
database-user roles or per-table SQL privileges
equivalent to a client-server DBMS.

Effective configuration readback establishes
the required connection settings, not empirical
SQL injection prevention.

Configuration failure cleanup is implemented
but has not received dedicated failure-injection
verification.

Filesystem ownership and permission observations
cover representative paths, not an exhaustive
independent access-control assessment.

Loaded systemd properties do not independently
establish complete runtime enforcement.

Historical socket binding enforcement limitations
remain open under LIM-03.

Complete independent host-side verification
remains outstanding under LIM-04.

Reboot and continuous firewall integrity
assurance remain outstanding under LIM-05.

Runtime revision synchronisation remains
outstanding under LIM-06.

LIM-10 independent per-IP verification is
unchanged.

No empirical ASR or APR measurements are claimed.

### 7.8. Deployment Status

The SQLite connection changes apply to
development source only.

Historical secured runtime synchronisation
was recorded at revision 9b5e4d3.

The current development changes have not
been synchronised to the deployed runtime
during Task 59.

Environmental containment requirements remain
unchanged.

## 8. WP-05.07 - Integrated Defensive Regression

Task: 60
Date: 2026-12-11
Reference revision: cf994a8
Controls: SC-01 to SC-18
Scope: Development implementation and selected verification

### 8.1. Integrated Assurance Improvements

Three targeted verification gaps were addressed:

- Parameterised catalogue query binding.
- Security logging delivery failure handling.
- SQLite configuration failure cleanup.

SC-01 verification confirms separation of SQL
statements and bound legitimate input values
at the mocked database interface.

Security logging delivery failures preserve
the existing application response in the
tested synthetic scenarios.

The fallback warning excludes exception
details and sensitive event metadata.

Two local Ruff exception annotations
document the intentional exception handling
at the logging delivery boundary.

Global linting configuration remains unchanged.

SQLite configuration failure tests verify
connection cleanup and error propagation
using mocked connections.

### 8.2. Source Traceability

| File | Purpose |
|---|---|
| apps/common/security_logging.py | Logging failure response preservation |
| evaluation/security_tests/test_integrated_assurance.py | Targeted integrated assurance |
| apps/secured/catalogue.py | Existing parameterised search implementation |
| apps/common/database.py | Existing defensive SQLite connection |

Only the logging module and the new assurance
test module were modified for these improvements.

### 8.3. Targeted Verification

| Test ID | Objective | Result |
|---|---|---|
| INT-01 | Parameterised query binding | 2/2 PASS |
| INT-02 | Logging failure response preservation | 2/2 PASS |
| INT-03 | Database configuration failure cleanup | 2/2 PASS |

Six targeted assurance cases passed.

The verification uses legitimate search inputs,
synthetic responses and mocked infrastructure
failures.

### 8.4. Integrated Regression Results

| Suite | Passed | Deselected | Duration | Exit code |
|---|---:|---:|---:|---:|
| Integrated assurance | 6 | 0 | 0.34 s | 0 |
| Logging regression | 10 | 0 | 0.42 s | 0 |
| Combined dedicated verification | 62 | 0 | 3.15 s | 0 |
| Selected functional regression | 126 | 18 | 18.94 s | 0 |

The confirmed inventory contains 206 cases:

- Functional inventory: 144 cases.
- Dedicated control inventory: 62 cases.

A total of 188 distinct selected cases passed
across CP-60C and CP-60D.

The targeted assurance and logging regression
cases are included in the combined dedicated
suite and must not be counted twice.

Selected case pass rate: 100 percent.

Inventory execution coverage: 91.26 percent.

Eighteen functional cases were deselected.

The results do not establish a full 206-case
regression pass.

Repeated executions are not independent
security observations.

### 8.5. Machine-readable Evidence

Evidence file:

    evidence/phase05/cp60d-functional-regression.xml

Evidence type: Selected functional regression
Format: JUnit XML
Reference revision: cf994a8 with Task 60 source changes

| XML field | Observed value |
|---|---:|
| Tests | 126 |
| Failures | 0 |
| Errors | 0 |
| Skipped | 0 |
| Time | 18.935 s |

SHA-256:

    a12a07e13ef348ca5c6fa964e7e5fe7f60802afc02db41dedcdfb33804aa8648

The file is retained under the existing
Git-ignored evidence directory.

Deselected cases are recorded separately
from the XML summary.

The checksum supports subsequent integrity
comparison but does not independently prove
evidence authenticity.

Dedicated verification results remain
supported by terminal output.

### 8.6. Static Quality and Inventory Reconciliation

Ruff version: 0.17.6

| Inventory | Count |
|---|---:|
| Python lint discovery | 45 |
| Explicit Python formatting inventory | 45 |
| Markdown formatter discovery | 14 |
| Combined formatter discovery | 59 |

The formatter discovers both Python and
Markdown files.

The earlier discrepancy between 44 Python
files and 58 formatted files is consistent
with the additional 14 Markdown files.

No source deletion or global lint configuration
change was required.

Ruff linting, explicit Python formatting,
compilation and Git whitespace checks passed.

### 8.7. Consolidated Control Traceability

| Control | Primary threat | Evidence | Classification |
|---|---|---|---|
| SC-01 | T01 | INT-01; catalogue regression | Component verified |
| SC-02 | T01 | CAT-07 | Component verified |
| SC-03 | T01 | DAT-01 to DAT-08; INT-03 | Verified with limitations |
| SC-04 | T02 | Historical review regression | Component verified |
| SC-05 | T02 | WP-05.01; browser security tests | Verified with limitations |
| SC-06 | T02 | WP-05.01; cookie verification | Component verified |
| SC-07 | T03 | Native Python source; bounded simulation | Verified with limitations |
| SC-08 | T03 | Shipping validation regression | Component verified |
| SC-09 | T03 | WP-05.06; historical runtime evidence; CP-60R | Verified with limitations |
| SC-10 | T04 | Historical account regression; WP-05.02 | Component verified |
| SC-11 | T04 | WP-05.02; cookie attribute verification | Verified with limitations |
| SC-12 | T04 | WP-05.02; origin verification | Component verified |
| SC-13 | T05 | Order and shipping ownership regression | Component verified |
| SC-14 | T05 | WP-05.03; authorisation tests | Component verified |
| SC-15 | T05 | WP-05.05; LOG tests; INT-02 | Verified with limitations |
| SC-16 | T06 | Historical authentication regression; WP-05.04 | Verified with limitations |
| SC-17 | T06 | WP-05.04; THR-01 to THR-10 | Verified with limitations |
| SC-18 | T06 | WP-05.05; LOG tests; INT-02 | Verified with limitations |

Classification summary:

- Component verified: 9.
- Verified with limitations: 9.
- Pending verification classification: 0.

All eighteen controls have implementation
and some level of verification evidence.

This register combines historical and current
evidence and does not imply that every control
was independently retested at CP-60D.

### 8.8. Runtime Guard Reconciliation

The runtime guard was inactive after the
guest restarted.

Its systemd unit was reported as static,
with no current-boot journal entries before
manual activation.

Manual activation succeeded at 10:33:58 ICT
on 2026-12-11.

The service reported active (exited).

The existing runtime firewall table was
observed after activation.

Both application services remained inactive.

No permanent startup configuration change
was performed.

Manual startup verification remains mandatory.

Firewall counters and point-in-time inspection
do not establish continuous enforcement.

### 8.9. Verification Gap Register

| Gap | Disposition |
|---|---|
| GAP-01 | Resolved within component verification scope |
| GAP-02 | Verified with logging delivery limitations |
| GAP-03 | Resolved within mocked verification scope |
| GAP-04 | Ruff inventory discrepancy resolved |
| GAP-05 | Account throttling HTTP integration deferred |
| GAP-06 | Selected integrated regression passed |
| GAP-07 | Consolidated traceability recorded |
| GAP-08 | Guard recovery verified; startup limitation retained |
| GAP-09 | Runtime revision synchronisation deferred |

### 8.10. Remaining Limitations

The following limitations remain relevant:

- LIM-01: Bounded V03 simulation; actual CWE-78
  effectiveness is not established.
- LIM-02: Historical legitimate apostrophe
  handling limitation retained.
- LIM-03: Socket binding enforcement limitation.
- LIM-04: Incomplete independent host-side evidence.
- LIM-05: Reboot and continuous firewall assurance.
- LIM-06: Runtime revision synchronisation.
- LIM-07: Complete deployed workflow verification.
- LIM-08: Historical exit-code evidence gaps.
- LIM-09: Incomplete comparative evaluation.
- LIM-10: Independent per-IP behaviour verification.
- LIM-11: Empirical quantitative measurements
  remain unavailable.

LIM-12 feedback receipt was closed in the
existing reconciliation record. Completion
of all feedback-related implementation and
acceptance activities is not implied.

Additional limitations include:

- Eighteen functional inventory cases were
  not executed at the current checkpoint.
- Browser enforcement of HTTP security policies
  remains outstanding.
- Account throttling HTTP integration has not
  been independently verified in full.
- Security logging fallback is best-effort.
- Simultaneous primary and fallback logging
  failures remain unverified.
- Event construction failure handling remains
  outside the tested scope.
- Actual system journal delivery, retention,
  integrity and persistence remain unverified.
- Formal risk acceptance remains outstanding.
- SQLite does not provide server-style database
  user privilege management.

These limitations must not be interpreted
as resolved by development phase closure.

### 8.11. Deployment Status

The changes apply to development source.

Historical secured runtime revision: 9b5e4d3.

Historical vulnerable runtime revision: 900e94c.

The latest development revision has not been
synchronised to the runtime environment.

Containment and deployment configurations
were not modified during Task 60.

### 8.12. Phase 05 Closure

The six preceding defense-in-depth work
packages and integrated defensive assurance
have been completed within their documented
verification scopes.

The development baseline is ready for
Phase 06 ADEF implementation.

The closure is conditional on successful
repository scope checks and the final
Git checkpoint.

This is development-phase closure, not
production readiness or final security
acceptance.

No empirical Attack Success Rate or
Attack Prevention Rate is claimed.

Actual measured attack outcomes: 0 of 6
target vulnerability categories.

Remaining work includes ADEF implementation,
controlled evaluation, report generation,
runtime assurance and submission preparation.
