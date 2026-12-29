# SSH Configuration Assurance Lab

A reproducible, unprivileged local experiment for distinguishing SSH configuration syntax, effective policy, and runtime behavior. It exercises a disposable OpenSSH server on a temporary IPv4 loopback port using three freshly generated key pairs. No actual system configuration, network infrastructure, user credentials, or production SSH log is needed.

## Quick start

On a Linux environment with Python 3, OpenSSH server/client/keygen and iproute2's ss already installed, as an ordinary user:

    python3 -B -m unittest discover -s tests -v
    python3 -B assure.py --run-loopback-lab

The second command is opt-in because it creates a temporary local service and connections. It never requires sudo, applies no host configuration, permits no session or forwarding, and cleans up its owned processes and temporary files. If the OS refuses an operation, the lab fails closed rather than requesting privileges or modifying the system.

## The problem

A syntactically valid sshd_config can still violate an intended security policy. Static assertions alone also cannot establish that a running service actually denies unapproved keys or forwarding. The lab separates three gates: native syntax validation (`sshd -t`), effective policy checks (`sshd -T`), and one bounded actual runtime probe.

| Candidate | Native syntax | Effective policy | Activated |
|---|---|---|---|
| Intended loopback/key-only policy | Pass | Pass | Yes |
| Wildcard listener | Pass | Refused | No |
| Password directive enabled | Pass | Refused | No |
| Forwarding enabled | Pass | Refused | No |
| Unknown configuration directive | Refused | Not run | No |

The password mutation is a policy violation, not proof that password authentication would succeed (public-key AuthenticationMethods remains specified). Invalid configurations are evaluated, never launched. The runtime test uses the exact validated generated configuration, never a caller-selected arbitrary configuration.

## Runtime evidence

The [actual result](docs/result.json), from OpenSSH 10.0p2 on Linux, records:

- Exactly one IPv4 loopback listener on the chosen ephemeral port, independently inspected by ss.
- A deliberately mismatched pinned host key was refused by the client before any public-key authentication event appeared in the owned daemon log.
- A separately generated unauthorized key was refused; the approved key authenticated successfully.
- Direct TCP channel forwarding and a requested remote TCP listener were both explicitly refused even with the approved key.
- No interactive shell or command session was requested: MaxSessions is zero. The approved-key success is an authentication result, not a completed shell session.
- Owned processes reaped, listener unreachable afterward, and temporary keys, logs and configuration removed.

The policy checker tests 25 effective directives (including listener, paths, key policy, session and forwarding constraints). Its seven unit tests include duplicate/missing settings, title-case keywords, wildcard/extra listener, path/identity drift and forwarding/password drift. It recognizes exact values rather than relying on raw file text, and the generated fixture has no Include or Match blocks.

## Design and scope

This is a deliberately bounded configuration assurance pattern, separate from log analysis. Native OpenSSH remains the security enforcement point. The helper checks a generated isolated config, not an arbitrary production one. Temporary host and approved public keys are pinned exactly, not taken from the user's real SSH configuration. There is no remote deployment, privilege escalation, kernel/firewall rule change, public listener, or external connection. The lab uses the current environment's ordinary account only as an ephemeral authentication context; it does not add or alter accounts.

This environment is not Fedora; SELinux is not mounted, and Ansible and Tor are not installed. The result does **not** validate Fedora SELinux labeling, production firewalls, Tor onion routing, mobile/cellular access, VPN fail-closed behavior, reboot persistence, or real remote SSH routes. A future dedicated Fedora VM with enforcing SELinux is the appropriate place for native Fedora validation; the user should not infer that evidence from this lab. Neither this test nor any separate private topology evidence is a proof of system-wide security.

The actual OpenSSH runtime version and result are recorded. Other versions, distributions, arbitrary configurations, Match-context policies, concurrent sessions and sustained deployment remain untested. No personal device identifiers, account names, raw log records, generated credentials or actual dynamic ports appear in the distributed package.

AI-assisted implementation; verification is scripted and reproducible. This private portfolio candidate does not yet have a license.
