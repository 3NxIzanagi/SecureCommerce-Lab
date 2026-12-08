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
