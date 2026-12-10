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

## Secured Runtime Synchronization and Verification

### 1. Scope and revision

Source synchronization reference: 9b5e4d3.

Source synchronization was completed on 2026-12-09.
Runtime verification was completed on 2026-12-10.

Only the secured application source was synchronized.

The existing runtime virtual environment, database,
signing key, service configuration, firewall
configuration and log directories were retained.

The vulnerable runtime was not synchronized.
Its last recorded deployed revision remains 900e94c.

### 2. Pre-deployment infrastructure verification

| Verification | Result |
|---|---|
| Installed configuration checksums | 4/4 matched |
| Unexpected systemd drop-ins | None observed |
| Pending systemd daemon reload | None |
| Dedicated runtime identities | Verified |
| Live firewall rules | Verified at inspection |
| Runtime source ownership | PASS |
| Runtime access permission checks | 5/5 PASS |

Representative installed source checksums matched
the previous deployment reference, 900e94c.

The corresponding development source checksums
differed, confirming the deployment revision
discrepancy for the inspected files.

### 3. Runtime dependency verification

Python version: 3.12.3.

The secured runtime virtual environment does not
contain the pip module.

Dependency verification was therefore performed
using installed package metadata rather than pip.

| Verification | Result |
|---|---|
| Expected runtime packages | 16 |
| Installed runtime packages | 16 |
| Exact version matches | 16/16 |
| Missing packages | 0 |
| Unexpected packages | 0 |
| Base dependency consistency | PASS |
| Python version compatibility | PASS |
| Metadata audit exit code | 0 |

No packages were installed or upgraded.

The metadata audit does not independently establish
package file integrity or optional-extra consistency.

### 4. Secured source synchronization

The deployment used a committed source archive
and a root-controlled staging directory.

Deployment scope:

- apps/__init__.py
- apps/common/
- apps/secured/

No vulnerable application package was included.

The staged source contained 26 regular files.

Full source comparison passed before and after
installation.

The previous secured source was retained at:

    /opt/scl-lab/.secured-backup.7YDOeC/apps

| Verification | Result |
|---|---|
| Source files installed | 26 |
| Source content differences | 0 |
| Source owner | root |
| Source group | scl-secure |
| Directory permissions | 750 |
| File permissions | 640 |
| Synchronization exit code | 0 |
| Installed source access checks | 3/3 PASS |

The synchronization did not modify the development
repository.

### 5. Runtime verification session

Date: 2026-12-10.
Timezone: UTC+07:00.

| Attribute | Recorded value |
|---|---|
| Installed source reference | 9b5e4d3 |
| Main process ID | 6692 |
| Startup | 21:43:39 |
| Shutdown | 21:48:54 |
| Session duration | 315 seconds |
| Application listener | 127.0.0.1:5000 |
| Flask debug mode | Disabled |

Only the secured application was started.

The vulnerable application remained inactive
at the observed checkpoints.

### 6. Process security verification

| Security property | Result |
|---|---|
| Runtime UID | 994 |
| Runtime GID | 981 |
| Effective capabilities | Empty |
| Bounding capabilities | Empty |
| NoNewPrivs | 1 |
| Seccomp | 2 |
| Loopback listener | PASS |

The inspected process properties matched the
previously established secured runtime policy.

### 7. Benign HTTP smoke verification

| Endpoint | HTTP status | Time UTC+07:00 |
|---|---:|---|
| /health | 200 | 21:46:02 |
| /products | 200 | 21:47:59 |
| / | 200 | 21:48:04 |
| /login | 200 | 21:48:43 |

All four responses were corroborated by the
application journal.

The health endpoint returned status ok.

Operator command-entry errors occurred during
manual verification and were corrected.

The malformed curl URLs did not generate
application HTTP requests.

No unexpected application exception was observed
in the submitted runtime journal.

The Flask development-server warning remains
an acknowledged laboratory limitation.

### 8. Containment verification

Guest-side checks before and after execution
confirmed:

- Only the loopback interface was active.
- IPv4 and IPv6 routing tables were empty.
- Runtime Guard was active.
- Expected live firewall rules were present.
- Both application services were inactive
  outside the verification session.
- Application listeners were released after shutdown.

Host-side Mode 03 configuration output confirmed:

- NAT adapter cable disconnected.
- Additional network adapters disabled.
- Shared Clipboard disabled.
- Clipboard file transfers disabled.
- Drag and Drop disabled.
- No attached USB devices.
- No shared folders.

The submitted host-side output confirmed the
listed VirtualBox containment settings.

Remote Display was not shown in the supplied
PowerShell output and remains unverified for
this historical verification session.

Host-side configuration evidence represents
observed settings at inspection time rather
than continuous configuration monitoring.

### 9. Firewall counter observations

| Counter | Before | After |
|---|---:|---:|
| Accepted packets | 0 | 18 |
| Accepted bytes | 0 | 12325 |
| Dropped packets | 0 | 0 |
| Dropped bytes | 0 | 0 |

The observed counters are consistent with
permitted legitimate loopback responses.

No negative network enforcement probes were
performed during this verification session.

Zero dropped packets does not establish
complete firewall effectiveness.

### 10. Post-execution integrity

Full source comparison returned exit code 0.

The installed secured source retained 26 files.

The SHA-256 source manifest contained 26 entries.

All 26 entries passed checksum verification
with exit code 0.

Both application services were inactive after
shutdown and the Runtime Guard remained active.

### 11. Runtime evidence registry

Evidence directory:

    evidence/environment/secured_runtime_sync/

| Evidence file | Verification |
|---|---|
| runtime-journal.txt | Journal reviewed |
| final-service-state.txt | Expected states confirmed |
| final-firewall-state.txt | Expected rules observed |
| secured-source-SHA256SUMS.txt | 26/26 entries verified |

Evidence files were collected on 2026-12-10
at approximately 21:53 UTC+07:00.

The following SHA-256 values were recorded
during evidence inspection:

    c553c15d3d36f2898de994e7c00845d0977bc22c2268cd427de20b8fff1ef8cf  final-firewall-state.txt
    c40fb56f11346705126d69203da33c3a3cadab3339fcb69a37071890be162fc9  final-service-state.txt
    87dab3a7c2ae1b707c8adac2c6be87422ba141e0f8787ee43911acbed295f901  runtime-journal.txt
    003c2a297d334928b68ec7bb8ac6452779d7d6cf75003bae5ca7fc92ce5d51fd  secured-source-SHA256SUMS.txt

Raw evidence remains local and excluded from Git.

These reference checksums support subsequent
integrity verification but do not independently
establish historical authenticity.

### 12. Residual limitations

This milestone establishes secured source
synchronization and benign runtime verification.

It does not establish:

- Complete application security effectiveness.
- Deployed business write-workflow correctness.
- Actual attack prevention rates.
- Complete package file integrity.
- Continuous firewall rule integrity.
- Independently verified firewall reboot persistence.
- Complete socket binding restriction enforcement.
- Production deployment readiness.
- Equivalent deployed revisions for both variants.

The previously documented socket binding limitation
and compensating network control remain applicable.

Environmental containment controls must remain
active throughout subsequent laboratory testing.

### 13. Reconciliation conclusion

The secured runtime contains application source
exported from revision 9b5e4d3.

Source integrity, dependency metadata, process
properties and benign runtime availability
were verified within the documented scope.

The previous source backup has been retained.

This milestone supports Phase 04 closure with
documented residual limitations.

Security effectiveness and quantitative evaluation
remain outstanding.
