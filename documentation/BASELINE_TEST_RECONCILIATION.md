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
