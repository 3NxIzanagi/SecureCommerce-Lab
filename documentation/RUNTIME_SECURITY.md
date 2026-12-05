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
