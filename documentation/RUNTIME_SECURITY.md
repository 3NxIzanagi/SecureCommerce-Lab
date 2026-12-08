# SecureCommerce Lab - Runtime Security Specification

Version: 1.0
Date: 2026-12-05
Status: Account and directory isolation verified

## 1. Runtime Identities

| Account | UID | GID | Responsibility |
|---|---|---|---|
| scl | 1000 | 1000 | Development and trusted evaluation |
| scl-vuln | 995 | 982 | Vulnerable application |
| scl-secure | 994 | 981 | Secured application |

Both runtime accounts have locked passwords, disabled
interactive login, independent groups and no sudo access.

## 2. Filesystem Security

| Directory | Owner | Group | Mode |
|---|---|---|---|
| /home/scl | scl | scl | 700 |
| /opt/scl-lab/vulnerable | root | scl-vuln | 750 |
| /opt/scl-lab/secured | root | scl-secure | 750 |
| /var/lib/scl-lab/vulnerable | scl-vuln | scl-vuln | 700 |
| /var/lib/scl-lab/secured | scl-secure | scl-secure | 700 |
| /var/log/scl-lab/vulnerable | scl-vuln | scl-vuln | 700 |
| /var/log/scl-lab/secured | scl-secure | scl-secure | 700 |

Development source code and trusted evidence remain
inside the protected development home directory.

Deployment files must be root-controlled and read-only
to the corresponding application runtime account.

Runtime state and application logs remain independent.

## 3. Operating Modes

Mode 01: Online Development.
Mode 02: Offline Development.
Mode 03: Security Testing.

Mode 03 is mandatory for vulnerable application
execution and security ablation experiments.

Environment containment controls must remain active.

## 4. Verification Results

Verification timestamp: 2026-12-05T23:12:37+07:00

- Vulnerable runtime permission checks: 15/15 PASS.
- Secured runtime permission checks: 15/15 PASS.
- Total permission checks: 30/30 PASS.
- Failed checks: 0.
- Verification exit code: 0.

Both runtime accounts were separately confirmed
to have no sudo privileges.

Evidence:

    evidence/environment/SCL_Runtime_Isolation_Recheck.txt

## 5. Deployment Requirements

Before application execution:

- Provision a separate runtime Python environment.
- Verify deployed source ownership and permissions.
- Provision independent runtime database files.
- Ensure no development credentials are inherited.
- Apply appropriate process-level hardening.
- Bind application servers exclusively to loopback.
- Disable Flask debugging and automatic reloading.
- Verify runtime identity and effective permissions.
- Confirm the required operating mode.

Trusted deployment and database reset operations must
not execute application-controlled code as root.

## 6. Limitations

The completed verification establishes account-level
and directory-level permission isolation.

It does not establish complete process sandboxing,
kernel isolation or comprehensive runtime security.

Application deployment and execution isolation require
additional validation before security experiments.

Application-generated logs must not be treated as
independently trusted evidence.

## Runtime Security Implementation and Reconciliation

Date: 2026-12-08
Application source revision: 900e94c

### 1. Runtime Deployment

Both application variants are deployed using independent
Python environments, dedicated runtime identities,
root-controlled application source, independent databases,
security log files and session signing keys.

Runtime identities:

| Variant | Account | UID | GID |
|---|---|---|---|
| Vulnerable | scl-vuln | 995 | 982 |
| Secured | scl-secure | 994 | 981 |

Both applications use the same loopback HTTP endpoint,
127.0.0.1:5000, and are executed sequentially.

### 2. Verified Runtime Controls

The following controls were verified through static
inspection and runtime testing:

- Dedicated non-root execution identities.
- Independent runtime data and configuration.
- Read-only application source mounts.
- Restricted persistent filesystem write paths.
- Empty effective and bounding capability sets.
- NoNewPrivileges enabled.
- Seccomp filtering enabled.
- Exclusive loopback application listeners.
- Disabled Flask debug mode.
- Sequential application execution.
- Successful application shutdown and listener cleanup.

Both services achieved a systemd static exposure score
of 2.9 (OK).

### 3. Observed Platform Limitation

Independent transient-service probes demonstrated that
the configured SocketBindAllow and SocketBindDeny
directives did not prevent either runtime identity from
binding TCP port 5002.

Both runtime identities passed the AF_UNIX socket
creation restriction test.

The precise cause of the socket binding enforcement
failure was not established.

Systemd IP address filtering remains independently
unverified.

### 4. Compensating Network Control

A dedicated nftables table, inet scl_runtime_guard,
applies identical UID-based traffic restrictions to
both application runtimes.

The policy permits established IPv4 loopback TCP replies
from application port 5000 and denies other matching
runtime-owned outgoing traffic.

Existing UFW rules are preserved.

The firewall configuration is root-controlled and loaded
through scl-runtime-guard.service.

Both application services depend on the firewall guard
through BindsTo and After dependencies.

### 5. Firewall Validation Results

| Verification | Result |
|---|---|
| Before-control tests | 6/6 PASS |
| After-control tests | 6/6 PASS |
| Legitimate connections preserved | 2/2 |
| Unwanted connections blocked | 4/4 |
| Reloaded firewall enforcement tests | 6/6 PASS |

Initial firewall enforcement counters:

- Accepted packets: 2 (120 bytes).
- Dropped packets: 10 (600 bytes).

These results represent environmental containment
verification, not application attack prevention metrics.

### 6. Integrated Runtime Verification

Final integrated verification was performed on
2026-12-08 at 22:41:40 UTC+07:00.

Both application variants successfully completed:

- Firewall guard activation verification.
- Health endpoint verification.
- Homepage, catalogue and login page HTTP checks.
- Process identity and privilege verification.
- Loopback listener verification.
- Source mount protection verification.
- Runtime data and log mount verification.
- Sequential execution and shutdown verification.

Results:

- Application startups: 2/2 PASS.
- HTTP endpoint checks: 8/8 PASS.
- Verification script exit code: 0.
- Both application services inactive after testing.
- Firewall guard active after testing.
- Application listeners released.

### 7. Residual Limitations

Traffic filtering is not equivalent to socket binding
prevention. Runtime processes may still bind alternative
TCP ports.

Systemd IP address filtering has not been independently
verified.

The firewall guard uses on-demand loading. Persistence
across a complete VM reboot has not been directly tested.

The firewall guard does not continuously monitor changes
to kernel firewall rules by privileged operators.

Flask's development server is used exclusively within
the isolated academic testbed and is not recommended
for production deployment.

Host-side containment settings must be verified before
every security testing session.

### 8. Mandatory Experimental Restrictions

VirtualBox network isolation, guest interface shutdown,
dedicated runtime identities, process sandboxing and
the compensating firewall control must remain active
throughout security and defense ablation experiments.

Environmental containment controls must not be disabled
as part of application-level defense ablation.

All testing must remain within the authorised local
SecureCommerce Lab environment using synthetic data.

Application security effectiveness must be evaluated
separately from infrastructure containment results.
