"""Explicit registry for selected Phase 07 defensive evidence."""

from evaluation.adef.classification import RegressionContext
from evaluation.adef.control_evidence import classify_control_batch
from evaluation.adef.ingestion import ingest_junit
from evaluation.adef.metrics import summarize_rates


def extended_registry():
    """Return reviewed defensive component associations."""

    registry = {}

    def register(module, names, kind, subject, threat, control, objective):
        for name in names:
            identity = (
                f"evaluation.security_tests.{module}",
                name,
            )

            registry[identity] = (
                kind,
                subject,
                threat,
                control,
                objective,
            )

    register(
        "test_browser_security",
        (
            "test_csp_header_present[/]",
            "test_csp_header_present[/login]",
            "test_csp_header_present[/health]",
            "test_csp_directives",
            "test_csp_error_responses[/missing-browser-security-page-404]",
            "test_csp_error_responses[/health-503]",
        ),
        "application",
        "secured",
        "T02",
        "SC-05",
        "Expected CSP header properties",
    )

    register(
        "test_browser_security",
        ("test_httponly_configuration",),
        "shared",
        "session-policy",
        "T02",
        "SC-06",
        "Explicit HttpOnly configuration",
    )

    register(
        "test_browser_security",
        ("test_httponly_session_cookie",),
        "application",
        "secured",
        "T02",
        "SC-06",
        "Issued session cookie includes HttpOnly",
    )

    register(
        "test_csrf_security",
        ("test_samesite_configuration",),
        "shared",
        "session-policy",
        "T04",
        "SC-11",
        "Explicit SameSite configuration",
    )

    register(
        "test_csrf_security",
        ("test_session_cookie_attributes",),
        "application",
        "secured",
        "T04",
        "SC-11",
        "Expected issued cookie attributes",
    )

    register(
        "test_csrf_security",
        (
            "test_trusted_origin_account_update",
            "test_origin_validation[missing]",
            "test_origin_validation[opaque]",
            "test_origin_validation[untrusted]",
            "test_origin_validation[invalid]",
        ),
        "application",
        "secured",
        "T04",
        "SC-12",
        "Expected trusted-origin policy assertions",
    )

    register(
        "test_authorization",
        (
            "test_valid_customer_scope",
            "test_default_deny_scope[missing-identity]",
            "test_default_deny_scope[missing-identifier]",
            "test_default_deny_scope[inconsistent-scope]",
            "test_default_deny_scope[invalid-boolean]",
            "test_default_deny_scope[invalid-zero]",
            "test_default_deny_scope[invalid-type]",
            "test_default_deny_scope[out-of-range]",
            "test_available_resource",
            "test_unavailable_resource",
        ),
        "shared",
        "authorization-component",
        "T05",
        "SC-14",
        "Centralised authorisation helper assertions",
    )

    return registry


def build_extended_report(path, checksum, revision):
    """Import selected results without executing application tests."""

    batch = ingest_junit(path, checksum)

    metadata = RegressionContext(
        run_id="phase07-cp70",
        git_commit=revision,
        subject_revision=revision + " application and test sources",
        source_state="committed",
        condition="extended-defensive-component-verification",
        evidence_ref=str(path),
        fixture_version=None,
        limitations=(
            "Selected existing defensive component assertions.",
            "Exact runtime fixture version was not captured.",
            "Header checks do not establish browser enforcement.",
            "Authorisation helpers use isolated synthetic fixtures.",
            "No deployed service or empirical attack test executed.",
        ),
    )

    classified = classify_control_batch(
        batch,
        extended_registry(),
        metadata,
    )

    return {
        "source_sha256": checksum,
        "records": [record.to_dict() for record in classified.records],
        "skipped_ids": list(classified.skipped_ids),
        "metrics": summarize_rates(classified.records),
    }
